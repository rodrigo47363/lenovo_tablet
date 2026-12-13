#!/usr/bin/env bash
# Regenera el inventario de paquetes en docs/inventario/.
# Uso: ./tools/inventario.sh [serial]
set -euo pipefail

SERIAL="${1:-${SERIAL:-HA1NKLG3}}"
ADB=(adb -s "$SERIAL")
DIR="$(cd "$(dirname "$0")/.." && pwd)/docs/inventario"

mkdir -p "$DIR"

"${ADB[@]}" shell pm list packages -f -U --show-versioncode \
  | tr -d '\r' > "$DIR/apps_all_raw.txt"
"${ADB[@]}" shell pm list packages -3 | sed 's/package://' | tr -d '\r' > "$DIR/apps_third.txt"
"${ADB[@]}" shell pm list packages -s | sed 's/package://' | tr -d '\r' > "$DIR/apps_system.txt"
"${ADB[@]}" shell pm list packages -d | sed 's/package://' | tr -d '\r' > "$DIR/apps_disabled.txt"
"${ADB[@]}" shell pm list packages -u | sed 's/package://' | tr -d '\r' > "$DIR/apps_uninstalled_kept.txt"

echo "Inventario actualizado en $DIR"
wc -l "$DIR"/apps_all_raw.txt "$DIR"/apps_third.txt "$DIR"/apps_system.txt
