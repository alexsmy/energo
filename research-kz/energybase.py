#!/usr/bin/env python3
"""Точечный сбор данных по целевым станциям Казахстана с energybase.ru.
Цель: для каждой из ~69 тепловых станций ≥10 МВт — оператор, мощность, тип,
топливо, контакты, количество закупок. Берём постранично, ищем совпадения по названию."""
import json, re, subprocess, sys, io, os, tempfile, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE = 'https://energybase.ru/country/kazakhstan/power-plants'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'energybase-plants.json')
TMP = tempfile.gettempdir()

# Нормализация для сравнения названий
def norm(s):
    s = s.lower()
    for a, b in [('ё', 'е'), ('й', 'и'), ('грэс', ''), ('тэц', ''), ('гтэс', ''),
                 ('гпэс', ''), ('сэс', ''), ('вэс', ''), ('гэс', ''),
                 ('им.', ''), ('им', ''), (' Tanner', '')]:
        s = s.replace(a, b)
    s = re.sub(r'[^а-я0-9a-z]+', '', s)
    return s

# Целевые станции (из AI-списка 69 + крупные ГЭС)
TARGETS = [
 'Экибастузская ГРЭС-1', 'Аксуская ГРЭС', 'Жамбылская ГРЭС', 'Экибастузская ГРЭС-2',
 'Карагандинская ГРЭС-2', 'Карагандинская ТЭЦ-3', 'ТЭЦ-2 МАЭК', 'ТЭС МАЭК',
 'ГТЭС-4 Тенгиз', 'Астанинская ТЭЦ-2', 'Павлодарская ТЭЦ-3', 'Петропавловская ТЭЦ-2',
 'Алматинская ТЭЦ-2', 'Карагандинская ТЭЦ-2', 'Атырауская ТЭЦ', 'Усть-Каменогорская ТЭЦ',
 'Павлодарская ТЭЦ-1', 'ГТЭС Кашаган', 'ГТЭС-310 Карабатан', 'Рудненская ТЭЦ',
 'Жезказганская ТЭЦ', 'ГТЭС-242', 'Кызылординская ПГУ-240', 'ТЭЦ-ПВС Карметкомбината',
 'Степногорская ТЭЦ', 'Актюбинская ТЭЦ', 'Алматинская ТЭЦ-3', 'Шымкентская ТЭЦ-3',
 'Жанажолская ПТЭС-160', 'Карачаганакская ГТЭС', 'Алматинская ТЭЦ-1', 'Балхашская ТЭЦ',
 'ГТЭС-144', 'ТЭЦ АЗФ', 'Жанажолская ГТЭС-120', 'ГТЭС Жанаозен', 'ГТЭС-480',
 'Павлодарская ТЭЦ-2', 'ГТЭС Кумколь', 'ГТЭС Каламкас', 'ГТЭС Акшабулак',
 'Карагандинская ТЭЦ-2', 'Текелийская ТЭЦ-2', 'ТЭЦ-1 МАЭК', 'Согринская ТЭЦ',
 'Кызылординская ТЭЦ-6', 'Таразская ТЭЦ-4', 'Уральская ТЭЦ', 'Риддерская ТЭЦ',
 'Уральская ГТЭС', 'Байконурская ТЭЦ', 'Кызылординская ГТЭС-46', 'Жанажолская ГТЭС-45',
 'ГПЭС КазАзот', 'Карагандинская ТЭЦ-1', 'ГПЭС Жетыбай', 'ТЭЦ АНПЗ', 'ТЭЦ НДФЗ',
 'Астанинская ТЭЦ-1', 'ГТУ СКЗ-U', 'Шахтинская ТЭЦ', 'Семипалатинская ТЭЦ-1',
 'Шымкентская ТЭЦ-1', 'ГПЭС Алибекмола', 'Кентауская ТЭЦ-5', 'Шымкентская ТЭЦ-2',
 'Экибастузская ТЭЦ', 'Костанайская ТЭЦ', 'ГПЭС Каламкас',
 # крупные ГЭС ≥50 МВт
 'Капчагайская ГЭС', 'Шульбинская ГЭС', 'Бухтарминская ГЭС', 'Усть-Каменогорская ГЭС',
 'Мойнакская ГЭС', 'Шардаринская ГЭС',
]

def get(url):
    p = os.path.join(TMP, 'eb-page.html')
    subprocess.run(['curl', '-sS', '-m', '40', '-A',
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                    '(KHTML, like Gecko) Chrome/124.0 Safari/537.36',
                    '-o', p, url], check=False, timeout=45)
    with open(p, encoding='utf-8', errors='ignore') as f:
        return f.read()

def parse_cards(html):
    """Карточки станций: блоки с ссылкой /power-plant/<slug>."""
    cards = []
    # режем страницу по карточкам
    blocks = re.split(r'(?=<a[^>]+href="(?:https://energybase.ru)?/power-plant/)', html)
    for b in blocks:
        m = re.search(r'href="(?:https://energybase\.ru)?(/power-plant/[^"?]+)"', b)
        if not m:
            continue
        slug = m.group(1)
        # имя станции — первый заметный текст после ссылки
        name = ''
        nm = re.search(r'href="(?:https://energybase\.ru)?/power-plant/[^"]+"[^>]*>\s*([^<]{3,100})', b)
        if nm:
            name = nm.group(1).strip()
        if not name:
            nm2 = re.search(r'>([А-ЯЁ][^<>]{3,90})</', b)
            name = nm2.group(1).strip() if nm2 else ''
        # оператор
        op = ''
        om = re.search(r'Генерирующая компания\s*</?[^>]*>?\s*([^<]{3,120})', b)
        if om:
            op = om.group(1).strip()
        text = re.sub(r'<[^>]+>', ' ', b)
        text = re.sub(r'\s+', ' ', text)
        cap = ''
        cm = re.search(r'Электрическая мощность\s*([\d\s,.]+)\s*МВт', text)
        if cm:
            cap = cm.group(1).strip()
        therm = ''
        tm = re.search(r'Тепловая мощность\s*([\d\s,.]+)\s*Гкал', text)
        if tm:
            therm = tm.group(1).strip()
        typ = ''
        ty = re.search(r'Тип\s*\(([^)]+)\)', text)
        if ty:
            typ = ty.group(1).strip()
        fuel = ''
        fm = re.search(r'Основное топливо\s*([A-Za-zА-Яа-яё, ]{3,40})', text)
        if fm:
            fuel = fm.group(1).strip()
        tend = ''
        td = re.search(r'Закупки\s*(\d+)', text)
        if td:
            tend = td.group(1)
        if name:
            cards.append({'slug': slug, 'name': name, 'operator': op, 'capacity': cap,
                          'thermal': therm, 'type': typ, 'fuel': fuel, 'tenders': tend})
    return cards

def main():
    allp = []
    for page in range(1, 13):
        url = BASE + ('?page=' + str(page) if page > 1 else '')
        html = get(url)
        rows = parse_cards(html)
        print(f"page {page}: карточек {len(rows)}")
        if not rows:
            break
        for r in rows:
            if not any(o['slug'] == r['slug'] for o in allp):
                allp.append(r)
        time.sleep(1.5)
    #слияние с целями
    tnorm = {}
    for t in TARGETS:
        key = norm(t)
        tnorm.setdefault(key, []).append(t)
    matched = []
    for c in allp:
        k = norm(c['name'])
        hit = tnorm.get(k) or [None]
        # слабое совпадение: ключ цели входит в ключ карты или наоборот
        if not hit[0]:
            for k2, v in tnorm.items():
                if k2 and (k2 in k or k in k2) and len(k) > 6:
                    hit = v
                    break
        if hit[0]:
            c['target'] = hit[0]
            matched.append(c)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump({'totalParsed': len(allp), 'matched': matched}, f, ensure_ascii=False, indent=1)
    print('save:', OUT, '| распарсено', len(allp), '| сопоставлено с целями', len(matched))
    for m in matched:
        print(f"  {m['name'][:36]:38s} {m['capacity']:>10s} {m['operator'][:34]:36s} tend={m['tenders']}")

if __name__ == '__main__':
    main()
