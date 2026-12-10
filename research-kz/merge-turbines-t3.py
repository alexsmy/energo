#!/usr/bin/env python3
"""Merge турбин T3 (промысловые ГТЭС/ГПЭС)."""
import json, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = r'C:\Users\alexs\Downloads\energo'
P = os.path.join(ROOT, 'data', 'kz', 'plants-detail.json')
d = json.load(open(P, encoding='utf-8'))
T = {
 'P-TENGIZ4': 'GE Frame 9E (PG-9401) ×5 (проект FGP; индексы GT-9.3, GT-9.5)',
 'P-TENGIZ144': 'модель и количество ГТУ не раскрыты в открытых источниках (102–136 МВт)',
 'P-TENGIZ242': 'модель и количество ГТУ не раскрыты в открытых источниках (242 МВт)',
 'P-TENGIZ480': 'модель и количество ГТУ не раскрыты в открытых источниках (111 МВт)',
 'P-KASHAGAN': 'GE Frame 6 ×4 + 2 паровые турбины Nuovo Pignone (ПГУ 238–314 МВт)',
 'P-KARACHAGANAK': '4 ГТУ по 42 МВт (модель не установлена)',
 'P-JANAZHOL45': 'GE10-1 ×3 (ГТЭС-45)',
 'P-JANAZHOL': 'модели 11 ГТУ Жанажолской ГТЭС-56 не установлены',
 'P-KUMKOL': 'GE MS5001 (Frame 5) ×4',
 'P-KALAMKAS': 'Siemens SGT-800 ×2 (по 45 МВт)',
 'P-ZETYBAY': 'газопоршневая станция — газовые турбины не применяются',
 'P-AKSHABULAK': 'Hitachi H-25 ×3 (87 МВт)',
 'P-ZHANAOZEN': 'модель ГТУ не установлена (гибридный комплекс КМГ/Eni, 2026)',
 'P-TEZ': 'Siemens SGT-800 ×4 + паровые турбины Doosan MTD40 ×2 (ПГУ 310 МВт)',
 'P-SKZ': 'утилизационный паровой турбогенератор 16 МВт; газовые турбины отсутствуют',
}
for k, turb in T.items():
    d.setdefault(k, {})['turbines'] = turb
json.dump(d, open(P,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('T3 обновлено:', len(T))
