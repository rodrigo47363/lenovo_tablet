# 01 — Dispositivo

## Identidad

| Campo | Valor |
|---|---|
| Fabricante / modelo | Lenovo TB-J606L (Lenovo Tab P11) |
| `ro.product.device` | `J606L` |
| `ro.product.board` / plataforma | `bengal` (Qualcomm Snapdragon 662 / SM6115) |
| CPU | arm64-v8a (compatible armeabi-v7a, armeabi) |
| RAM | 5.813.768 kB (~5.8 GB) + zram (~3 GB) |
| Almacenamiento | 102 GB, ~8.4 GB usados (9 %) |
| Android | 11 — SDK 30 |
| Build | `TB-J606L_S320317_230810_ROW` |
| Fingerprint | `Lenovo/LenovoTB-J606L/J606L:11/RKQ1.210303.002/S320317_230810_ROW:user/release-keys` |
| Parche de seguridad | 2023-07-05 |
| Kernel | 4.19.157-perf+ |
| Número de serie | `HA1NKLG3` |
| IMEI | Disponible con `adb shell getprop persist.radio.imei` (no se documenta aquí) |

## Conexiones

- **USB:** `HA1NKLG3` (`transport_id=8`)
- **Wi-Fi:** `192.168.1.99:5555` (`transport_id=9`), red `INFINITUMB7B5`
- ADB por TCP activo: `service.adb.tcp.port = 5555`
- Autorización ADB por clave RSA del PC (persistida en `/data/misc/adb`)

## Software de soporte en el PC

- `adb`, `fastboot`
- Android SDK build-tools **34.0.0** y **36.0.0** (`apksigner`, `aapt2`, `dexdump`, `zipalign`)
- `apktool`, `baksmali`/`smali` (2.5.2), `jadx`
- `keytool`, `python3`, `curl`, `unzip`
- Sin QFIL/EDL ni herramientas de flasheo Qualcomm

## Estado del sistema (no hardware)

- **SELinux:** enforcing
- **Root:** no (sin Magisk/KernelSU); `adb shell` corre como `uid=2000(shell)`
- **Bootloader:** bloqueado (`ro.boot.flash.locked=1`), `sys.oem_unlock_allowed=0`
- **FRP:** partición `/dev/block/bootdevice/by-name/frp` → `/dev/block/sda5`
  (`ro.frp.pst`), no legible como `shell`
- **Motivo de arranque:** `ro.boot.bootreason=reboot,factory_reset`
- **Verificación de arranque:** verde (verified boot), sin modificaciones

## Particularidades del equipo

- Es una tablet **solo Wi-Fi/4G** con software Lenovo + Google GMS completo.
- Launcher original: `com.tblenovo.launcher` (incluye Quickstep/Recents de Android 11).
- Navegación configurada en **3 botones** (`navigation_mode=0`).
- Incluye apps de fábrica como Netflix, Office, OneNote, Squid, Bamboo Paper,
  Kids Space, Dolby Atmos, grabadora Lenovo, etc.
