#!/usr/bin/env python3
"""Аккуратный парсер детальных страниц energybase: Только чёткие поля.
Работает по «property-label / property-value» структуре HTML."""
import json, re, subprocess, sys, io, os, tempfile, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'energybase-clean.json')
TMP = tempfile.gettempdir()
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/124.0 Safari/537.36')

SLUGS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    'energybase-slug-map.json'), encoding='utf-8'))

def get(url):
    p = os.path.join(TMP, 'eb-c.html')
    subprocess.run(['curl', '-sS', '-m', '40', '-A', UA, '-o', p, url],
                   check=False, timeout=45)
    with open(p, encoding='utf-8', errors='ignore') as f:
        return f.read()

def strip(s):
    return re.sub(r'\s+', ' ', s or '').strip()

def parse(html):
    out = {}
    # парные свойства: <span class="property-label">X</span> <...>value</...>
    pairs = re.findall(
        r'<span class="property-label"[^>]*>\s*([^<]+?)\s*</span>'
        r'(?:\s*</div>)?(?:\s*<div[^>]*>)?\s*(?:<a[^>]*>)?\s*([^<]+?)\s*(?:</a>)?\s*(?:</div>)?',
        html)
    for k, v in pairs:
        k = strip(re.sub(r'<[^>]+>', '', k))
        v = strip(re.sub(r'<[^>]+>', '', v))
        if k and v and k not in out:
            out[k] = v
    # телефон/почта/сайт — по уникальным паттернам
    for pat, key in [
        (r'Телефон\s*(?:</[^>]+>\s*)*?\s*([+][\d()\- ]{5,30})', 'phone'),
        (r'([a-zA-Z0-9._+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', 'email'),
        (r'Официальный сайт\s*</?[^>]*>\s*([a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})', 'site'),
    ]:
        m = re.search(pat, html)
        if m and key not in out:
            out[key] = strip(m.group(1))
    # закупки: «Закупки N» в карточке
    m = re.search(r'>Закупки</[^>]+>\s*<?[^>]*>?\s*(\d+)', html)
    if m:
        out['tenders'] = m.group(1)
    return out

def main():
    res = {}
    for name, slug in SLUGS.items():
        url = 'https://energybase.ru/power-plant/' + slug
        html = get(url)
        if 'Страница не найдена' in html or len(html) < 3000:
            print(f"MISS {name[:40]:42s} {slug}")
            res[name] = {'error': '404', 'slug': slug}
            time.sleep(1.0)
            continue
        d = parse(html)
        res[name] = d
        keep = {k: d.get(k, '') for k in
                ('Генерирующая компания', 'Электрическая мощность', 'Тепловая мощность',
                 'Регион', 'Город', 'Тип', 'Основное топливо', 'Состояние',
                 'Год ввода в эксплуатацию', 'phone', 'email', 'site', 'tenders')}
        print(f"OK   {name[:40]:42s} {keep.get('Электрическая мощность','')[:12]:>12s} "
              f"{(keep.get('Генерирующая компания') or '')[:30]:32s} "
              f"tend={keep.get('tenders','')} site={(keep.get('site') or '')[:24]}")
        time.sleep(1.1)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print('save:', OUT)

if __name__ == '__main__':
    main()
