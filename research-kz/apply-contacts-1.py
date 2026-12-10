#!/usr/bin/env python3
"""Применение собранных AI-данных (B1/B2) к entities.tsv.
Только заполняем «не подтверждены»; источники добавляем в sources."""
import csv, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'data', 'kz', 'entities.tsv')
U = 'не подтверждены'
F = ['id','parent','kind','name','full','type','activity','region','address','phone',
     'email','site','procUrl','inn','kpp','ogrn','ceo','contact','method','etp',
     'capacity','status','conf','sources','notes','chiefEngineer','chiefDesigner',
     'procContact','procPhone','procEmail','tech']

# id -> {field: value}. Sources appended as a single URL per org.
DATA = {
 'H-SAMRUK-ENERGY': {'ceo':'Айдаров Ансар Айдарулы (Председатель Правления, с 30.10.2026)',
    'phone':'+7 (7172) 55-31-28 (канцелярия); +7 (7172) 55-30-62 (пресс-секретарь)',
    'email':'info@samruk-energy.kz', 'site':'https://samruk-energy.kz'},
 'H-QARMET': {'ceo':'Трушин Пётр Николаевич (Председатель Правления, с 08.2026)',
    'phone':'+7 (7213) 91-91-91', 'email':'info@qarmet.kz', 'site':'https://qarmet.kz',
    'address':'101407, Карагандинская обл., г. Темиртау, пр. Республики, 1'},
 'H-KAZMYSMYS': {'ceo':'Өскенәлі (Оскенали) Руслан (Председатель Правления, с 05.01.2026)',
    'phone':'+7 (7212) 95-21-95 (канцелярия); +7 (7212) 95-20-45 (пресс-служба)',
    'email':'office@kazakhmys.kz; media@kazakhmys.kz', 'site':'https://www.kazakhmys.kz',
    'address':'100012, г. Караганда, ул. Абая, 12; корп. офис: г. Астана, ул. Туран, 37/10'},
 'H-ERG': {'ceo':'Шамиев Кудрат (Генеральный директор); Ибрагимов Шухрат Алиджанович (Председатель Совета менеджеров ERG S.à r.l.)',
    'phone':'+7 (7172) 59-21-44', 'email':'erg@erg.kz', 'site':'https://erg.kz',
    'address':'Z05H1D2, г. Астана, пр. Қабанбай батыра, 30А'},
 'H-KTZh': {'ceo':'Алдыбергенов Талгат Сагиевич (Председатель Правления, с 07.2025)',
    'phone':'+7 (7172) 60-42-29; +7 (7172) 60-42-81', 'email':'kense@railways.kz',
    'site':'https://www.railways.kz', 'address':'010000, г. Астана, ул. Д. Кунаева, 6'},
 'H-KI': {'ceo':'Турлыбаев Талгат Токтарханович (Председатель Правления)',
    'phone':'+7 (7172) 72-52-52; +7 (7172) 69-55-99', 'email':'ke@ke.kz',
    'site':'https://kazengineering.kz', 'address':'010000, г. Астана, ул. Керей, Жәнібек хандар, 12А'},
 'H-QGP': {'ceo':'Репин Алексей Юрьевич (Руководитель, осень 2026)',
    'address':'Z05M5Y8, г. Астана, р-н Нұра, пр. Қабанбай батыра, 15А, блок А'},
 'C-CAZ': {'ceo':'Орал Бағдат Еркебұланұлы (Председатель Правления)'},
 'C-KTMZ': {'ceo':'Шельпяков Борис Николаевич',
    'phone':'+7 (7212) 41-07-24; +7 (701) 986-83-13', 'email':'ktmz@ktmz-krg.kz',
    'site':'https://ktmz-krg.kz'},
 'C-ESS': {'ceo':'Пусько Николай Геннадьевич', 'phone':'+7 (7187) 77-03-59',
    'email':'essekb14@mail.ru', 'site':'https://ess.com.kz'},
 'C-VKPER': {'inn':'010140002020', 'ceo':'Сипко Сергей Викторович',
    'phone':'+7 (7232) 60-17-90; +7 (7232) 60-17-88', 'email':'vkper@bk.ru',
    'site':'https://vkper.kz'},
 'C-CEM': {'inn':'990140000344', 'ceo':'Танжариков Алибек Гарифуллович',
    'phone':'+7 (7212) 44-06-23; +7 (7212) 44-11-30', 'email':'cem1@rambler.ru',
    'site':'https://cem.com.kz'},
 'C-EMH': {'inn':'020640013294', 'ceo':'Зулькарнаев Александр Сергеевич',
    'phone':'+7 (7172) 79-27-68', 'email':'info@em-holding.kz', 'site':'https://em-holding.kz'},
 'C-KBI': {'inn':'060340017540', 'ceo':'Абдрахманов Даулет Еркинович',
    'phone':'+7 (7187) 27-85-43; +7 (7187) 27-85-46', 'email':'too_kbe@mail.ru',
    'site':'https://kbienergy.kz'},
 'C-KEN': {'inn':'971240003966', 'ceo':'Цой Дмитрий Анатольевич (по реестру; на eck.kz — Стома А.В.)',
    'site':'https://eck.kz'},
 'C-AER': {'inn':'070940002368', 'ceo':'Оразбаев Нариман Мендосулы',
    'phone':'+7 (701) 990-71-40', 'email':'samat.kamysbayev@aer.kz', 'site':'https://aer.kz'},
 'C-ETS': {'inn':'230640029165', 'ceo':'Искаков Ануар Нурланович',
    'phone':'+7 (702) 916-85-53', 'email':'info@etserv.kz', 'site':'https://etserv.kz'},
 'C-TANDEM': {'inn':'041040001037', 'ceo':'Файзутдинов Дамир Багманович',
    'phone':'+7 (705) 809-53-72', 'email':'041040001037@mail.ru'},
 'C-ARMZ405': {'inn':'940540001249', 'ceo':'Ушаков Константин Валерьевич',
    'phone':'+7 (727) 246-60-43', 'email':'sekretar@arz405.kz', 'site':'https://arz405.kz'},
}
SRC = 'https://www.google.com/search?udm=50'

def main():
    rows = list(csv.DictReader(open(P, encoding='utf-8'), delimiter='|'))
    changed = 0
    for r in rows:
        d = DATA.get(r['id'])
        if not d: continue
        srcs = r['sources'].split(';') if r['sources'] else []
        org_changed = False
        for f, v in d.items():
            if r[f] in ('', U):
                r[f] = v
                changed += 1
                org_changed = True
        if org_changed and SRC not in srcs and 'kyc.kz' not in r['sources']:
            srcs.append(SRC)
            r['sources'] = ';'.join(srcs)
    with open(P, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=F, delimiter='|')
        w.writeheader()
        for r in rows: w.writerow({k: r.get(k,'') for k in F})
    print('Заполнено полей:', changed)

if __name__ == '__main__':
    main()
