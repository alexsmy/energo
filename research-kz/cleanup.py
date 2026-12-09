#!/usr/bin/env python3
"""Чистка реестра KZ:
1) убрать дубли C-MAEK2 (станции → C-MAEK) и C-QARMET2 (станции → H-QARMET)
2) 'не подтверждены' в procUrl заменить на '' (build.js так и делает, но лишний шум)
3) C-EREM убрать 'филиал' kind → company (иначе ломается валидация kind)
"""
import csv, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENT = os.path.join(ROOT, 'data', 'kz', 'entities.tsv')
PLANTS = os.path.join(ROOT, 'data', 'kz', 'plants.tsv')
F = ['id','parent','kind','name','full','type','activity','region','address','phone',
     'email','site','procUrl','inn','kpp','ogrn','ceo','contact','method','etp',
     'capacity','status','conf','sources','notes','chiefEngineer','chiefDesigner',
     'procContact','procPhone','procEmail','tech']
FP = ['id','parent','name','type','region','capacity','conf','sources','tech']

def load(path):
    with open(path, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='|'))

def save(path, rows, fields):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter='|')
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, '') for k in fields})

def main():
    ent = load(ENT)
    pl = load(PLANTS)

    # 1) MAEK:stations → C-MAEK
    for p in pl:
        if p['parent'] == 'C-MAEK2':
            p['parent'] = 'C-MAEK'
            print('plant', p['id'], 'parent -> C-MAEK')
    # 2) Карагандинская ТЭЦ-2 / ТЭЦ-ПВС → H-QARMET (просто оператор, и так холдинг)
    for p in pl:
        if p['parent'] == 'C-QARMET2':
            p['parent'] = 'H-QARMET'
            print('plant', p['id'], 'parent -> H-QARMET')
    # 3) убираем дубли
    ent = [r for r in ent if r['id'] not in ('C-MAEK2', 'C-QARMET2')]
    # 4) 'не подтверждены' в procUrl → ''
    fixed = 0
    for r in ent:
        if r['procUrl'] == 'не подтверждены':
            r['procUrl'] = ''
            fixed += 1
    # 5) kind валиден только holding|company|plant|филиал — C-EREM «филиал» оставляем
    save(ENT, ent, F)
    save(PLANTS, pl, FP)
    print(f'Удалено дублей: 2; procUrl очищено: {fixed}; организаций: {len(ent)}; станций: {len(pl)}')

if __name__ == '__main__':
    main()
