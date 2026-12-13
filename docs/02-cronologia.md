# 02 — Cronología

> Las horas son del **11 de diciembre de 2026** (zona CST de la tablet), verificadas
> con los registros de las sesiones de OpenCode (`ses_d985ba5e4ffeiHvD5kSPW8hc8J` de
> `18:25` a `18:49` y `ses_d9842a9e3ffepqQ5HGxnLwhTzZ` de `18:53` a `21:41`).

## Fase 1 — Preparación de ADB y Shizuku (`18:25`–`18:49`)

- **18:25:58** — habilitado el modo desarrollador por ADB (`settings put global development_settings_enabled 1`).
- **18:27:30** — activada la depuración inalámbrica (`adb_wifi_enabled=1`) y conexión por USB (`HA1NKLG3`) y Wi-Fi (`192.168.1.99:5555`).
- **18:37:40** — primera lectura de `user_setup_complete` y `device_provisioned`.
- **18:42:49** — configurado `svc power stayon true` y tiempo de espera de pantalla para evitar bloqueos durante la sesión.
- Instalación/verificación de **Shizuku 13.6.0.r1086** (`moe.shizuku.privileged.api`); arranque del servidor con `start_shizuku.sh` (`shizuku_server` como `shell`) y añadido a la whitelist de `deviceidle`.

## Fase 2 — Auditoría y accesibilidad (`19:11`–`19:56`)

- **19:11–19:12** (y reforzado a las **19:51:45**) — **TalkBack desactivado** (`enabled_accessibility_services=''`, `accessibility_enabled=0`), ya que interfería con la UI por ADB.
- **19:44–19:56** — auditoría completa del equipo (paquetes, ajustes, FRP, bloqueo).
- **19:56:50** — intento de establecer bloqueo de pantalla (`locksettings set-pattern`) → **bloqueado por FRP**.

## Fase 3 — Intento de root con Shark (descartado)

- Verificado `Shark-en_2.6.1.apk` (minSdk 33).
- Parcheado `minSdkVersion 33 → 30`, NOP a `VarHandle.storeStoreFence`, firmado con
  keystore propio (`.keys/shark-debug.jks`, alias `shark`).
- Instalado y probado: **crashea siempre**. Causa: el APK está compilado con R8 para
  minSdk 33 y solo contempla kernels de OnePlus/OPPO/Realme; en el kernel `bengal`
  de Lenovo no funciona.
- Cientos de entradas de crash acumuladas. **Shark se abandonó y se desinstaló**
  (últimos crashes registrados: 20:51–20:52).

## Fase 4 — Diagnóstico del FRP

- Confirmado `secure_frp_mode=1`, `device_provisioned=0`, `user_setup_complete=0`,
  0 cuentas, `ro.boot.bootreason=reboot,factory_reset`.
- Bootloader bloqueado y FRP con credencial del dueño anterior → sin ruta local.
- Se descartó tocar la partición FRP, flashear o hacer bypass.

## Fase 5 — Setup Wizard y barra de estado (`20:14`–`20:16`)

- El Setup Wizard estaba en primer plano en la pantalla **"Verifica tu cuenta"** y mantenía la barra de estado bloqueada (`mDisabled1=0x3a50000`: EXPAND, ALERTS, HOME, CLOCK, RECENT, SEARCH).
- **20:14:36** — `am force-stop com.google.android.setupwizard`: liberó el panel de notificaciones (`mDisabled1=0x0`, `mDisabled2=0x0`).
- **20:15:56** — `cmd package set-home-activity com.tblenovo.launcher/com.android.searchlauncher.SearchLauncher`: fijó el launcher de Lenovo como **HOME**.
- **20:16:46** — `pm disable-user --user 0 com.google.android.setupwizard`: deshabilitó el Setup Wizard para que no volviera a tapar la pantalla.

## Fase 6 — Home y multitarea (`20:27`–`20:36`)

- **20:27:54 – 20:28:37** — **Home** no funcionaba porque `PhoneWindowManager.goHome()` retornaba por `isUserSetupComplete() == false` (`WindowManager: Not going home because user setup is in progress.`). Al aplicar `settings put secure user_setup_complete 1`, Home empezó a funcionar al instante.
- **20:32:44** — se descartó *screen pinning*: `LockTaskController: mLockTaskModeState=NONE`.
- **20:36:03** — **Multitarea** seguía muerta porque `SystemUI/Recents.toggleRecentApps()` exige `device_provisioned != 0 && user_setup_complete != 0`. Al aplicar `settings put global device_provisioned 1`, Recientes empezó a abrir (`overview_panel` y "Borrar todo" visibles por uiautomator).

## Fase 7 — F-Droid, Aurora Store y el error de instalación

- Se verificaron los APK de `Descargas` contra las copias oficiales de F-Droid:

  | App | SHA-256 | Coincide con |
  |---|---|---|
  | F-Droid 2.0.3 | `dac55a0d…c47959` | `f-droid.org/F-Droid.apk` |
  | Aurora Store 4.8.5 | `925f1ab3…296c1d` | `f-droid.org/repo/com.aurora.store_77.apk` |

- Instaladas por ADB (`adb install -r -g`), con
  `appops set <pkg> REQUEST_INSTALL_PACKAGES allow`.
- Al intentar instalar desde F-Droid: `SecurityException: Can't install packages
  while in secure FRP` (aprox. 20:46).
- Diagnóstico en `services.jar` + AOSP 11: `PackageInstallerSession.markAsSealed()`
  solo permite instalar a quien tenga `INSTALL_PACKAGES`, y bloquea expresamente al
  instalador del sistema.

## Fase 8 — Cambio de estado y pruebas reales

- `secure_frp_mode` pasó a **0** por sí solo tras quedar el equipo provisionado
  (no se escribió ese flag a mano).
- **Canta 3.2.2 se instaló desde F-Droid** a las **20:48:12**
  (`installerPackageName=org.fdroid.fdroid`), demostrando que la ruta de instalación
  desde apps ya funcionaba.
- La ficha de información de apps de Ajustes (antes bloqueada por el setup) ya abre.

## Fase 9 — Bloqueo y cuenta Google (usuario)

- **20:56:27** — patrón establecido (`CredentialType: Pattern`).
- **~21:04** — cuenta Google propia (`<tu-cuenta>@gmail.com`) agregada.
- **21:04:25 / 21:04:31** — Google Play Services reescribe el bloque FRP:
  `[FrpUpdateIntentOperation] ... using current Google accounts` →
  `[FactoryResetProtectionManager] Updating data block ...` →
  `[PersistentDataBlockImpl] Writing container to disk` → `Write complete`.

## Fase 10 — Inventario final

- **21:19** — inventario completo: **293 paquetes** (13 de usuario + 280 de sistema),
  **0 deshabilitados**, guardado en `inventario/`.
- **21:21** — el usuario instala **Proton Mail 7.12.14** y **Proton Pass 1.43.0** desde
  Aurora Store (`installerPackageName=com.aurora.store`).
- **21:33** — inventario regenerado: **295 paquetes** (15 de usuario + 280 de sistema),
  con `tools/inventario.sh`.

## Fase 11 — Debloat controlado (usuario 0)

- **21:39–21:41** — guardado el baseline previo en `docs/debloat/paquetes-sistema-antes.txt`
  (280) y `paquetes-usuario-antes.txt` (15).
- **Tanda 1** (`lista-tanda-1.txt`, 32 paquetes): 31 retirados con `pm uninstall --user 0`;
  `com.google.android.apps.work.oobconfig` falló con `DELETE_FAILED_INTERNAL_ERROR`.
- **Tanda 2** (`lista-tanda-2.txt`, 3 paquetes): retirados `com.android.chrome` (ya está
  Firefox), `com.lenovo.tab_p11` y `com.motorola.demo`. El intento de `disable-user`
  sobre `com.google.android.apps.work.oobconfig` falló con
  `SecurityException: Cannot disable a protected package`; se dejó intacto.
- **21:41–21:55** — documentado todo en `docs/debloat/` (34 apps retiradas: 23 Google,
  10 Lenovo, 1 Motorola; `restaurar.sh` listo) y regenerado `docs/inventario/` +
  `docs/06-inventario-apps.md`: **261 paquetes** (15 de usuario + 246 de sistema),
  0 deshabilitadas, Home en `com.tblenovo.launcher/...SearchLauncher` y `systemui` activo.
