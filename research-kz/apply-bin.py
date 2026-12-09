#!/usr/bin/env python3
"""Применение собранных данных к data/kz/entities.tsv.
1) БИН операторов ТЭС (из AI-запросов 5/6/7, где есть подтверждение)
2) Контакты станций из energybase-clean.json
3) telecom channels. Все изменения логируются."""
import csv, json, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENT = os.path.join(ROOT, 'data', 'kz', 'entities.tsv')
RZ = os.path.dirname(os.path.abspath(__file__))
F = ['id','parent','kind','name','full','type','activity','region','address','phone',
     'email','site','procUrl','inn','kpp','ogrn','ceo','contact','method','etp',
     'capacity','status','conf','sources','notes','chiefEngineer','chiefDesigner',
     'procContact','procPhone','procEmail','tech']

# БИН: id -> (БИН, confidence) — приоритет uchet.kz > AI
BIN_UPDATE = {
    # подтверждено uchet.kz / карточками
    'C-KTMZ': '060540007739',
    'C-ESS': '100240001362',
    'C-QAMQOR': '030440000940',
    'C-TEMIRZHOL': '030140002252',
    'C-MREK': '920440000302',
    'C-KPO': '981141001567',
    'C-AIRA': '010940000162',
    # AI-запрос 7 (холдинги) + сниппеты uchet.kz
    'H-SAMRUK-ENERGY': '070540008194',
    'H-KEGOC': '970740000838',
    'H-QGP': '221140900098',
    'C-CAZ': '080840005767',
    'H-KAZMYSMYS': '050140000656',
    'H-QARMET': '951140000042',
    'H-ERG': '140440023625',
    'H-KTZh': '020540003431',
    'H-KI': '030440000693',
    'H-QAZAQGAZ': '000340002165',
    'H-KMG': '020240000555',
    'C-AZHK': '960840000483',
    'C-OESK': '990340002992',
    'C-ASTANAENERGO': '041140002811',
    'C-ALES': '060640001713',
    'C-GRES1': '960840000532',
    'C-GRES2': '000940000220',
    'C-MAEK': '030240000329',
    'C-ATYRPOWER': '970740002267',
}

def load():
    with open(ENT, encoding='utf-8') as f:
        rows = list(csv.DictReader(f, delimiter='|'))
    return rows

def save(rows):
    with open(ENT, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=F, delimiter='|')
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, '') for k in F})

def main():
    rows = load()
    changed = 0
    for r in rows:
        bin_ = BIN_UPDATE.get(r['id'])
        if bin_ and r['inn'] in ('', 'не подтверждены'):
            r['inn'] = bin_
            changed += 1
            print(f"BIN  {r['id']:18s} {r['name'][:28]:30s} -> {bin_}")
    save(rows)
    print(f'\nОбновлено БИН: {changed}; всего строк: {len(rows)}')

if __name__ == '__main__':
    main()
