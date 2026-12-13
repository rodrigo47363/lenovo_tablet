# Documentación — Lenovo TB-J606L (`HA1NKLG3`)

**Fecha de esta revisión:** 11 de diciembre de 2026, 21:55 (CST)
**Equipo:** Lenovo Tab P11 — TB-J606L — Android 11 (SDK 30)
**Estado:** operativo, provisionado y con el FRP re-vinculado a una cuenta propia.

---

## Resumen ejecutivo

1. La tablet venía de un **factory reset** con **FRP armado** y sin acceso a la cuenta
   Google original (irrecuperable).
2. El **Setup Wizard (FRP)** estaba en primer plano y, además de tapar la pantalla,
   bloqueaba por software la barra de notificaciones, el botón **Home** y el botón
   de **multitarea**.
3. Se deshabilitó el Setup Wizard, se restauró el launcher de Lenovo como Home y se
   declaró el equipo como provisionado (`user_setup_complete=1`, `device_provisioned=1`).
   Con eso quedaron operativos Home, multitarea y el panel de notificaciones.
4. Se instalaron **F-Droid 2.0.3** y **Aurora Store 4.8.5** (verificados contra el
   repositorio oficial de F-Droid) y, desde F-Droid, **Canta 3.2.2**.
5. El usuario estableció un **patrón** (20:56) y agregó su **cuenta Google** (21:04).
   Google Play Services **reescribió el bloque FRP** con las cuentas actuales: la
   cuenta del dueño anterior dejó de ser la llave.
6. El **FRP físico** (partición `/dev/block/.../frp`, bootloader bloqueado) **no se
   tocó**. La protección sigue existiendo, pero ahora apunta a la cuenta/patrón nuevos.
7. Se realizó un **debloat controlado** en dos tandas (`pm uninstall --user 0`),
   retirando **34 apps** de sistema no esenciales (23 de Google, 10 de Lenovo y 1 demo
   de Motorola), pasando de **295 a 261 paquetes** instalados. Todo es reversible con
   [`debloat/restaurar.sh`](debloat/restaurar.sh).

> **Advertencia principal:** no hacer un restablecimiento de fábrica "para probar".
> Un reset borra cuentas, ajustes y la autorización de ADB; si el FRP no aceptara la
> cuenta nueva, el equipo quedaría en la pantalla de verificación sin acceso por ADB.
> Antes de un reset, asegurar la cuenta Google vinculada (`<tu-cuenta>@gmail.com`,
> contraseña cambiada, 2FA y recuperación).

---

## Índice

| Documento | Contenido |
|---|---|
| [01 — Dispositivo](01-dispositivo.md) | Identidad, hardware, software, conexiones |
| [02 — Cronología](02-cronologia.md) | Qué se hizo y en qué orden |
| [03 — Diagnóstico técnico](03-diagnostico-tecnico.md) | Causas raíz con código y evidencias |
| [04 — Cambios y reversión](04-cambios-y-reversion.md) | Todo lo modificado y cómo deshacerlo |
| [05 — Estado actual](05-estado-actual.md) | Snapshot verificable del equipo |
| [06 — Inventario de apps](06-inventario-apps.md) | Los 261 paquetes actuales, incluidos sistema |
| [Debloat — apps retiradas](debloat/README.md) | Las 34 apps retiradas (`--user 0`) y su restauración |
| [07 — FRP y seguridad](07-frp-y-seguridad.md) | Situación real del FRP y rutas legítimas |
| [08 — Comandos](08-comandos.md) | Runbook operativo (copiar y pegar) |
| [09 — Pendientes y riesgos](09-pendientes-y-riesgos.md) | Lo que falta y lo que puede fallar |
| [10 — Herramientas y archivos](10-herramientas-y-archivos.md) | Scripts, APK, hashes y artefactos |

Inventario en crudo: [`inventario/`](inventario/) · versión tabular:
[`inventario/apps_inventario.csv`](inventario/apps_inventario.csv).

---

## Estado en una tabla (11 dic 2026, 21:55)

| Área | Valor |
|---|---|
| Modelo / build | Lenovo TB-J606L / `TB-J606L_S320317_230810_ROW` |
| Android / parche | 11 (SDK 30) / 2023-07-05 |
| Conexión | USB `HA1NKLG3` + Wi-Fi `192.168.1.99:5555` |
| `secure_frp_mode` | 0 |
| `user_setup_complete` | 1 |
| `device_provisioned` | 1 |
| Bloqueo | Patrón (desde 20:56:27) |
| Cuentas | 1 → `<tu-cuenta>@gmail.com` |
| Setup Wizard | Deshabilitado (`enabled=0`) |
| Home | `com.tblenovo.launcher/...SearchLauncher` |
| Barra de estado | Sin flags de bloqueo (`mDisabled1=0x0`, `mDisabled2=0x0`) |
| Navegación | 3 botones (`navigation_mode=0`) |
| Shizuku | Activo, `shizuku_server` como `shell`, 13.6.0.r1086 |
| Apps | 261 paquetes (15 de usuario + 246 de sistema), 0 deshabilitadas, 34 retiradas (`--user 0`) |
| Batería / almacenamiento | 100 % / 8.4 GB usados de 102 GB |
| Uptime | 4 h 11 min (sin reiniciar desde el inicio de la sesión) |
| FRP físico | Intacto: `ro.frp.pst` presente, `flash.locked=1`, OEM unlock no permitido |
