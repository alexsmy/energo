# План добора неподтверждённых данных реестра KZ — выполнено (10.12.2026)

## 1. Результат

Было **470** неподтверждённых полей (без учёта KPP/OGRN), стало **14**.

| Поле | Было | Стало | Источник заполнения |
|---|---|---|---|
| `ceo` | 94 | 0 | Google AI (батчи B1–B10), uchet.kz/kompra.kz сниппеты, официальные сайты |
| `email` | 78 | 3 | Google AI, ktr.kz, ales.kz, teplokom.kz, energybase |
| `phone` | 76 | 5 | Google AI, официальные сайты, карточки ЭТП |
| `inn` (БИН) | 64 | 1 | Google AI + uchet.kz/Statsnet/Бизнес-Аналитик |
| `site` | 56 | 5 | Google AI, официальные сайты, Wikipedia |
| `address` | 26 | 0 | Google AI, официальные сайты, energybase |
| `method` | 19 | 0 | Google AI, порталы закупок компаний |
| `region` | 6 | 0 | Google AI, Wikipedia |
| `full` | 5 | 0 | Google AI, KASE |
| `kpp`, `ogrn` | 110 × 2 | 0 | Удалены: российские реквизиты, в РК не существуют |

Оставшиеся 14 полей — в 8 организациях (C-TARAZENERGO, C-ATYRPOWER, H-QGP,
C-KPO, C-CTC, C-KENTAU, C-VKPER2 и др.), где Google AI и официальные сайты
честно сообщили «нет данных». Не выдумываем.

## 2. Источники (в порядке использования)

1. **Google AI Mode** (`https://www.google.com/search?udm=50&q=…`), 10 батчей
   по 10–18 организаций, 3–5 предложений, ≤1500 знаков, требование
   «если неизвестно — не выдумывай». Сырые ответы — в `extra/ai-*.md`,
   готовые JSON для апплаеров — `extra/apply-b*.json`.
2. **Wikipedia API** (`extracts`, `sections`, `wikitext`): марки турбин,
   годы ввода, координаты — `wiki-turbines.json`, `wiki-equipment.json`,
   `wiki-turbine-sections.json`, `wiki-turbine-tables.json`.
3. **energybase.ru**: привязка станции к юрлицу, мощность, контакты, закупки —
   `energybase-clean.json`, `energybase-details.json`, `energybase-slug-map.json`.
4. **Официальные сайты** через `webfetch`: `ales.kz/contacts`, `ktr.kz`,
   `samruk-energy.kz/.../qgp-plc`, `teplokom.kz/contacts`, `qarmet.kz`, `erg.kz`.
5. **Uchet.kz / Statsnet / Бизнес-Аналитик** через сниппеты Google AI: БИН и ФИО.

## 3. Станции

У всех **74 станций** заполнены типы турбин (`data/kz/plants-detail.json`).
Где марка в открытых источниках отсутствует — указано «марка не установлена»
или «турбины не применяются» (газопоршневые станции, заводы). Год ввода — у 38 станций.

## 4. Скрипты

`research-kz/*.py` (имя говорит за себя): `audit-unconfirmed.py`, `audit-stations.py`,
`apply-json.py`, `apply-contacts-1.py`, `merge-turbines*.py`, `add-station-years.py`,
`clear-ru-fields.py`, `field-lists.py`. Запуск из корня: `python research-kz/<name>.py`.

## 5. Проверка

`node build-kz.js && node scripts/check-kz.js` — 1052 проверки, 184 записи.
