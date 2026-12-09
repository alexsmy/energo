# Утилиты исследования Казахстана (research-kz)

Скрипты запускаются из корня репозитория: `python research-kz/<name>.py`.

## Сбор данных (однократные)

- `turbines.py` — Википедия: полные тексты статей по станциям, координаты,
  поиск маркировок турбин (`wiki-turbines.json`).
- `equipment.py` — секции «Оборудование» из статей (`wiki-equipment.json`).
- `turbine-sections.py` — точное извлечение секций «Турбины»/«Котлы»/«Генераторы»
  (`wiki-turbine-sections.json`).
- `turbine-tables2.py` — парсер wikitext-таблиц турбин и котлов
  (`wiki-turbine-tables.json`): Т-110/120-130/3, ПТ-60-130/13, БКЗ-420-140 и др.
- `energybase.py` — список станций с energybase.ru (постранично).
- `energybase-detail.py`, `energybase-clean.py` — детальные страницы станций:
  оператор, мощность, контакты, количество закупок.
- `slug-map.py` — сопоставление целевых станций со slug'ами energybase.

## Применение собранных данных к реестру

- `apply-bin.py` — БИН операторов и холдингов (из AI-запросов и uchet.kz).
- `apply-turbines.py` — типы турбин в `data/kz/plants-detail.json`.
- `add-entities.py` — новые организации (операторы ТЭС, ремонтные, нефтегазовые).
- `add-plants.py` — новые станции в `data/kz/plants.tsv`.
- `cleanup.py` — чистка дублей, «не подтверждены» в procUrl.

## Результаты AI-поиска (Google AI Mode, udm=50)

- `extra/ai-stations-100.md` — тепловые станции >100 МВт (33 строки).
- `extra/ai-stations-10-100.md` — тепловые станции 10–100 МВт (25 строк).
- `extra/ai-stations-all.md` — все тепловые ≥10 МВт одной таблицей (69 строк).
- `extra/ai-repair-energy.md` — ремонтные предприятия энергетики Казахстана.
- `extra/ai-operator-bin.md` — БИН операторов ТЭС (17 компаний).
- `extra/ai-operator-bin-small.md` — БИН малых/средних операторов (17 компаний).
- `extra/ai-holding-bin.md` — БИН крупных холдингов (15 компаний).

## Прочее

- `make-data.py` — Authoring-утилита автора проекта (генерация TSV из базы знаний).
- `search.py`, `batch.sh` — DDG/Bing поиск для исследования.
- `smoke-dom.js` — проверка собранных `js/kz/*` в браузере.
- `targets.json` — список целевых станций для slug-map.
