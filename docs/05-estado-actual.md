# 05 — Estado actual (snapshot)

**Capturado:** viernes 11 de diciembre de 2026, 21:34 CST (snapshot base) · **actualizado tras debloat:** 21:55 CST
**Uptime:** 4 h 11 min · **sin reiniciar** durante toda la sesión
**Pantalla en ese momento:** Aurora Store (`com.aurora.store/.ComposeActivity`)

---

## Tablero

| Área | Valor |
|---|---|
| Conexión USB | `HA1NKLG3` (device) |
| Conexión Wi-Fi | `192.168.1.99:5555` (device) |
| Modelo | Lenovo TB-J606L (Tab P11) |
| Build | `TB-J606L_S320317_230810_ROW` |
| Android | 11 / SDK 30 |
| Parche de seguridad | 2023-07-05 |
| Kernel | 4.19.157-perf+ |
| Batería | **100 %** (status 2 = cargando, health 2 = buena) |
| Almacenamiento | **8.4 GB usados de 102 GB** (9 %) |

## FRP / provisionamiento

| Ajuste | Valor | Comentario |
|---|---|---|
| `secure_frp_mode` | **0** | Ya no bloquea instalaciones ni ajustes |
| `user_setup_complete` | **1** | Home operativo |
| `device_provisioned` | **1** | Recientes operativo |
| `ro.frp.pst` | `/dev/block/bootdevice/by-name/frp` | Presente |
| `ro.boot.bootreason` | `reboot,factory_reset` | Origen: reset de fábrica |
| `ro.boot.flash.locked` | `1` | Bootloader bloqueado |
| `sys.oem_unlock_allowed` | `0` | Desbloqueo OEM no permitido |

> El bloque FRP **fue reescrito por Google** (~21:04) con la cuenta actual,
> pero la partición física **sigue intacta**.

## Bloqueo y cuentas

| Elemento | Valor |
|---|---|
| Tipo de credencial | **Patrón** |
| Establecido | **2026-12-11 20:56:27** |
| `SP Handle` | `<SP_HANDLE_REDACTADO>` |
| `Credentials Quality` | 0 (sin hardware reforzado) |
| Keyguard deshabilitada | No (`lockscreen.disabled=0`) |
| Cuentas | **1**: `<tu-cuenta>@gmail.com` (Google) |

## Interfaz

| Elemento | Valor |
|---|---|
| Home | `com.tblenovo.launcher/com.android.searchlauncher.SearchLauncher` |
| Setup Wizard | `enabled=0` (deshabilitado) |
| Barra de estado | `mDisabled1=0x0`, `mDisabled2=0x0` (sin bloqueos) |
| Navegación | 3 botones (`navigation_mode=0`) |
| Accesibilidad | Desactivada (`accessibility_enabled=0`, sin servicios) |

## Apps y paquetes

| Métrica | Valor |
|---|---|
| Paquetes totales | **261** (antes del debloat: 295) |
| De usuario / terceros | **15** |
| De sistema | **246** (antes del debloat: 280) |
| Deshabilitadas | **0** |
| Retiradas en debloat (`--user 0`) | **34** (23 Google, 10 Lenovo, 1 Motorola; ver `docs/debloat/`) |
| Instaladas esta sesión | F-Droid 2.0.3 · Aurora Store 4.8.5 · Canta 3.2.2 · Proton Mail 7.12.14 · Proton Pass 1.43.0 |
| `com.shark.kty` | **no instalado** |

## Soporte

| Elemento | Valor |
|---|---|
| Shizuku | `shizuku_server`, PID **7854**, usuario `shell` |
| Versión Shizuku | `13.6.0.r1086.2650830c` |
| Root | No (sin Magisk/KernelSU) |
| SELinux | Enforcing |
| ADB TCP | `service.adb.tcp.port=5555` |

---

## Lectura rápida del estado

- El equipo está **operativo**: Home, multitarea, panel de notificaciones y Ajustes
  funcionan.
- El **FRP ya no estorba** (`secure_frp_mode=0`) y su bloque persistente apunta a la
  cuenta nueva.
- **No se ha probado un reinicio**. Con los flags actuales, en teoría arrancaría
  directo al launcher (Setup Wizard deshabilitado), pero eso **no está verificado**.
- La tablet tiene **patrón** y **una cuenta Google**; conviene agregar una segunda
  cuenta de respaldo y proteger la actual.
