#!/usr/bin/env python3
"""Правильный парсер wikitext-таблиц турбин/котлов Википедии.
Учитывает многострочные ячейки, {{comment|a|b}}, rowspan."""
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
 'Шымкентская ТЭЦ-1', 'Шымкентская ТЭЦ-2', 'Карагандинская ГРЭС-2',
]

def api(params):
    url = 'https://ru.wikipedia.org/w/api.php?' + urllib.parse.urlencode(params)
    for attempt in range(3):
        p = tempfile.mktemp(prefix='kz-tw-', dir=tempfile.gettempdir())
        subprocess.run(['curl', '-sS', '-m', '30', '-A', 'research/1.0',
                        '-o', p, url], check=False, timeout=35)
        try:
            with open(p, encoding='utf-8', errors='ignore') as f:
                return json.load(f)
        except Exception:
            pass
        time.sleep(4)
    return {}

def clean_cell(s):
    s = re.sub(r'<ref[^>]*/>', '', s)
    s = re.sub(r'<ref[^>]*>.*?</ref>', '', s, flags=re.S)
    s = re.sub(r'\{\{comment\|([^|]*)\|[^}]*\}\}', r'\1', s)
    s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    s = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]+)\]\]', r'\1', s)
    s = re.sub(r"'{2,}", '', s)
    return s.strip()

def parse_table(wt):
    """Простой потоковый парсер: ячейки на строку, разделённые || или новой |."""
    rows = []
    cur = []
    cur_cell = ''
    in_row = False

    def flush():
        nonlocal cur, cur_cell, in_row
        if cur_cell.strip():
            cur.append(cur_cell)
        if cur:
            rows.append(cur)
        cur, cur_cell, in_row = [], '', False

    for line in (wt or '').split('\n'):
        line = line.rstrip()
        if line.startswith('{') or line.startswith('|}'):
            continue
        if line.startswith('|-'):
            flush()
            in_row = True
            continue
        if line.startswith('!'):
            # заголовок (ячейки через !!)
            flush()
            cells = re.split(r'\!\!', line.lstrip('!'))
            rows.append([clean_cell(c) for c in cells])
            in_row = False
            continue
        if line.startswith('|'):
            body = line.lstrip('|')
            # новые ячейки на этой строке
            parts = body.split('||')
            if len(parts) > 1:
                cur.append(clean_cell(cur_cell))
                cur_cell = ''
                cur.extend(clean_cell(p) for p in parts)
            else:
                if cur_cell:
                    cur.append(clean_cell(cur_cell))
                cur_cell = clean_cell(body)
            in_row = True
            continue
        if line.strip() == '' and in_row:
            continue
    flush()
    return rows

def main():
    out = {}
    for title in TITLES:
        d = api({'action': 'parse', 'format': 'json', 'prop': 'sections', 'page': title})
        secs = (d.get('parse') or {}).get('sections') or []
        for s in secs:
            if s.get('line', '').strip().lower() in ('турбины', 'котлы', 'генераторы', 'оборудование'):
                w = api({'action': 'parse', 'format': 'json', 'prop': 'wikitext',
                         'section': s['index'], 'page': title})
                raw = (w.get('parse') or {}).get('wikitext')
                if isinstance(raw, dict):
                    raw = raw.get('*') or ''
                rows = parse_table(raw)
                # тип турбины — столбец после «Ст. №» (обычно 2-й)
                types = []
                for r in rows[1:]:
                    cells = [c for c in r if c]
                    if len(cells) >= 2:
                        t = cells[1]
                        if re.search(r'[А-ЯA-Z]{1,4}-\d', t) and len(t) < 60:
                            types.append(t)
                if types:
                    key = f'{title}::{s["line"]}'
                    out[key] = {'types': types, 'rows': rows[:30]}
                    print(f"{title[:34]:36s} [{s['line']:10s}] {', '.join(types[:8])}")
                time.sleep(0.6)
        time.sleep(0.7)
    p = os.path.join(HERE, 'wiki-turbine-tables.json')
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('save:', p)

if __name__ == '__main__':
    main()
