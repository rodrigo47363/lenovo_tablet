#!/usr/bin/env bash
# Snapshot de solo lectura del estado de la Lenovo TB-J606L.
# Uso: ./tools/estado.sh [serial]
set -euo pipefail

SERIAL="${1:-${SERIAL:-HA1NKLG3}}"
ADB=(adb -s "$SERIAL")
q() { "${ADB[@]}" shell "$@" 2>/dev/null; }

echo "# Estado Lenovo TB-J606L ($SERIAL)"
echo "# Generado: $(date '+%Y-%m-%d %H:%M:%S %Z')"
echo

echo "## Fecha / uptime"
q 'date; uptime'
echo

echo "## Identidad"
q 'for p in ro.product.model ro.product.device ro.product.board ro.product.cpu.abi \
  ro.build.version.release ro.build.version.sdk ro.build.display.id \
  ro.build.version.security_patch ro.serialno; do
  echo "$p=$(getprop $p)"; done
echo "uname=$(uname -r)"'
echo

echo "## Conexión"
q 'getprop service.adb.tcp.port; ip -4 addr show wlan0 2>/dev/null | grep inet || true'
echo

echo "## Flags de provisionamiento / FRP"
q 'echo "secure_frp_mode=$(settings get secure secure_frp_mode)"
echo "user_setup_complete=$(settings get secure user_setup_complete)"
echo "device_provisioned=$(settings get global device_provisioned)"
echo "navigation_mode=$(settings get secure navigation_mode)"
echo "lockscreen.disabled=$(settings get secure lockscreen.disabled)"'
echo

echo "## FRP / arranque"
q 'echo "bootreason=$(getprop ro.boot.bootreason)"
echo "flash_locked=$(getprop ro.boot.flash.locked)"
echo "frp_pst=$(getprop ro.frp.pst)"
echo "oem_unlock_allowed=$(getprop sys.oem_unlock_allowed)"'
echo

echo "## Setup Wizard / Home"
q 'dumpsys package com.google.android.setupwizard | grep -m1 -oE "enabled=[0-9]+" || true
cmd package resolve-activity --brief -a android.intent.action.MAIN \
  -c android.intent.category.HOME | tail -n1'
echo

echo "## Barra de estado"
q 'dumpsys statusbar | grep -E "mDisabled1|mDisabled2" | head -n2'
echo

echo "## Bloqueo de pantalla"
q 'dumpsys lock_settings | sed -n "/User State/,/Storage/p" | head -n 14'
echo

echo "## Cuentas"
q 'dumpsys account | grep -E "Accounts:|Account \{"'
echo

echo "## Accesibilidad"
q 'echo "accessibility_enabled=$(settings get secure accessibility_enabled)"
echo "enabled_accessibility_services=$(settings get secure enabled_accessibility_services)"'
echo

echo "## Shizuku / root"
q 'ps -A -o PID,USER,NAME | grep shizuku || echo "shizuku_server no encontrado"
which su 2>/dev/null || echo "sin binario su"'
echo

echo "## Batería / almacenamiento"
q 'dumpsys battery | grep -E "level|status|health" | tr "\n" " "; echo
df -h /data | tail -n1'
echo

echo "## Actividad en primer plano"
q 'dumpsys activity activities | grep mResumedActivity | head -n1'
echo

echo "## Paquetes"
q 'echo "total=$(pm list packages | wc -l)"
echo "usuario=$(pm list packages -3 | wc -l)"
echo "sistema=$(pm list packages -s | wc -l)"
echo "deshabilitados=$(pm list packages -d | wc -l)"'
echo

echo "## Últimas líneas FRP (logcat)"
q 'logcat -d | grep -iE "FRP|FactoryResetProtection" | tail -n 15 || echo "sin entradas"'
