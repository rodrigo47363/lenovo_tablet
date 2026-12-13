# Debloat — apps retiradas (11 dic 2026)

**Método:** `pm uninstall --user 0 <paquete>`. No borra la app del sistema: la oculta
para el usuario 0 y **se puede restaurar** con `cmd package install-existing`.

- **Antes:** 295 paquetes (15 de usuario + 280 de sistema).
- **Después:** 261 paquetes (15 de usuario + 246 de sistema).
- **Retiradas:** **34** apps (23 de Google, 10 de Lenovo, 1 demo de Motorola).
- **APKs nominales:** ~1.21 GB (no todo se recupera en `/data` porque parte está en
  la partición de sistema).

> `com.google.android.apps.work.oobconfig` **no se pudo quitar ni deshabilitar**:
> el sistema lo protege (`Cannot disable a protected package`). Se dejó intacto.

## Archivos

| Archivo | Contenido |
|---|---|
| `lista-tanda-1.txt` | 32 paquetes de la primera tanda |
| `lista-tanda-2.txt` | 3 paquetes de la segunda tanda |
| `resultado-tanda-1.txt` / `resultado-tanda-2.txt` | Salida real de `pm uninstall` |
| `desinstaladas.txt` | Lista final (34 paquetes) |
| `desinstaladas.csv` | Paquete, grupo, tamaño y motivo |
| `paquetes-sistema-antes.txt` / `paquetes-usuario-antes.txt` | Baseline previo (295) |
| `restaurar.sh` | Restaura todas con `install-existing` |

## Restaurar

```bash
./docs/debloat/restaurar.sh
# o una sola app:
adb -s HA1NKLG3 shell cmd package install-existing --user 0 com.google.android.youtube
```

## Lenovo retiradas (10)

| Paquete | Qué era |
|---|---|
| `com.lenovo.EngineeringCode` | Menú de pruebas de fábrica |
| `com.lenovo.dsa` | Servicio de despliegue empresarial (OCZ) |
| `com.lenovo.loggerpannel` | Panel de logs |
| `com.lenovo.lsf` | Lenovo ID |
| `com.lenovo.lsf.device` | Lenovo Push |
| `com.lenovo.ocpl` | Descargador de cliente OCZ |
| `com.lenovo.productivity.service` | Servicio de productividad/telemetría |
| `com.tblenovo.lenovowhatsnew` | "Novedades" de Lenovo |
| `com.tblenovo.setup` | Extensión del asistente de Lenovo |
| `com.lenovo.tab_p11` | Demo/contenido "Lenovo Tab P11" (~75 MB) |

## Google retiradas (23)

YouTube, YouTube Music, Fotos, Maps, Drive, Play Películas, Play Libros, Google One,
Duo/Meet, Bienestar digital, Kids Space, Asistente, app Google/búsqueda, launcher
multimedia, Restauración, OneTimeInitializer, PartnerSetup, Feedback, recomendación de
impresión, Tag NFC, historial de ubicación, telemetría Mainline y **Chrome**.

> Se retiró Chrome porque ya está **Firefox** instalado. Si se necesita Chrome:
> `adb -s HA1NKLG3 shell cmd package install-existing --user 0 com.android.chrome`.

## Otras (1)

- `com.motorola.demo` — modo demo.

## Lo que NO se tocó (y por qué)

| Paquete | Motivo |
|---|---|
| `com.lenovo.ue.device` + `com.lenovo.tbengine` | **Riesgo de bootloop/reset** en tablets Lenovo si se quitan; además `tbengine` gestiona OTA |
| `com.lenovo.ota` | Actualizaciones del sistema |
| `com.tblenovo.launcher`, `com.lenovo.launcher.provider`, `com.tblenovo.wallpaper` | Home y launcher |
| `com.lenovo.faceauthentication` | Desbloqueo facial |
| `com.lenovotab.camera` | Cámara (no hay otra app de cámara) |
| `com.dolby.daxservice`, `com.dolby.daxappui2` | Audio Dolby Atmos |
| `com.lenovo.penmenu`, `com.lenovo.screencapture`, `com.lenovo.smartnavigation`, `com.lenovo.inputdevices`, `com.lenovo.landscapevision` | Funciones del lápiz, grabación, navegación y ventanas |
| `com.google.android.gms`, `com.google.android.gsf`, `com.android.vending` | Servicios de Google y Play Store (cuenta/FRP) |
| `com.google.android.webview`, `com.google.android.packageinstaller`, `com.google.android.permissioncontroller` | Infraestructura crítica |
| `com.google.android.inputmethod.latin` | Teclado (Gboard) |
| `com.google.android.tts` | Síntesis de voz / accesibilidad |
| `com.google.android.gm` | Gmail: acceso a la cuenta Google (llave del FRP) |
| `com.google.android.apps.messaging` | SMS (posibles códigos de verificación) |
| `com.google.android.contacts`, `calendar`, `deskclock`, `keep` | Apps personales |
| `com.google.android.marvin.talkback` | Accesibilidad |
| `com.google.android.setupwizard` | Ya estaba **deshabilitado**, no se desinstaló (FRP) |
| Microsoft Office/OneNote, Squid, Bamboo, Netflix, Bing, Grabadora | Apps de usuario/preinstaladas: no se tocaron |

## Comprobación posterior

```bash
adb -s HA1NKLG3 shell 'pm list packages | wc -l'      # 261
adb -s HA1NKLG3 shell 'pm list packages -d'            # vacío
adb -s HA1NKLG3 shell 'pidof com.android.systemui'     # sigue vivo
adb -s HA1NKLG3 shell cmd package resolve-activity --brief \
  -a android.intent.action.MAIN -c android.intent.category.HOME | tail -n1
```

Tras el debloat: Home sigue en `com.tblenovo.launcher/...SearchLauncher`, SystemUI
activo, barra de estado sin bloqueos y 0 apps deshabilitadas.
