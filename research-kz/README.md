# Утилиты исследования Казахстана (research-kz)

Скрипты запускаются из корня репозитория: `python research-kz/<name>.py`.
Общий план и результаты добора — `FILL_PLAN.md`.

## Сбор данных (однократные)

- `turbines.py` — Википедия: полные тексты статей по станциям, координаты,
  поиск маркировок турбин (`wiki-turbines.json`).
- `equipment.py` — секции «Оборудование» из статей (`wiki-equipment.json`).
- `turbine-sections.py` — точное извлечение секций «Турбины»/«Котлы»/«Генераторы»
  (`wiki-turbine-sections.json`).
- `turbine-tables2.py` — парсер wikitext-таблиц турбин и котлов
  (`wiki-turbine-tables.json`): Т-110/120-130/3, ПТ-60-130/13, БКЗ-420-140 и др.
- `energybase.py`, `slug-map.py` — список станций energybase.ru (постранично)
  и сопоставление со slug'ами.
- `energybase-detail.py`, `energybase-clean.py` — детальные страницы станций:
  оператор, мощность, контакты, количество закупок.
- `audit-unconfirmed.py`, `audit-stations.py`, `field-lists.py` — инвентаризация
  неподтверждённых полей и пробелов в карточках станций.

## Применение собранных данных к реестру

- `apply-bin.py`, `apply-contacts-1.py`, `apply-json.py` — БИН, руководители,
  контакты (JSON-наборы в `extra/apply-b*.json`).
- `clear-ru-fields.py` — очистка KPP/OGRN (в РК не существуют).
- `add-entities.py`, `add-plants.py`, `cleanup.py` — новые организации и станции,
  чистка дублей.
- `merge-turbines*.py`, `add-station-years.py` — типы турбин и годы ввода
  в `data/kz/plants-detail.json` (у всех 74 станций).
- `tender-counts.py` — симуляция фильтра закупок при разной глубине архива.

## Результаты AI-поиска (Google AI Mode, udm=50)

Сырые ответы и структурированные выгрузки в `extra/`:

- `ai-stations-*.md` — полные списки тепловых станций ≥10 МВт (69 строк).
- `ai-repair-energy.md`, `ai-repair-contacts.md` — ремонтные предприятия.
- `ai-operator-bin*.md`, `ai-holding-bin.md` — БИН холдингов и операторов.
- `ai-holding-contacts.md`, `ai-hydro-grid-contacts.md` — руководители и контакты.
- `apply-b3.json` … `apply-b10.json` — готовые поля для апплаера.

## Прочее

- `make-data.py` — Authoring-утилита автора проекта (первоначальная генерация TSV).
- `search.py`, `batch.sh` — DDG/Bing поиск для исследования.
- `smoke-dom.js` — проверка собранных `js/kz/*` в браузере.
- `targets.json` — список целевых станций для slug-map.
- `platforms.md` — исследование закупочных площадок РК.
- `unconfirmed-audit*.txt`, `stations-audit.txt`, `field-lists.txt` — снимки аудита.
