# 03 — Diagnóstico técnico

Este documento explica **por qué** fallaba cada cosa, con la evidencia (código de AOSP 11
y salida real del equipo). No es teoría: cada causa se confirmó contra
`android11-release` y/o contra los logs del `TB-J606L`.

---

## 1. Qué es el FRP y por qué bloqueaba

Al hacer un restablecimiento de fábrica, Android deja marcado el equipo como
**no provisionado**:

```
global device_provisioned     = 0
secure user_setup_complete    = 0
secure secure_frp_mode        = 1
```

Y arranca el **Setup Wizard** en modo FRP (`Factory Reset Protection`). Ese modo:

- Exige verificar la **cuenta Google** que estaba sincronizada antes del reset.
- Además, bloquea por software varias funciones hasta que el setup termine.

El dueño anterior sincronizó una cuenta que el usuario actual **no puede recuperar**,
así que la verificación era imposible por la vía normal. El FRP **no se puede
desactivar limpiamente** sin la credencial; la única vía legítima es la cuenta
vinculada, el formulario de soporte de Google o el servicio técnico con prueba de compra.

---

## 2. Home no funcionaba

**Síntoma:** pulsar el botón Home (o el gesto) no hacía nada.

**Log:**

```
WindowManager: Not going home because user setup is in progress.
```

**Causa (AOSP 11):** `PhoneWindowManager.goHome()` comprueba
`isUserSetupComplete()` antes de lanzar el HOME. Mientras `user_setup_complete=0`,
el sistema **ignora** la tecla Home.

**Prueba:** `settings put secure user_setup_complete 1` → Home funciona al instante.

---

## 3. Multitarea / Recientes no abría

**Síntoma:** el botón de apps recientes no mostraba nada.

**Causa (AOSP 11):** `SystemUI/Recents.toggleRecentApps()` hace un retorno temprano:

```java
if (!isUserSetup()) return;   // isUserSetup() exige:
                              //   Settings.Global.DEVICE_PROVISIONED != 0
                              //   Settings.Secure.USER_SETUP_COMPLETE != 0
```

Con `device_provisioned=0` **y** `user_setup_complete=0`, el botón se ignoraba.
Además se descartó *screen pinning*: `LockTaskController: mLockTaskModeState=NONE`.

**Prueba:** `settings put global device_provisioned 1` → Recientes abre
(`overview_panel`, botón "Borrar todo", tarjetas de tareas visibles por uiautomator).

---

## 4. Panel de notificaciones bloqueado

**Síntoma:** bajar la cortina no hacía nada.

No era un bug: el Setup Wizard había **deshabilitado** partes de la barra de estado:

```
mDisabled1 = 0x3a50000
```

Ese valor desactiva **EXPAND** (expandir panel), **ALERTS**, **HOME**, **CLOCK**,
**RECENT** y **SEARCH**. Al `force-stop` + `disable` del Setup Wizard, los flags
quedaron en:

```
mDisabled1 = 0x0
mDisabled2 = 0x0
```

Con eso el panel volvió a funcionar.

---

## 5. Ajustes → información de app no abría

**Síntoma:** tocar "App info" en Ajustes no hacía nada.

**Causa:** `InstalledAppDetails` / `AppInfoDashboardFragment` tenía una guarda
`Skip AppInfoDashboardFragment before SUW completed`. Al quedar provisionado el
equipo, la pantalla abre normalmente.

---

## 6. Instalar apps daba `SecurityException` por FRP

**Síntoma (aprox. 20:46):**

```
java.lang.SecurityException: Can't install packages while in secure FRP
```

**Causa (AOSP 11):** `PackageInstallerSession.markAsSealed()` llama a
`isSecureFrpInstallAllowed()`:

```java
private boolean isSecureFrpInstallAllowed(int uid) {
    if (mPm.checkUidPermission(Manifest.permission.INSTALL_PACKAGES, uid)
            == PackageManager.PERMISSION_GRANTED) {
        return true;
    }
    // ... y bloquea explícitamente al instalador del sistema
}
```

Es decir: **solo quien tenga `INSTALL_PACKAGES`** puede instalar mientras
`secure_frp_mode=1`. F-Droid / Aurora / el instalador de paquetes **no** tienen ese
permiso, por eso fallaban.

Datos del equipo:

| Quién | `INSTALL_PACKAGES` | Podía instalar con FRP=1 |
|---|---|---|
| `com.google.android.packageinstaller` | no (y además vetado) | ❌ |
| `org.fdroid.fdroid` | no | ❌ |
| `com.aurora.store` | no | ❌ |
| `shell` (adb / Shizuku) | **sí** (`granted=true`) | ✅ |

**Consecuencia práctica:** la ruta de emergencia siempre fue
`adb install` o `cmd package install-*` como `shell`.

El problema ya desapareció: `secure_frp_mode` pasó a **0** al quedar el equipo
provisionado. Prueba real: **Canta 3.2.2** se instaló desde F-Droid a las **20:48:12**
(`installerPackageName=org.fdroid.fdroid`).

---

## 7. `pm install` desde `/sdcard` falla (aunque no sea FRP)

Si se intenta `pm install /sdcard/loquesea.apk`, falla con una denegación SELinux:

```
System server has no access to read file context u:object_r:fuse:s0
```

**Motivo:** `system_server` no puede leer el almacenamiento FUSE (`/sdcard`) con esa
política. **Solución:** dejar el APK en `/data/local/tmp/` (lo lee `shell` y lo pasa
por streaming) o usar `adb install`.

---

## 8. Por qué Shark no servía

- El APK oficial (`Shark-en_2.6.1.apk`) declara **minSdk 33**; el equipo es **SDK 30**.
- Se parcheó `minSdkVersion 33 → 30` y se hizo NOP a `VarHandle.storeStoreFence`
  (API 33), se firmó con un keystore propio y se instaló.
- **Resultado: crash siempre.** El APK viene compilado con **R8** para minSdk 33 y
  solo contempla kernels de **OnePlus / OPPO / Realme**; en el kernel `bengal`
  (Snapdragon 662) de Lenovo no encuentra los símbolos que espera.
- Se acumularon cientos de crashes. **Se abandonó y se desinstaló.**

No se intentó root por ninguna otra vía: sin Magisk/KernelSU, bootloader bloqueado
(`ro.boot.flash.locked=1`) y `sys.oem_unlock_allowed=0`.

---

## 9. Reescritura del bloque FRP por Google (evento clave)

Al agregar la cuenta `<tu-cuenta>@gmail.com` (~21:04), Google Play Services ejecutó:

```
I FRP: [FrpUpdateIntentOperation] No FRP data present in app restriction,
        using current Google accounts.
I FRP: [FactoryResetProtectionManager] Updating data block with N accountIds
        (lockscreen sufficient = ...)
I FRP: [PersistentDataBlockImpl] Writing container to disk ...
I FRP: Write complete
```

**Interpretación:** el bloque FRP persistente se **re-escribió con las cuentas
actuales del equipo**. La cuenta del dueño anterior dejó de ser la única llave.
El FRP físico sigue existiendo, pero ahora apunta a la cuenta nueva (y probablemente
al patrón; el campo `lockscreen sufficient` sale redactado en el log).

---

## 10. Bloqueo de pantalla rechazado antes de provisionar

**Síntoma (`19:56:50`):** `locksettings set-pattern` fallaba con:

```text
java.lang.SecurityException: Cannot change credential in SUW while factory reset protection is not resolved yet
    at com.android.server.locksettings.LockSettingsService.enforceFrpResolved(LockSettingsService.java:1033)
    at com.android.server.locksettings.LockSettingsService.setLockCredential(LockSettingsService.java:1639)
```

**Causa:** mientras el equipo seguía marcado en SUW (`user_setup_complete=0`,
`device_provisioned=0`) y con `secure_frp_mode=1`, `LockSettingsService.enforceFrpResolved()`
impedía crear patrón o PIN.

**Resolución:** tras deshabilitar el Setup Wizard y marcar `user_setup_complete=1` y
`device_provisioned=1`, `secure_frp_mode` bajó solo a `0` (`20:49:47`) y a las
`20:56:27` ya se pudo establecer el patrón desde Ajustes (`CredentialType: Pattern`).

---

## 11. Resumen de causas raíz

| Síntoma | Causa raíz | Arreglo aplicado |
|---|---|---|
| Home muerto | `goHome()` exige `user_setup_complete` | `settings put secure user_setup_complete 1` |
| Recientes muerto | `Recents` exige `device_provisioned` + `user_setup_complete` | `settings put global device_provisioned 1` |
| Panel bloqueado | Setup Wizard con `mDisabled1=0x3a50000` | deshabilitar SUW |
| App info no abre | guarda `before SUW completed` | equipo provisionado |
| Instalar apps falla | `markAsSealed()` + FRP | `secure_frp_mode=0` tras provisionar |
| `pm install` de `/sdcard` | SELinux FUSE | usar `/data/local/tmp` o `adb install` |
| Bloqueo de pantalla falla | `LockSettingsService.enforceFrpResolved()` en SUW | provisionar equipo (`secure_frp_mode=0`) |
| Shark crashea | R8/minSdk 33 + kernel no soportado | abandonado |
| FRP atado a cuenta vieja | bloque persistente sin reescribir | agregar cuenta nueva → Google reescribe |
