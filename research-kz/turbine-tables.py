#!/usr/bin/env python3
"""Извлечение таблиц «Турбины»/«Котлы» из wikitext статей Википедии.
Возвращает список типов в человекочитаемом виде."""
import json, re, subprocess, sys, io, os, tempfile, time, urllib.parse
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

HERE = os.path.dirname(os.path.abspath(__file__))
TITLES = [
 'Карагандинская ТЭЦ-3', 'Павлодарская ТЭЦ-3', 'Жезказганская ТЭЦ',
 'Балхашская ТЭЦ', 'Шахтинская ТЭЦ (Казахстан)', 'Экибастузская ТЭЦ',
 'Усть-Каменогорская ТЭЦ', 'Атырауская ТЭЦ', 'Уральская ТЭЦ',
 'Актюбинская ТЭЦ', 'Алматинская ТЭЦ-3', 'Риддерская ТЭЦ',
 'Байконурская ТЭЦ', 'ТЭЦ-ПВС Карагандинского металлургического комбината',
 'Карагандинская ГРЭС-1', 'Карагандинская ТЭЦ-1', 'Согринская ТЭЦ',
 'Астанинская ТЭЦ-1', 'Астанинская ТЭЦ-2', 'Алматинская ТЭЦ-2',
 'Шымкентская ТЭЦ-1', 'Шымкентская ТЭЦ-2',
]

def api(params):
    url = 'https://ru.wikipedia.org/w/api.php?' + urllib.parse.urlencode(params)
    for attempt in range(3):
        p = tempfile.mktemp(prefix='kz-t-', dir=tempfile.gettempdir())
        subprocess.run(['curl', '-sS', '-m', '30', '-A', 'research/1.0',
                        '-o', p, url], check=False, timeout=35)
        try:
            with open(p, encoding='utf-8', errors='ignore') as f:
                return json.load(f)
        except Exception:
            pass
        time.sleep(4)
    return {}

def table_rows(wt):
    """Парсит wikitext-таблицу в список строк (ячейки — текст)."""
    rows = []
    for line in wt.split('\n'):
        if line.startswith('!') or line.startswith('|-'):
            if line.startswith('!'):
                cells = [c.strip() for c in re.split(r'\!\!|\|\|', line[1:])]
                rows.append(cells)
            continue
        if line.startswith('|'):
            cells = [c.strip() for c in line[1:].split('||')]
            if cells:
                rows.append(cells)
    return rows

def main():
    out = {}
    for title in TITLES:
        d = api({'action': 'parse', 'format': 'json', 'prop': 'sections', 'page': title})
        secs = (d.get('parse') or {}).get('sections') or []
        for s in secs:
            if s.get('line', '').strip().lower() in ('турбины', 'котлы', 'генераторы'):
                w = api({'action': 'parse', 'format': 'json', 'prop': 'wikitext',
                         'section': s['index'], 'page': title})
                raw = (w.get('parse') or {}).get('wikitext')
                if isinstance(raw, dict):
                    raw = raw.get('*') or ''
                rows = table_rows(raw or '')
                #束 тип турбины — обычно 2-й столбец
                types = []
                for r in rows[1:]:
                    if len(r) >= 2:
                        t = re.sub(r'[^0-9A-Za-zА-Яа-яЁё./()-]', ' ', r[1])
                        t = re.sub(r'\s+', ' ', t).strip()
                        if t and len(t) > 3:
                            types.append(t)
                key = f"{title}::{s['line']}"
                out[key] = types
                print(f"{title[:34]:36s} [{s['line']:10s}] {', '.join(types[:6])}")
                time.sleep(0.7)
        time.sleep(0.7)
    p = os.path.join(HERE, 'wiki-turbine-types.json')
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('save:', p)

if __name__ == '__main__':
    main()
