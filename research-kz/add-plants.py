#!/usr/bin/env python3
"""Добавление новых станций в data/kz/plants.tsv и операторов в entities.tsv.
Основано на AI-запросе 4 (69 станций), energybase и Википедии.
Правила: conf=medium для AI/energybase, high — только подтверждённое сайтом/реестром."""
import csv, json, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLANTS = os.path.join(ROOT, 'data', 'kz', 'plants.tsv')
FIELDS_P = ['id', 'parent', 'name', 'type', 'region', 'capacity', 'conf', 'sources', 'tech']

# Новые станции: id, parent, name, type, region, capacity, conf, sources, tech
NEW_PLANTS = [
 # операторыthermal — parent ссылается на id оператора в entities.tsv
 ('P-PAVTPP1', 'C-ALUHK', 'Павлодарская ТЭЦ-1', 'ТЭЦ', 'Павлодарская область', '350', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'steam'),
 ('P-KARTPP2', 'C-QARMET', 'Карагандинская ТЭЦ-2', 'ТЭЦ', 'Карагандинская область', '435', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'steam'),
 ('P-KARTEZ_PVS', 'C-QARMET', 'ТЭЦ-ПВС Карметкомбината', 'ТЭЦ', 'Карагандинская область', '192', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'steam'),
 ('P-ZHEZTPP', 'C-KAZENERGY', 'Жезказганская ТЭЦ', 'ТЭЦ', 'Улытауская область', '252', 'medium', 'https://energybase.ru/power-plant/zhezkazganskaya-chp', 'steam'),
 ('P-BALTHASH', 'C-KAZENERGY', 'Балхашская ТЭЦ', 'ТЭЦ', 'Карагандинская область', '145', 'medium', 'https://energybase.ru/power-plant/balkhash-tpp', ' steam'.strip()),
 ('P-RUDNTPP', 'C-SSGPO', 'Рудненская ТЭЦ', 'ТЭЦ', 'Костанайская область', '267', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'steam'),
 ('P-STEPNOG', 'C-STEPTEZ', 'Степногорская ТЭЦ', 'ТЭЦ', 'Акмолинская область', '180', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'steam'),
 ('P-AKTOBE', 'C-AKBTEZ', 'Актюбинская ТЭЦ', 'ТЭЦ', 'Актюбинская область', '175', 'medium', 'https://ru.wikipedia.org/wiki/Актюбинская_ТЭЦ', 'steam;gas'),
 ('P-KARTEZ1', 'C-KARTEC', 'Карагандинская ТЭЦ-1', 'ТЭЦ', 'Карагандинская область', '32', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'steam'),
 ('P-KARGRES1', 'C-BASSEL', 'Карагандинская ГРЭС-1', 'ГРЭС', 'Карагандинская область', '84', 'medium', 'https://ru.wikipedia.org/wiki/Карагандинская_ГРЭС-1', 'steam'),
 ('P-SHAKHT', 'C-SHAKHTEP', 'Шахтинская ТЭЦ', 'ТЭЦ', 'Карагандинская область', '18', 'medium', 'https://ru.wikipedia.org/wiki/Шахтинская_ТЭЦ_(Казахстан)', 'steam'),
 ('P-RIDDER', 'C-SHIGYS', 'Риддерская ТЭЦ', 'ТЭЦ', 'Восточно-Казахстанская область', '59', 'medium', 'https://ru.wikipedia.org/wiki/Риддерская_ТЭЦ', 'steam'),
 ('P-SEMEI', 'C-TEPLOKK', 'Семипалатинская ТЭЦ-1', 'ТЭЦ', 'Абайская область', '18', 'medium', 'https://ru.wikipedia.org/wiki/Семипалатинская_ТЭЦ-1', 'steam'),
 ('P-TEKELI', 'C-TEKELIEC', 'Текелийская ТЭЦ-2', 'ТЭЦ', 'Жетысуская область', '77', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'steam;gas'),
 ('P-SOGRIN', 'C-SOGRIN', 'Согринская ТЭЦ', 'ТЭЦ', 'Восточно-Казахстанская область', '75', 'medium', 'https://ru.wikipedia.org/wiki/Согринская_ТЭЦ', 'steam'),
 ('P-TARAZ4', 'C-TARAZEC', 'Таразская ТЭЦ-4', 'ТЭЦ', 'Жамбылская область', '60', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'steam;gas'),
 ('P-URAL', 'C-ZHAYYK', 'Уральская ТЭЦ', 'ТЭЦ', 'Западно-Казахстанская область', '59', 'medium', 'https://ru.wikipedia.org/wiki/Уральская_ТЭЦ', 'steam;gas'),
 ('P-URALGTES', 'C-URALGTES', 'Уральская ГТЭС', 'ГТЭС', 'Западно-Казахстанская область', '54', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-KZL6', 'C-KZLTEC', 'Кызылординская ТЭЦ-6', 'ТЭЦ', 'Кызылординская область', '67', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'steam;gas'),
 ('P-BAYKONUR', 'C-BAYKONUR', 'Байконурская ТЭЦ', 'ТЭЦ', 'Кызылординская область', '48', 'medium', 'https://ru.wikipedia.org/wiki/Байконурская_ТЭЦ', 'steam;gas'),
 ('P-MAEK1', 'C-MAEK', 'ТЭЦ-1 МАЭК', 'ТЭЦ', 'Мангистауская область', '75', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas;steam'),
 ('P-MAEK2', 'C-MAEK', 'ТЭЦ-2 МАЭК', 'ТЭЦ', 'Мангистауская область', '630', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas;steam'),
 ('P-MAEKTES', 'C-MAEK', 'ТЭС МАЭК', 'ТЭС', 'Мангистауская область', '625', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas;steam'),
 ('P-SHIM1', 'C-YUZHPOLIM', 'Шымкентская ТЭЦ-1', 'ТЭЦ', 'Шымкент', '18', 'medium', 'https://ru.wikipedia.org/wiki/Шымкентская_ТЭЦ-1', 'gas'),
 ('P-SHIM2', 'C-YUZHPOLIM', 'Шымкентская ТЭЦ-2', 'ТЭЦ', 'Шымкент', '12', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-KENTAU', 'C-KENTAU', 'Кентауская ТЭЦ-5', 'ТЭЦ', 'Туркестанская область', '13', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'steam'),
 ('P-KOSTANAI', 'C-KTEK', 'Костанайская ТЭЦ', 'ТЭЦ', 'Костанайская область', '12', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 # нефтегазовые ГТЭС
 ('P-JANAZHOL', 'C-JANAZHOL', 'Жанажолская ГТЭС-120', 'ГТЭС', 'Актюбинская область', '120', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-JANAZHOL45', 'C-SNPS', 'Жанажолская ГТЭС-45', 'ГТЭС', 'Актюбинская область', '45', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-KUMKOL', 'C-PKKR', 'ГТЭС Кумколь', 'ГТЭС', 'Кызылординская область', '102', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-AKSHABULAK', 'C-KRISTALL', 'ГТЭС Акшабулак', 'ГТЭС', 'Кызылординская область', '87', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-KALAMKAS', 'C-MMG', 'ГТЭС Каламкас', 'ГТЭС', 'Мангистауская область', '90', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-KASHAGAN', 'C-NCOC', 'ГТЭС Кашаган', 'ГТЭС', 'Атырауская область', '314', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-TENGIZ4', 'C-TCO', 'ГТЭС-4 Тенгиз', 'ГТЭС', 'Атырауская область', '625', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-TENGIZ144', 'C-TCO', 'ГТЭС-144 Тенгиз', 'ГТЭС', 'Атырауская область', '136', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-TENGIZ242', 'C-TCO', 'ГТЭС-242 Тенгиз', 'ГТЭС', 'Атырауская область', '242', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-TENGIZ480', 'C-TCO', 'ГТЭС-480 Тенгиз', 'ГТЭС', 'Атырауская область', '111', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-KARACHAGANAK', 'C-KPO', 'Карачаганакская ГТЭС (КПК)', 'ГТЭС', 'Западно-Казахстанская область', '145', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-ANPZ', 'C-ANPZ', 'ТЭЦ Атырауского НПЗ', 'ТЭЦ', 'Атырауская область', '30', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas;steam'),
 ('P-TEZ', 'C-KARATON', 'ГТЭС-310 Карабатан', 'ГТЭС', 'Атырауская область', '310', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-AZF', 'C-KZCR', 'ТЭЦ АЗФ (ГТЭС Актурбо)', 'ГТЭС', 'Актюбинская область', '135', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-KZPGU', 'C-AKSA', 'Кызылординская ПГУ-240', 'ПГУ', 'Кызылординская область', '240', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-ZHANAOZEN', 'C-OZEN', 'ГТЭС Жанаозен', 'ГТЭС', 'Мангистауская область', '120', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-ALIBEKMOLA', 'C-KAZAKHOIL', 'ГПЭС Алибекмола', 'ГПЭС', 'Актюбинская область', '15', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-KAZAZOT', 'C-KAZAZOT', 'ГПЭС КазАзот', 'ГПЭС', 'Мангистауская область', '40', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-ZETYBAY', 'C-MMG', 'ГПЭС Жетыбай', 'ГПЭС', 'Мангистауская область', '32', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-NDFZ', 'C-KAZPHOSPHATE', 'ТЭЦ Новоджамбулского фосфорного завода', 'ТЭЦ', 'Жамбылская область', '25', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
 ('P-SKZ', 'C-SKZU', 'ГТУ СКЗ-U', 'ГТУ', 'Кызылординская область', '19', 'medium', 'https://ru.wikipedia.org/wiki/Список_электростанций_Казахстана', 'gas'),
]

def load(path, fields):
    with open(path, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='|'))

def save(path, rows, fields):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter='|')
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, '') for k in fields})

def main():
    plants = load(PLANTS, FIELDS_P)
    existing = {p['id'] for p in plants}
    added = 0
    for row in NEW_PLANTS:
        if row[0] in existing:
            print('пропуск (есть):', row[0])
            continue
        plants.append(dict(zip(FIELDS_P, row)))
        added += 1
    save(PLANTS, plants, FIELDS_P)
    print(f'Добавлено станций: {added}; всего в plants.tsv: {len(plants)}')

if __name__ == '__main__':
    main()
