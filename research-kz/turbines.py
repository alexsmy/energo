#!/usr/bin/env python3
"""Сбор типов турбин электростанций Казахстана через Wikipedia API.
Для каждой станции: полный текст статьи, координаты, поиск маркировок турбин.
Маркировки: К-xxx, Т-xxx, ПТ-xxx, Р-xxx, ПР-xxx, АТ-xxx, ГТЭ-xxx, LM, Siemens, GE, Ansaldo и др.
"""
import html
import json
import re
import subprocess
import sys
import io
import os
import tempfile
import urllib.parse

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Все станции списка (AI-запрос 4) + уже представленные в реестре
STATIONS = {
    # name -> wikipedia title (если пусто — ищем по названию)
    'Экибастузская ГРЭС-1': 'Экибастузская ГРЭС-1',
    'Аксуская ГРЭС': 'Аксуская ГРЭС',
    'Жамбылская ГРЭС': 'Жамбылская ГРЭС',
    'Экибастузская ГРЭС-2': 'Экибастузская ГРЭС-2',
    'Карагандинская ГРЭС-2': 'Карагандинская ГРЭС-2',
    'Карагандинская ТЭЦ-3': 'Карагандинская ТЭЦ-3',
    'ТЭЦ-2 МАЭК': '',
    'ТЭС МАЭК': 'Мангистауский атомно-энергетический комбинат',
    'Астанинская ТЭЦ-2': 'Астанинская ТЭЦ-2',
    'Павлодарская ТЭЦ-3': 'Павлодарская ТЭЦ-3',
    'Петропавловская ТЭЦ-2': 'Петропавловская ТЭЦ-2',
    'Алматинская ТЭЦ-2': 'Алматинская ТЭЦ-2',
    'Карагандинская ТЭЦ-2': 'Карагандинская ТЭЦ-2 (AQ TMW)',
    'Атырауская ТЭЦ': 'Атырауская ТЭЦ',
    'Усть-Каменогорская ТЭЦ': 'Усть-Каменогорская ТЭЦ',
    'Павлодарская ТЭЦ-1': '',
    'Рудненская ТЭЦ': 'Рудненская ТЭЦ',
    'Жезказганская ТЭЦ': 'Жезказганская ТЭЦ',
    'Степногорская ТЭЦ': 'Степногорская ТЭЦ',
    'Актюбинская ТЭЦ': 'Актюбинская ТЭЦ',
    'Алматинская ТЭЦ-3': 'Алматинская ТЭЦ-3',
    'Шымкентская ТЭЦ-3': 'Шымкентская ТЭЦ-3',
    'Балхашская ТЭЦ': 'Балхашская ТЭЦ',
    'ТЭЦ-ПВС Карметкомбината': 'ТЭЦ-ПВС Карагандинского металлургического комбината',
    'Текелийская ТЭЦ-2': '',
    'Согринская ТЭЦ': 'Согринская ТЭЦ',
    'Таразская ТЭЦ-4': '',
    'Уральская ТЭЦ': 'Уральская ТЭЦ',
    'Риддерская ТЭЦ': 'Риддерская ТЭЦ',
    'Уральская ГТЭС': '',
    'Байконурская ТЭЦ': '',
    'Кызылординская ТЭЦ-6': '',
    'ТЭЦ АНПЗ': '',
    'ТЭЦ НДФЗ': '',
    'Астанинская ТЭЦ-1': 'Астанинская ТЭЦ-1',
    'Шахтинская ТЭЦ': 'Шахтинская ТЭЦ (Казахстан)',
    'Семипалатинская ТЭЦ-1': 'Семипалатинская ТЭЦ-1',
    'Кентауская ТЭЦ-5': '',
    'Шымкентская ТЭЦ-1': 'Шымкентская ТЭЦ-1',
    'Шымкентская ТЭЦ-2': 'Шымкентская ТЭЦ-2',
    'Экибастузская ТЭЦ': 'Экибастузская ТЭЦ',
    'Костанайская ТЭЦ': '',
    'Карагандинская ГРЭС-1': 'Карагандинская ГРЭС-1',
    'Карагандинская ТЭЦ-1': 'Карагандинская ТЭЦ-1',
    'ТЭЦ-1 МАЭК': '',
    'Капчагайская ГЭС': 'Капчагайская ГЭС',
    'Шульбинская ГЭС': 'Шульбинская ГЭС',
    'Бухтарминская ГЭС': 'Бухтарминская ГЭС',
    'Усть-Каменогорская ГЭС': 'Усть-Каменогорская ГЭС',
    'Мойнакская ГЭС': 'Мойнакская ГЭС',
    'Шардаринская ГЭС': 'Шардаринская ГЭС',
    'Тургусунская ГЭС': 'Тургусунская ГЭС',
}

TURBINE_PAT = re.compile(
    r'\b([КТПРАПР-]{1,3}-\d{2,3}(?:[/-]\d{2,3})*(?:/\d{2,3})?)\b|'
    r'\b(К-\d{3})\b|'
    r'\b(Т-\d{2,3}(?:-\d+)?)\b|'
    r'\b(ПТ-\d{2,3}(?:/\d{2,3})*)\b|'
    r'\b(ГТЭ-\d{2,3})\b|'
    r'(?: Siemens | LM\d+ | SGT5 | Ansaldo | General Electric | GE )',
    re.IGNORECASE)


def api(params):
    url = 'https://ru.wikipedia.org/w/api.php?' + urllib.parse.urlencode(params)
    for attempt in range(4):
        path = tempfile.mktemp(prefix='kz-turbine-', dir=tempfile.gettempdir())
        subprocess.run(['curl', '-sS', '-m', '30', '-A',
                        'Mozilla/5.0 (X11; Linux x86_64) research/1.0',
                        '-o', path, url], check=False, timeout=35)
        try:
            with open(path, encoding='utf-8', errors='ignore') as f:
                d = json.load(f)
        except Exception:
            d = {}
        if 'query' in d:
            return d
        # rate-limit или временная ошибка — ждём и повторяем
        subprocess.run(['powershell', '-NoProfile', '-Command',
                        'Start-Sleep', '-Seconds', str(5 + attempt * 5)], check=False)
    return {}


def fetch_full(title):
    """Полный текст статьи (не только intro)."""
    return api({
        'action': 'query', 'format': 'json', 'redirects': 1,
        'prop': 'extracts|coordinates', 'explaintext': 1, 'colimit': 'max',
        'titles': title,
    })


def main():
    out = {}
    for name, title in STATIONS.items():
        t = title or name
        data = fetch_full(t)
        pages = (data.get('query') or {}).get('pages') or {}
        info = {'query': t, 'title': '', 'found': False, 'coords': '',
                'turbines': [], 'snippet': ''}
        for page in pages.values():
            info['title'] = page.get('title', '')
            if page.get('missing'):
                break
            info['found'] = True
            c = page.get('coordinates')
            if c:
                info['coords'] = f"{c[0]['lat']},{c[0]['lon']}"
            text = html.unescape(page.get('extract', '') or '')
            # ищем маркировки
            found = set()
            for m in re.finditer(
                r'([КТПРА]-\d{2,3}(?:[/-]\d{1,3})*(?:/\d{1,3})?|ГТЭ-\d{2,3}|'
                r'LM\d+(?:\.\d+)?|SGT5?-\d+[A-Z]?|Ansaldo\s+AE\d+\.\d+[A-Z]?)',
                text):
                found.add(m.group(1))
            info['turbines'] = sorted(found)
            #段 с упоминанием турбин/котлов
            snip = ''
            for para in re.split(r'\n+', text):
                if re.search(r'турбин|котл|энергоблок|турбоагрегат|ПГУ|ГТУ', para, re.I):
                    snip += para.strip() + '\n'
            info['snippet'] = snip[:2200]
        out[name] = info
        flag = 'OK ' if info['found'] else 'MISS'
        print(f"{flag} {name:34s} -> {info['title'][:40]:40s} "
              f"turb={','.join(info['turbines'])[:60]}")
        # вежливая пауза между запросами
        subprocess.run(['powershell', '-NoProfile', '-Command',
                        'Start-Sleep', '-Milliseconds', '1200'], check=False)
    dirpath = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(dirpath, 'wiki-turbines.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('\nСохранено: research-kz/wiki-turbines.json')


if __name__ == '__main__':
    main()
