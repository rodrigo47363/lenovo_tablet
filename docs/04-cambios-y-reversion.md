# 04 — Cambios aplicados y cómo revertirlos

> Regla de oro: **nada de esto tocó la partición FRP, el bootloader ni el sistema de
> arranque**. Todos los cambios son ajustes de usuario (`settings`), estado de paquetes,
> permisos de apps o apps instaladas. Son reversibles con ADB.

Los comandos asumen `SERIAL=HA1NKLG3`:

```bash
alias t='adb -s HA1NKLG3 shell'
```

---

## Cambios hechos por el asistente

### 1. Setup Wizard deshabilitado

```bash
t pm disable-user --user 0 com.google.android.setupwizard
```

**Efecto:** quita el asistente de primer plano y libera la barra de estado.
**Reversión:**

```bash
t pm enable com.google.android.setupwizard
```

> No se recomienda revertir mientras el FRP siga como está: volvería a tapar la pantalla.

---

### 2. `user_setup_complete = 1`

```bash
t settings put secure user_setup_complete 1
```

**Efecto:** el sistema considera terminado el setup; **Home** empieza a funcionar
(`goHome()` deja de retornar).
**Reversión:**

```bash
t settings put secure user_setup_complete 0
```

> Revertirlo **rompe Home** y Recientes de nuevo. No aporta ningún beneficio.

---

### 3. `device_provisioned = 1`

```bash
t settings put global device_provisioned 1
```

**Efecto:** el sistema considera el equipo configurado; **Recientes/multitarea**
empieza a funcionar.
**Reversión:**

```bash
t settings put global device_provisioned 0
```

> Igual que el anterior: revertirlo rompe la multitarea. No hacerlo salvo que se
> quiera restaurar el estado "de fábrica" antes de un reset intencional.

---

### 4. Launcher de Lenovo como Home

Se dejó `com.tblenovo.launcher/com.android.searchlauncher.SearchLauncher` como
actividad HOME (era el launcher original de fábrica).
**Reversión:** instalar/elegir otro launcher y asignarle el rol Home desde Ajustes,
o:

```bash
t cmd package set-home-activity <paquete>/<actividad>
```

---

### 5. TalkBack desactivado

Se apagó el servicio de accesibilidad de TalkBack (estaba interfiriendo con la UI
por ADB).
**Reversión:** Ajustes → Accesibilidad → TalkBack, o:

```bash
t settings put secure enabled_accessibility_services \
  com.google.android.marvin.talkback/com.google.android.marvin.talkback.TalkBackService
t settings put secure accessibility_enabled 1
```

---

### 6. Shizuku activo + whitelist de reposo

```bash
# arranque del servidor (script del repo)
./start_shizuku.sh
# whitelist para que no lo maten en Doze
t cmd deviceidle whitelist +moe.shizuku.privileged.api
```

**Reversión:**

```bash
t cmd deviceidle whitelist -moe.shizuku.privileged.api
# y detener el servidor:
t "pkill -f shizuku_server"   # requiere shell/Shizuku; o reiniciar la tablet
```

> Shizuku **se detiene al reiniciar**. Tras un reinicio hay que volver a ejecutar
> `./start_shizuku.sh`.

---

### 7. Apps instaladas por ADB

| App | Versión | Origen |
|---|---|---|
| F-Droid | 2.0.3 | `f-droid.org/F-Droid.apk` (SHA-256 verificado) |
| Aurora Store | 4.8.5 | repo oficial de F-Droid (SHA-256 verificado) |
| Canta | 3.2.2 | instalada **desde F-Droid** (no por ADB) |

**Reversión:**

```bash
t pm uninstall org.fdroid.fdroid
t pm uninstall com.aurora.store
t pm uninstall io.github.samolego.canta
```

---

### 8. Permiso de "instalar apps desconocidas"

```bash
t appops set org.fdroid.fdroid REQUEST_INSTALL_PACKAGES allow
t appops set com.aurora.store REQUEST_INSTALL_PACKAGES allow
```

**Reversión:**

```bash
t appops set org.fdroid.fdroid REQUEST_INSTALL_PACKAGES default
t appops set com.aurora.store REQUEST_INSTALL_PACKAGES default
```

---

### 9. Shark (intento de root, abandonado)

- Se instaló el APK parcheado (`Shark-en_2.6.1-patched-aligned.apk`) y se desinstaló.
- **Estado actual:** `com.shark.kty` **no está instalado**.
- Solo quedan **logs de crash** de 20:51–20:52 en el buffer de logcat (se limpian
  solos al reiniciar o con `adb logcat -c`).
- El keystore usado para firmar está en `.keys/shark-debug.jks`
  (alias `shark`, contraseña redactada).

**Reversión:** nada que revertir en el equipo; ya está desinstalado.

---

### 10. Debloat de 34 apps de sistema (usuario 0)

Se retiraron para el usuario 0 (`pm uninstall --user 0 <paquete>`) **34 apps** no
esenciales en dos tandas (23 de Google, 10 de Lenovo y 1 demo de Motorola). No se
borraron de `/system` ni `/product`; solo quedaron ocultas para el usuario 0.
`com.google.android.apps.work.oobconfig` no se tocó (paquete protegido por el sistema).

Listado completo y motivos en [`debloat/README.md`](debloat/README.md) y
[`debloat/desinstaladas.csv`](debloat/desinstaladas.csv).

**Reversión:**

```bash
# restaurar todas las 34 apps:
./docs/debloat/restaurar.sh

# o una sola app (ejemplo):
t cmd package install-existing --user 0 com.android.chrome
```

---

## Cambios hechos por el usuario (no por el asistente)

| Cambio | Cuándo | Nota |
|---|---|---|
| Patrón de desbloqueo | 20:56:27 | `CredentialType: Pattern`, `lockscreen.disabled=0` |
| Cuenta Google `<tu-cuenta>@gmail.com` | ~21:04 | Disparó la reescritura del bloque FRP |

**Revertir el patrón:**

```bash
# pide el patrón actual
t locksettings clear --old <patrón-actual>
```

**Quitar la cuenta:** Ajustes → Cuentas → Google → Quitar cuenta. Ojo: si se quita la
única cuenta, el FRP podría quedar **sin llave válida** para un futuro reset. Mejor
agregar una segunda cuenta antes de quitar la primera.

---

## Lo que NO se tocó (y no se debe tocar)

- Partición FRP: `/dev/block/bootdevice/by-name/frp` → `/dev/block/sda5`
- Bootloader: `ro.boot.flash.locked=1`, `sys.oem_unlock_allowed=0`
- `ro.boot.bootreason=reboot,factory_reset`
- `secure_frp_mode` **no fue escrito** por el asistente: pasó de 1 a 0 solo al quedar
  el equipo provisionado.
- No se hizo root, ni Magisk, ni KernelSU, ni flasheo, ni EDL/QFIL.
- No se hizo restablecimiento de fábrica.
