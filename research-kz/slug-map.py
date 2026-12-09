#!/usr/bin/env python3
"""Собирает все slug'и станций Казахстана с energybase (10 страниц)
и строит slug-map для целевых станций."""
import json, re, subprocess, sys, io, os, tempfile, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = 'https://energybase.ru/country/kazakhstan/power-plants'
ALL = os.path.join(HERE, 'energybase-all-slugs.json')
DST = os.path.join(HERE, 'energybase-slug-map.json')
TMP = tempfile.gettempdir()
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/124.0 Safari/537.36')

def get(url):
    p = os.path.join(TMP, 'eb-list.html')
    subprocess.run(['curl', '-sS', '-m', '40', '-A', UA, '-o', p, url],
                   check=False, timeout=45)
    with open(p, encoding='utf-8', errors='ignore') as f:
        return f.read()

def parse_cards(html):
    cards = []
    for m in re.finditer(
            r'href="(?:https://energybase\.ru)?(/power-plant/[^"?]+)"[^>]*>([^<]{3,100})<',
            html):
        slug, name = m.group(1), m.group(2).strip()
        cards.append({'slug': slug.replace('/power-plant/', ''), 'name': name})
    seen = set()
    uniq = []
    for c in cards:
        if c['slug'] not in seen:
            seen.add(c['slug'])
            uniq.append(c)
    return uniq

def norm(s):
    s = s.lower().replace('ё', 'е')
    s = re.sub(r'им\.?|имени|грэс|тэц|гтэс|гпэс|сэс|вэс|гэс|\(.*?\)|[«»"]', ' ', s)
    return re.sub(r'[^а-я0-9]+', '', s)

TARGETS = json.load(open(os.path.join(HERE, 'targets.json'), encoding='utf-8'))

def main():
    allp = []
    for page in range(1, 14):
        url = BASE + ('?page=' + str(page) if page > 1 else '')
        html = get(url)
        rows = parse_cards(html)
        print(f"page {page}: {len(rows)}")
        if not rows:
            break
        for r in rows:
            if r['slug'] not in [x['slug'] for x in allp]:
                allp.append(r)
        time.sleep(1.3)
    json.dump(allp, open(ALL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('всего slug\'ов:', len(allp))

    out = {}
    for t in TARGETS:
        tn = norm(t)
        best = None
        for c in allp:
            cn = norm(c['name'])
            if cn == tn or (len(cn) > 5 and (cn in tn or tn in cn)):
                best = c
                break
        if best:
            out[t] = best['slug']
            print(f"OK  {t:40s} -> {best['slug']}")
        else:
            print(f"--  {t:40s} нет в energybase")
    json.dump(out, open(DST, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('save:', DST, '| найдено', len(out), 'из', len(TARGETS))

if __name__ == '__main__':
    main()
