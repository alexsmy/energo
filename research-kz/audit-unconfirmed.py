#!/usr/bin/env python3
"""Инвентаризация полей «не подтверждены» и пустых полей в реестре KZ.
Группирует по полю и по организации, считает общее количество."""
import csv, sys, io, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENT = os.path.join(ROOT, 'data', 'kz', 'entities.tsv')
FIELDS = ['name','full','type','activity','region','address','phone','email','site',
          'procUrl','inn','kpp','ogrn','ceo','contact','method','etp','capacity',
          'status','conf','sources','notes','chiefEngineer','chiefDesigner',
          'procContact','procPhone','procEmail','tech']

rows = list(csv.DictReader(open(ENT, encoding='utf-8'), delimiter='|'))
print('Организаций:', len(rows))
by_field = {}
by_org = []
for r in rows:
    miss, empty = [], []
    for f in FIELDS:
        v = r.get(f, '')
        if v == 'не подтверждены':
            miss.append(f)
            by_field.setdefault(f, []).append(r['id'])
        elif not v and f not in ('kpp','ogrn','contact','procContact','procPhone','procEmail','chiefEngineer','chiefDesigner','status'):
            empty.append(f)
    if miss or empty:
        by_org.append((r['id'], r['name'], r['kind'], miss, empty))

print('\n=== ПО ПОЛЯМ (не подтверждены) ===')
for f, ids in sorted(by_field.items(), key=lambda x: -len(x[1])):
    print(f'{f:20s} {len(ids):3d}  {", ".join(ids[:14])}{" ..." if len(ids)>14 else ""}')

print('\n=== ПО ОРГАНИЗАЦИЯМ ===')
for oid, name, kind, miss, empty in by_org:
    parts = []
    if miss: parts.append('НЕПОДТВ: ' + ','.join(miss))
    if empty: parts.append('ПУСТО: ' + ','.join(empty))
    print(f'{oid:18s} [{kind:7s}] {name[:36]:38s} {" | ".join(parts)}')

print('\nИТОГО организаций с пробелами:', len(by_org),
      '| всего неподтверждённых полей:', sum(len(v) for v in by_field.values()))
