# 08 — Comandos (runbook)

Todos los comandos desde el PC, con la tablet conectada. Se asume:

```bash
SERIAL=HA1NKLG3
t() { adb -s "$SERIAL" shell "$@"; }
```

---

## Conexión

```bash
# Ver dispositivos (USB y Wi-Fi)
adb devices -l

# Si no aparece y está por Wi-Fi:
adb connect 192.168.1.99:5555

# Usar siempre uno explícito si hay dos transportes:
adb -s HA1NKLG3 shell echo ok
adb -s 192.168.1.99:5555 shell echo ok
```

> Si hay USB y Wi-Fi a la vez, puede haber dos `transport_id`. Fijar el serial evita
> comandos duplicados.

---

## Habilitar Modo Desarrollador y Depuración

### Desde la tablet (interfaz de Android 11 / Lenovo TB-J606L)

1. Abrir **Ajustes** → **Información de la tablet** (o **Acerca de la tablet**).
2. Buscar **Número de compilación** (`TB-J606L_S320317_230810_ROW`) y tocarlo **7 veces seguidas** hasta ver *"¡Ahora eres desarrollador!"* (si hay patrón/PIN, lo pedirá).
3. Volver a **Ajustes** → **Sistema** → **Opciones para desarrolladores**.
4. Activar **Depuración por USB** y aceptar el diálogo de confirmación.
5. Conectar la tablet al PC por USB; cuando aparezca *"¿Permitir depuración por USB?"*, marcar **Permitir siempre desde esta computadora** y tocar **Permitir**.
6. *(Opcional, para usar por Wi-Fi)* En **Opciones para desarrolladores**, activar **Depuración inalámbrica**, o habilitar el puerto TCP 5555 por USB desde el PC (`adb -s HA1NKLG3 tcpip 5555`).

### Desde el PC por ADB (si la sesión ADB ya está autorizada)

```bash
# Habilitar el menú de Opciones para desarrolladores
adb -s HA1NKLG3 shell settings put global development_settings_enabled 1

# Verificar que quedó activo (debe devolver 1)
adb -s HA1NKLG3 shell settings get global development_settings_enabled

# Habilitar depuración por USB y depuración inalámbrica
adb -s HA1NKLG3 shell settings put global adb_enabled 1
adb -s HA1NKLG3 shell settings put global adb_wifi_enabled 1

# Fijar ADB por TCP en el puerto 5555 (tras conectar por USB)
adb -s HA1NKLG3 tcpip 5555
adb connect 192.168.1.99:5555
```

> **Nota:** `development_settings_enabled=1` por ADB no autoriza un PC nuevo por sí solo;
> la clave RSA del PC debe haber sido aceptada al menos una vez en pantalla.

---

## Guía paso a paso: recuperar navegación y resolver FRP

Orden exacto para dejar operativos **barra de notificaciones**, **Home**, **Recientes/multitarea**, **instalación de apps** y **re-vinculación del FRP** sin tocar la partición FRP ni el bootloader:

1. **Verificar conexión y estado inicial:**
   ```bash
   adb devices -l
   adb -s HA1NKLG3 shell 'settings get secure secure_frp_mode; settings get secure user_setup_complete; settings get global device_provisioned'
   ```
2. **Desactivar TalkBack si interfiere con la UI:**
   ```bash
   adb -s HA1NKLG3 shell settings put secure enabled_accessibility_services ''
   adb -s HA1NKLG3 shell settings put secure accessibility_enabled 0
   ```
3. **Detener y deshabilitar el Setup Wizard + fijar launcher de Lenovo (libera la pantalla y la barra de notificaciones):**
   ```bash
   adb -s HA1NKLG3 shell am force-stop com.google.android.setupwizard
   adb -s HA1NKLG3 shell cmd package set-home-activity com.tblenovo.launcher/com.android.searchlauncher.SearchLauncher
   adb -s HA1NKLG3 shell pm disable-user --user 0 com.google.android.setupwizard
   adb -s HA1NKLG3 shell dumpsys statusbar | grep -E "mDisabled1|mDisabled2"   # debe dar 0x0
   ```
4. **Habilitar Home y Recientes/multitarea (marcar equipo como provisionado):**
   ```bash
   adb -s HA1NKLG3 shell settings put secure user_setup_complete 1    # desbloquea botón Home
   adb -s HA1NKLG3 shell settings put global device_provisioned 1     # desbloquea botón Recientes
   ```
5. **Comprobar que `secure_frp_mode` bajó a `0`:**
   ```bash
   adb -s HA1NKLG3 shell settings get secure secure_frp_mode          # debe devolver 0
   ```
6. **Instalar tiendas verificadas y permitir instalación desde ellas (opcional):**
   ```bash
   adb -s HA1NKLG3 install -r -g artifacts/apk/F-Droid_2.0.3.apk
   adb -s HA1NKLG3 install -r -g artifacts/apk/AuroraStore_4.8.5.apk
   adb -s HA1NKLG3 shell appops set org.fdroid.fdroid REQUEST_INSTALL_PACKAGES allow
   adb -s HA1NKLG3 shell appops set com.aurora.store REQUEST_INSTALL_PACKAGES allow
   ```
7. **Establecer bloqueo y cuenta Google propia (reescribe el bloque FRP):**
   - En la tablet: **Ajustes → Seguridad → Bloqueo de pantalla** y configurar patrón/PIN.
   - En la tablet: **Ajustes → Cuentas → Agregar cuenta → Google** e iniciar sesión con la cuenta propia.
   - Verificar en logs que Play Services reescribió el bloque FRP:
     ```bash
     adb -s HA1NKLG3 logcat -d | grep -iE "FrpUpdateIntentOperation|FactoryResetProtectionManager|PersistentDataBlockImpl"
     ```
8. **Si se usó una cuenta temporal y se va a entregar al cliente:**
   - **Primero** agregar la cuenta Google del cliente en **Ajustes → Cuentas → Agregar cuenta → Google** y comprobar en `logcat` que aparece `Write complete`.
   - **Después** quitar la cuenta temporal en **Ajustes → Cuentas → Google → Quitar cuenta** (nunca dejar 0 cuentas antes de agregar la del cliente).
   - Ajustar o quitar el patrón en **Ajustes → Seguridad → Bloqueo de pantalla**.

---

## Estado rápido

```bash
adb -s HA1NKLG3 shell '
date; uptime
echo "== flags =="
echo "secure_frp_mode=$(settings get secure secure_frp_mode)"
echo "user_setup_complete=$(settings get secure user_setup_complete)"
echo "device_provisioned=$(settings get global device_provisioned)"
echo "navigation_mode=$(settings get secure navigation_mode)"
echo "lockscreen.disabled=$(settings get secure lockscreen.disabled)"
echo "== setup/home =="
dumpsys package com.google.android.setupwizard | grep -m1 -oE "enabled=[0-9]+"
cmd package resolve-activity --brief -a android.intent.action.MAIN \
  -c android.intent.category.HOME | tail -n1
echo "== cuentas =="
dumpsys account | grep -E "Accounts:|Account \{"
echo "== bateria/almacen =="
dumpsys battery | grep -E "level|status"
df -h /data | tail -n1
'
```

---

## Home, multitarea y barra de notificaciones

```bash
# Home (si no responde)
adb -s HA1NKLG3 shell settings put secure user_setup_complete 1

# Recientes / multitarea
adb -s HA1NKLG3 shell settings put global device_provisioned 1

# Barra de estado (ver flags; deben ser 0x0)
adb -s HA1NKLG3 shell dumpsys statusbar | grep -E "mDisabled1|mDisabled2"

# Si el Setup Wizard vuelve a tapar todo:
adb -s HA1NKLG3 shell am force-stop com.google.android.setupwizard
adb -s HA1NKLG3 shell pm disable-user --user 0 com.google.android.setupwizard
```

---

## Bloqueo de pantalla

```bash
# Ver credencial actual
adb -s HA1NKLG3 shell dumpsys lock_settings | sed -n '/User State/,/Storage/p'

# Quitar el bloqueo (pide la credencial actual)
adb -s HA1NKLG3 shell locksettings clear --old 1234     # 1234 = patrón/PIN actual

# Desactivar keyguard temporalmente (no borra la credencial)
adb -s HA1NKLG3 shell locksettings set-disabled true

# Volver a habilitar
adb -s HA1NKLG3 shell locksettings set-disabled false
```

> `locksettings get-disabled` sin `--old` falla cuando ya existe credencial:
> `IllegalArgumentException: Credential can't be null or empty`. Es normal.

---

## Instalar apps

```bash
# Forma recomendada (streaming, sin depender de /sdcard)
adb -s HA1NKLG3 install -r -g /ruta/app.apk

# Si el APK ya está en el equipo, usar /data/local/tmp (NO /sdcard)
adb -s HA1NKLG3 push app.apk /data/local/tmp/app.apk
adb -s HA1NKLG3 shell pm install -r /data/local/tmp/app.apk

# Sesiones (equivalente a lo que hace un instalador)
adb -s HA1NKLG3 shell cmd package install-create -r -S <tamaño>
adb -s HA1NKLG3 shell cmd package install-write <sessionId> base /data/local/tmp/app.apk
adb -s HA1NKLG3 shell cmd package install-commit <sessionId>
```

> **No usar** `pm install /sdcard/...`: `system_server` no puede leer FUSE
> (`u:object_r:fuse:s0`).

---

## Shizuku

```bash
# Arrancar el servidor (tras cada reinicio)
cd /home/rodrigo47363/lenovo_tablet && ./start_shizuku.sh

# Comprobar
adb -s HA1NKLG3 shell ps -A -o PID,USER,NAME | grep shizuku

# Whitelist de Doze
adb -s HA1NKLG3 shell cmd deviceidle whitelist +moe.shizuku.privileged.api

# Detener
adb -s HA1NKLG3 shell pkill -f shizuku_server
```

---

## Inventario de apps

```bash
# Todos con ruta, versión y UID
adb -s HA1NKLG3 shell pm list packages -f -U --show-versioncode

# Terceros / sistema / deshabilitadas
adb -s HA1NKLG3 shell pm list packages -3
adb -s HA1NKLG3 shell pm list packages -s
adb -s HA1NKLG3 shell pm list packages -d

# Con datos conservados tras desinstalar
adb -s HA1NKLG3 shell pm list packages -u
```

---

## Logs útiles

```bash
# FRP (Google Play Services)
adb -s HA1NKLG3 logcat -d | grep -iE "FRP|FactoryResetProtection"

# Por qué no va Home
adb -s HA1NKLG3 logcat -d | grep -i "user setup is in progress"

# Instalaciones
adb -s HA1NKLG3 logcat -d | grep -iE "PackageInstaller|install.*session"

# Limpiar buffer
adb -s HA1NKLG3 logcat -c
```

---

## Prueba de reinicio (solo con consentimiento)

> **No ejecutar a la ligera.** Un reinicio podría volver a mostrar el asistente de FRP
> si la partición no quedó "satisfecha". ADB sigue autorizado y suele recuperarse, pero
> no está garantizado.

```bash
# Antes: anotar estado y confirmar que la cuenta/2FA están accesibles
adb -s HA1NKLG3 shell getprop ro.boot.bootreason

# Reiniciar
adb -s HA1NKLG3 reboot

# Tras el arranque (esperar 30–60 s)
adb devices -l
adb -s HA1NKLG3 shell '
  getprop sys.boot_completed
  dumpsys activity activities | grep mResumedActivity
  settings get global device_provisioned
'
```

Si vuelve el asistente y ADB responde:

```bash
adb -s HA1NKLG3 shell pm disable-user --user 0 com.google.android.setupwizard
adb -s HA1NKLG3 shell am start -a android.intent.action.MAIN \
  -c android.intent.category.HOME
```

---

## Capturas / UI por ADB (helper)

```bash
# Ver pantalla actual como árbol de texto
python3 tools/adbui.py show

# Tocar por texto
python3 tools/adbui.py tap "Ajustes"

# Escribir texto
python3 tools/adbui.py type "hola"
```

> El helper **compite por el foco** con el usuario. No usarlo mientras la persona esté
> usando la tablet.
