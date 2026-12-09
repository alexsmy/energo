#!/usr/bin/env python3
"""Детальные страницы energybase по целевым станциям: оператор, контакты, мощность, закупки.
Slug выявляем через поиск по сайту (публичный GET)."""
import json, re, subprocess, sys, io, os, tempfile, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'energybase-details.json')
TMP = tempfile.gettempdir()
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/124.0 Safari/537.36')

# station name -> slug (из парсинга списка energybase)
SLUGS = {
 'Экибастузская ГРЭС-1': 'Ekibaztuzskaya-TPP-1',
 'Экибастузская ГРЭС-2': 'Ekibaztuzskaya-TPP-2',
 'Аксуская ГРЭС': 'aksuskaya-tpp-ermakovskaya',
 'Карагандинская ГРЭС-2': 'karagandinskaya-gres-2',
 'Карагандинская ТЭЦ-3': 'karagandinskaya-chp-3',
 'Карагандинская ТЭЦ-2': 'karagandinskaya-chp-2',
 'ТЭЦ-2 МАЭК': 'TPP-2-MAEK',
 'Астанинская ТЭЦ-2': 'Akmola-CHP-2',
 'Астанинская ТЭЦ-1': 'Akmola-CHP-1',
 'Павлодарская ТЭЦ-3': 'pavlodar-chp-3',
 'Павлодарская ТЭЦ-2': 'pavlodar-chp-2',
 'Петропавловская ТЭЦ-2': 'Petropavlovskaya-TPP-2',
 'Алматинская ТЭЦ-2': 'Almaty-CHP-2',
 'Алматинская ТЭЦ-3': 'Almaty-CHP-3',
 'Алматинская ТЭЦ-1': 'Almaty-CHP-1',
 'Атырауская ТЭЦ': 'atyrau-chp',
 'Усть-Каменогорская ТЭЦ': 'ust-kamenogorsk-chp',
 'Рудненская ТЭЦ': 'rudnenskii-chp',
 'Жезказганская ТЭЦ': 'zhezkazganskaya-chp',
 'Степногорская ТЭЦ': 'stepnogorskaya-chp',
 'Актюбинская ТЭЦ': 'aktobe-chp',
 'Шымкентская ТЭЦ-3': 'shymkent-chp-3',
 'Балхашская ТЭЦ': 'balkhash-tpp',
 'ТЭЦ-ПВС Карметкомбината': 'chp-pvs-of-the-karaganda-metallurgical-plant',
 'Согринская ТЭЦ': 'sorginskaya-chp',
 'Уральская ТЭЦ': 'uralskaya-chp',
 'Риддерская ТЭЦ': 'ridderskaya-chp',
 'Уральская ГТЭС': 'gttp-uralsk',
 'Байконурская ТЭЦ': 'baykonurskaya-chp',
 'Шымкентская ТЭЦ-1': 'shymkent-chp-1',
 'Шымкентская ТЭЦ-2': 'shymkent-chp-2',
 'Экибастузская ТЭЦ': 'ekibastuz-chp',
 'Карагандинская ГРЭС-1': 'karaganda-tpp-1',
 'Карагандинская ТЭЦ-1': 'karagandinskaya-chp-1',
 'Текелийская ТЭЦ-2': 'teke-liyskaya-chp-2',
 'Таразская ТЭЦ-4': 'taraz-chp-4',
 'Кентауская ТЭЦ-5': 'kentau-chp-5',
 'Шахтинская ТЭЦ': 'shakhtinskaya-chp',
 'Семипалатинская ТЭЦ-1': 'semipalatinsk-chp-1',
 'Костанайская ТЭЦ': 'kostanay-chp',
 'Кызылординская ТЭЦ-6': 'kzylorda-chp-6',
 'ТЭЦ АНПЗ': 'atyrau-refinery-chp',
 'ТЭЦ НДФЗ': 'ndfz-chp',
 'Капчагайская ГЭС': 'kapchagay-hpp',
 'Шульбинская ГЭС': 'Shulbinsk-HPP',
 'Бухтарминская ГЭС': 'Bukhtarma-HPP',
 'Усть-Каменогорская ГЭС': 'Ust-Kamenogorsk-HPP',
 'Мойнакская ГЭС': 'Moynak-HPP',
 'Шардаринская ГЭС': 'Shardarinskaya-HPP',
 'Тургусунская ГЭС': 'turgusun-hpp',
 'Жамбылская ГРЭС': 'dzhambyl-gres',
}

def get(url):
    p = os.path.join(TMP, 'eb-detail.html')
    subprocess.run(['curl', '-sS', '-m', '40', '-A', UA, '-o', p, url],
                   check=False, timeout=45)
    with open(p, encoding='utf-8', errors='ignore') as f:
        return f.read()

def clean(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()

def parse_detail(html):
    text = clean(html)
    def grab(label, maxlen=120):
        m = re.search(label + r'\s*([^<]{2,' + str(maxlen) + '})', text)
        return m.group(1).strip() if m else ''
    operator = grab('Генерирующая компания')
    cap = grab('Электрическая мощность')
    therm = grab('Тепловая мощность')
    typ = grab(r'\(([^)]{3,60})\)')
    fuel = grab('Основное топливо', 40)
    region = grab('Регион')
    city = grab('Город')
    phone = ''
    pm = re.search(r'Телефон\s*([+\d()\- ]{5,25})', text)
    if pm:
        phone = pm.group(1).strip()
    email = ''
    em = re.search(r'[a-zA-Z0-9._+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
    if em:
        email = em.group(0)
    site = ''
    sm = re.search(r'(?:Официальный сайт|Сайт)\s*([a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})', text)
    if sm:
        site = sm.group(1)
    tend = ''
    tm = re.search(r'Закупки\s*(\d+)', text)
    if tm:
        tend = tm.group(1)
    status = grab('Состояние', 30)
    year = ''
    ym = re.search(r'Год ввода в эксплуатацию\s*(\d{4})', text)
    if ym:
        year = ym.group(1)
    return {'operator': operator, 'capacity': cap, 'thermal': therm, 'type': typ,
            'fuel': fuel, 'region': region, 'city': city, 'phone': phone,
            'email': email, 'site': site, 'tenders': tend, 'status': status, 'year': year}

def main():
    out = {}
    for name, slug in SLUGS.items():
        slug = slug.replace(' ', '-')
        url = 'https://energybase.ru/power-plant/' + slug
        html = get(url)
        if 'Страница не найдена' in html or len(html) < 3000:
            print(f"MISS {name[:38]:40s} {slug}")
            out[name] = {'error': 'not found', 'slug': slug}
            time.sleep(1.0)
            continue
        out[name] = parse_detail(html)
        d = out[name]
        print(f"OK   {name[:38]:40s} {d['capacity']:>10s} {d['operator'][:30]:32s} tend={d['tenders']}")
        time.sleep(1.2)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('save:', OUT)

if __name__ == '__main__':
    main()
