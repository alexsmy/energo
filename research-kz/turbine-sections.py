#!/usr/bin/env python3
"""Точное извлечение секций «Турбины», «Котлы», «Генераторы» из статей Википедии."""
import json, re, subprocess, sys, io, os, tempfile, urllib.parse, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

TITLES = [
 'Экибастузская ГРЭС-1', 'Аксуская ГРЭС', 'Жамбылская ГРЭС', 'Экибастузская ГРЭС-2',
 'Карагандинская ГРЭС-2', 'Карагандинская ТЭЦ-3', 'ТЭЦ-2 МАЭК', 'Астанинская ТЭЦ-2',
 'Павлодарская ТЭЦ-3', 'Петропавловская ТЭЦ-2', 'Алматинская ТЭЦ-2', 'Карагандинская ТЭЦ-2 (AQ TMW)',
 'Атырауская ТЭЦ', 'Усть-Каменогорская ТЭЦ', 'Павлодарская ТЭЦ-1', 'Рудненская ТЭЦ',
 'Жезказганская ТЭЦ', 'Степногорская ТЭЦ', 'Актюбинская ТЭЦ', 'Алматинская ТЭЦ-3',
 'Шымкентская ТЭЦ-3', 'Балхашская ТЭЦ', 'ТЭЦ-ПВС Карагандинского металлургического комбината',
 'Текелийская ТЭЦ-2', 'Согринская ТЭЦ', 'Таразская ТЭЦ-4', 'Уральская ТЭЦ', 'Риддерская ТЭЦ',
 'Уральская ГТЭС', 'Байконурская ТЭЦ', 'Кызылординская ТЭЦ-6', 'ТЭЦ АНПЗ', 'ТЭЦ НДФЗ',
 'Астанинская ТЭЦ-1', 'Шахтинская ТЭЦ (Казахстан)', 'Семипалатинская ТЭЦ-1', 'Кентауская ТЭЦ-5',
 'Шымкентская ТЭЦ-1', 'Шымкентская ТЭЦ-2', 'Экибастузская ТЭЦ', 'Костанайская ТЭЦ',
 'Карагандинская ГРЭС-1', 'Карагандинская ТЭЦ-1', 'ТЭЦ-1 МАЭК',
 'Капчагайская ГЭС', 'Шульбинская ГЭС', 'Бухтарминская ГЭС', 'Усть-Каменогорская ГЭС',
 'Мойнакская ГЭС', 'Шардаринская ГЭС', 'Тургусунская ГЭС',
]

WANT = ('турбины', 'котлы', 'генераторы', 'оборудование', 'энергоблоки',
        'основное оборудование', 'состав оборудования')

def api(params):
    url = 'https://ru.wikipedia.org/w/api.php?' + urllib.parse.urlencode(params)
    for attempt in range(3):
        p = tempfile.mktemp(prefix='kz-ex-', dir=tempfile.gettempdir())
        subprocess.run(['curl', '-sS', '-m', '30', '-A', 'research/1.0',
                        '-o', p, url], check=False, timeout=35)
        try:
            with open(p, encoding='utf-8', errors='ignore') as f:
                return json.load(f)
        except Exception:
            pass
        time.sleep(4)
    return {}

def clean_wt(wt):
    # режем вики-разметку до читаемого вида
    s = wt or ''
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'<ref[^>]*/>', '', s)
    s = re.sub(r'<ref[^>]*>.*?</ref>', '', s, flags=re.S)
    s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    s = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]+)\]\]', r'\1', s)
    s = re.sub(r'\[https?://\S+\s+([^\]]+)\]', r'\1', s)
    s = re.sub(r"'{2,}", '', s)
    s = re.sub(r'^[#=*]+ *', '', s, flags=re.M)
    s = re.sub(r'\n{3,}', '\n\n', s)
    return s.strip()

def main():
    out = {}
    for title in TITLES:
        d = api({'action': 'parse', 'format': 'json', 'prop': 'sections', 'page': title})
        secs = (d.get('parse') or {}).get('sections') or []
        want_idx = [s for s in secs if s.get('line', '').strip().lower() in WANT]
        got = {}
        for s in want_idx[:5]:
            wt = api({'action': 'parse', 'format': 'json', 'prop': 'wikitext',
                      'section': s['index'], 'page': title})
            raw = (wt.get('parse') or {}).get('wikitext')
            if isinstance(raw, dict):
                raw = raw.get('*') or ''
            got[s['line']] = clean_wt(raw)[:2500]
            time.sleep(0.7)
        if got:
            out[title] = got
            print(f"OK  {title[:44]:46s} секции: {', '.join(got.keys())}")
        else:
            print(f"--  {title[:44]:46s} нет секций оборудования")
        time.sleep(0.8)
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wiki-turbine-sections.json')
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('save:', p)

if __name__ == '__main__':
    main()
