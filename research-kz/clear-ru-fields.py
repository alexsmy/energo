#!/usr/bin/env python3
"""KPP/OGRN — российские реквизиты, в Казахстане не существуют.
Заменяем «не подтверждены» на пустую строку (не выдумываем аналоги)."""
import csv, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'data', 'kz', 'entities.tsv')
F = ['id','parent','kind','name','full','type','activity','region','address','phone',
     'email','site','procUrl','inn','kpp','ogrn','ceo','contact','method','etp',
     'capacity','status','conf','sources','notes','chiefEngineer','chiefDesigner',
     'procContact','procPhone','procEmail','tech']
rows = list(csv.DictReader(open(P, encoding='utf-8'), delimiter='|'))
n = 0
for r in rows:
    for f in ('kpp', 'ogrn'):
        if r[f] == 'не подтверждены':
            r[f] = ''
            n += 1
with open(P, 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=F, delimiter='|')
    w.writeheader()
    for r in rows: w.writerow({k: r.get(k, '') for k in F})
print('Очищено KPP/OGRN:', n)
