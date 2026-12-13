#!/usr/bin/env bash
# Inicia el servidor de Shizuku en la Lenovo TB-J606L por ADB.
# Shizuku se detiene al reiniciar la tablet; vuelve a ejecutar este script.
set -euo pipefail

SERIAL="${SERIAL:-HA1NKLG3}"
ADB=(adb -s "$SERIAL")

# Ruta real de la librería nativa (puede cambiar si la app se actualiza)
LIB_PATH=$("${ADB[@]}" shell pm path moe.shizuku.privileged.api \
  | sed 's|^package:||; s|/base\.apk$|/lib/arm64/libshizuku.so|')

echo "Lanzando: $LIB_PATH"
"${ADB[@]}" shell "$LIB_PATH"

sleep 3
"${ADB[@]}" shell "ps -A -o USER,PID,NAME | grep shizuku || echo 'shizuku_server no encontrado'"
