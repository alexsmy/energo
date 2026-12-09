#!/bin/bash
# Массовый поиск для исследования KZ. Вывод в research-kz/batch-N.txt
cd "$(dirname "$0")/.." || exit 1
i=0
while IFS= read -r q; do
  [ -z "$q" ] && continue
  echo "=========== $q"
  python3 research-kz/search.py "$q" 2>/dev/null | tail -n +2 | head -70
  echo
done
