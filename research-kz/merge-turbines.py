#!/usr/bin/env python3
"""Merge типов турбин в plants-detail.json без потери остальных полей."""
import json, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = r'C:\Users\alexs\Downloads\energo'
P = os.path.join(ROOT, 'data', 'kz', 'plants-detail.json')
d = json.load(open(P, encoding='utf-8'))
T = {
 'P-EGRES1': '8×К-500-240-2 (8 энергоблоков по 500 МВт; блок №1 модернизирован до 540 МВт в 12.2024)',
 'P-EGRES2': '2×К-500-240-2 (2 блока по 500 МВт)',
 'P-AKSU': 'К-200-130 (8 энергоблоков, модернизированы)',
 'P-ZHAMBYL': '6×моноблоков по 200–210 МВт',
 'P-KARGRES2': '7 паровых турбин (тип не указан в открытых источниках)',
 'P-KARTPP3': 'Т-110/120-130/3, Т-110/120-130-5, Т-120/140-12,8, Т-110/115-13,8',
 'P-PAVTPP3': 'ПТ-60-130/13, Т-6-35, Т-100/120-130-3',
 'P-PETROPTPP2': 'Т-42-90/1, П-46 (котлы)',
 'P-ALMTPP2': 'Р-50-130/13, Т-110/120-130-5, Т-80/100-130/13',
 'P-ALMTPP3': 'К-50-90, Т-41-90',
 'P-USTKTPP': 'Т-25-29, Т-50-130',
 'P-ATYRTPP': 'ПТ-25-90/10, ПТ-60-90/13, газовые турбины (с 2015)',
 'P-ASTTPP1': 'Т-128',
 'P-ASTTPP2': 'Т-139, газовые турбины',
 'P-KARGRES1': 'Т-42-90/2, К-10',
 'P-TEZ_PVS': 'Р-12-90',
 'P-URAL': 'Р-10-35, Т-12-35, Т-12-35/10',
 'P-BAYKONUR': 'Т-12-35/10',
 'P-AKTOBE': 'SGT-800, Т-30/40-3',
 'P-ZHEZTPP': 'Р-25-90/13, Т-42-90, ПТ-50-90/13, ПТ-60-90/13',
 'P-BALTHASH': 'Т-20-29, Р-25-90/31, ПТ-60-90/13',
 'P-SHAKHT': 'тип турбин не найден в открытых источниках',
 'P-KAPCHAGAI': '4×ПЛ2 50-В-650 (гидроагрегаты по 91 МВт)',
}
for k, v in T.items():
    if k not in d:
        d[k] = {}
    d[k]['turbines'] = v
json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('Турбин добавлено:', len(T), '| всего detail:', len(d))
