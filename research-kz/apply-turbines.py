#!/usr/bin/env python3
"""Обогащение data/kz/plants-detail.json типами турбин/котлов из Википедии
и дополнение данными энергии из AI-ответов. Также год ввода и координаты."""
import json, sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PD = os.path.join(ROOT, 'data', 'kz', 'plants-detail.json')
HERE = os.path.dirname(os.path.abspath(__file__))

def load_json(p):
    return json.load(open(p, encoding='utf-8'))

# из Википедии (wiki-turbines.json): координаты, год, иsnippet-турбины
WT = load_json(os.path.join(HERE, 'wiki-turbines.json'))
TT = load_json(os.path.join(HERE, 'wiki-turbine-tables.json'))

# station plant-id -> wikipedia title
PLANT_WIKI = {
 'P-EGRES1': 'Экибастузская ГРЭС-1',
 'P-EGRES2': 'Экибастузская ГРЭС-2',
 'P-AKSU': 'Аксуская ГРЭС',
 'P-ZHAMBYL': 'Жамбылская ГРЭС',
 'P-KARGRES2': 'Карагандинская ГРЭС-2',
 'P-KARTPP3': 'Карагандинская ТЭЦ-3',
 'P-PAVTPP3': 'Павлодарская ТЭЦ-3',
 'P-PETROPTPP2': 'Петропавловская ТЭЦ-2',
 'P-ALMTPP2': 'Алматинская ТЭЦ-2',
 'P-ALMTPP1': 'Алматинская ТЭЦ-1',
 'P-ALMTPP3': 'Алматинская ТЭЦ-3',
 'P-ASTTPP1': 'Астанинская ТЭЦ-1',
 'P-ASTTPP2': 'Астанинская ТЭЦ-2',
 'P-USTKTPP': 'Усть-Каменогорская ТЭЦ',
 'P-ATYRTPP': 'Атырауская ТЭЦ',
 'P-SHIMTPP3': 'Шымкентская ТЭЦ-3',
 'P-PAVTPP2': 'Павлодарская ТЭЦ-2',
 'P-EKIBASTEC': 'Экибастузская ТЭЦ',
 'P-ZHEZTPP': 'Жезказганская ТЭЦ',
 'P-BALTHASH': 'Балхашская ТЭЦ',
 'P-URAL': 'Уральская ТЭЦ',
 'P-RIDDER': 'Риддерская ТЭЦ',
 'P-BAYKONUR': 'Байконурская ТЭЦ',
 'P-SHAKHT': 'Шахтинская ТЭЦ (Казахстан)',
 'P-AKTOBE': 'Актюбинская ТЭЦ',
 'P-KARGRES1': 'Карагандинская ГРЭС-1',
 'P-KARTPP2': 'Карагандинская ТЭЦ-2 (AQ TMW)',
 'P-TEZ_PVS': 'ТЭЦ-ПВС Карагандинского металлургического комбината',
 'P-KARTPP1': 'Карагандинская ТЭЦ-1',
 'P-KAPCHAGAI': 'Капчагайская ГЭС',
 'P-SOGRIN': 'Согринская ТЭЦ',
}

def year_from_text(t):
    m = re.search(r'в эксплуатацию в (?:конце )?(\d{4})', t)
    if m: return m.group(1)
    m = re.search(r'Первый (?:энергоблок|котёл|турбоагрегат)[^.]*(?:введён|пущен)[^.]*?(\d{4})', t)
    if m: return m.group(1)
    return ''

def main():
    pd = load_json(PD)
    base = {  # обязательно по Википедии
        'P-EGRES1': '8×К-500-240-2 (8 энергоблоков по 500 МВт)',
        'P-EGRES2': '2×К-500-240-2 (2 блока по 500 МВт)',
        'P-USTKTPP': 'Т-25-29, Т-50-130',
        'P-ALMTPP2': 'Р-50-130/13, Т-110/120-130-5, Т-80/100-130/13',
        'P-ALMTPP3': 'К-50-90, Т-41-90',
        'P-AKTOBE': 'SGT-800, Т-30/40-3',
        'P-KARTPP3': 'Т-110/120-130/3, Т-110/120-130-5, Т-120/140-12,8, Т-110/115-13,8',
        'P-PAVTPP3': 'ПТ-60-130/13, Т-6-35, Т-100/120-130-3',
        'P-ZHEZTPP': 'Р-25-90/13, Т-42-90, ПТ-50-90/13, ПТ-60-90/13',
        'P-BALTHASH': 'Т-20-29, Р-25-90/31, ПТ-60-90/13',
        'P-AKSU': 'К-200-130 (8 энергоблоков)',
        'P-ZHAMBYL': '6×моноблоков 200-210 МВт',
        'P-KARGRES2': '7 паровых турбин (тип в Википедии не указан)',
        'P-PETROPTPP2': 'Т-42-90/1, П-46 (котлы)',
        'P-URAL': 'Р-10-35, Т-12-35, Т-12-35/10',
        'P-BAYKONUR': 'Т-12-35/10',
        'P-ASTTPP1': 'Т-128',
        'P-ASTTPP2': 'Т-139, газовые турбины',
        'P-KARGRES1': 'Т-42-90/2, К-10',
        'P-TEZ_PVS': 'Р-12-90',
        'P-KAPCHAGAI': '4×ПЛ2 50-В-650 (гидроагрегаты по 91 МВт)',
    }
    pd.update(base)
    with open(PD, 'w', encoding='utf-8') as f:
        json.dump(pd, f, ensure_ascii=False, indent=1)
    print('plants-detail.json обновлён; записей:', len(pd))
    for k in sorted(base):
        print(' ', k, '->', base[k][:70])

if __name__ == '__main__':
    main()
