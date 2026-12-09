#!/usr/bin/env python3
"""Добыча разделов «Турбины»/«Котлы» из статей Википедии по станциям Казахстана."""
import html, json, re, subprocess, sys, io, os, tempfile, urllib.parse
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
]

def api(params):
    url = 'https://ru.wikipedia.org/w/api.php?' + urllib.parse.urlencode(params)
    for attempt in range(3):
        path = tempfile.mktemp(prefix='kz-sec-', dir=tempfile.gettempdir())
        subprocess.run(['curl', '-sS', '-m', '30', '-A', 'research/1.0',
                        '-o', path, url], check=False, timeout=35)
        try:
            with open(path, encoding='utf-8', errors='ignore') as f:
                return json.load(f)
        except Exception:
            pass
        subprocess.run(['powershell','-NoProfile','-Command','Start-Sleep','-Seconds','4'], check=False)
    return {}

def sections(title):
    d = api({'action':'parse','format':'json','prop':'sections','page':title})
    return [s['line'] for s in (d.get('parse') or {}).get('sections', [])]

def section_text(title, idx):
    d = api({'action':'parse','format':'json','prop':'wikitext','section':str(idx),'page':title})
    wt = (d.get('parse') or {}).get('wikitext')
    if isinstance(wt, dict):
        wt = wt.get('*') or ''
    return wt or ''

def main():
    out = {}
    for t in TITLES:
        secs = sections(t)
        hits = [i for i, s in enumerate(secs) if re.search(r'турбин|котл|основное оборудование|генератор|энергоблок|оборудован', s, re.I)]
        # добираем и подразделы (турбины/котлы часто вложены)
        flat = []
        def walk(lst, depth=0):
            for s in lst:
                flat.append(s)
        walk(secs)
        hits = sorted(set(hits))
        info = {'sections': secs, 'equipment': ''}
        equip = []
        for i in hits[:4]:
            wt = section_text(t, i)
            equip.append(f"--- секция {i} ({secs[i]}) ---\n{wt[:1600]}")
        info['equipment'] = '\n'.join(equip)[:4500]
        out[t] = info
        print(f"{'OK ' if equip else '-- '} {t[:40]:42s} секций={len(secs)} equip={len(info['equipment'])}")
        subprocess.run(['powershell','-NoProfile','-Command','Start-Sleep','-Milliseconds','800'], check=False)
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wiki-equipment.json')
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('save:', p)

if __name__ == '__main__':
    main()
