#!/usr/bin/env bash
# Restaura las apps desinstaladas para el usuario 0 (reversible).
# Uso: ./docs/debloat/restaurar.sh [serial]
set -euo pipefail

SERIAL="${1:-${SERIAL:-HA1NKLG3}}"
LISTA="$(cd "$(dirname "$0")" && pwd)/desinstaladas.txt"

while read -r p; do
  [ -z "$p" ] && continue
  printf '%s: ' "$p"
  adb -s "$SERIAL" shell cmd package install-existing --user 0 "$p" 2>&1
done < "$LISTA"
