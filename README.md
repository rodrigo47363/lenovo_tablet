# Lenovo TB-J606L — documentación y herramientas

Repositorio de trabajo de la tablet **Lenovo TB-J606L** (Lenovo Tab P11, Android 11,
serial `HA1NKLG3`). Recoge la documentación de la puesta en marcha, el diagnóstico del
FRP, los cambios aplicados, el inventario completo de apps y los scripts usados.

## Empezar por aquí

- 📘 **[docs/README.md](docs/README.md)** — resumen ejecutivo, índice y estado actual.
- 🧭 **[docs/05-estado-actual.md](docs/05-estado-actual.md)** — snapshot verificable del equipo.
- 🔐 **[docs/07-frp-y-seguridad.md](docs/07-frp-y-seguridad.md)** — situación real del FRP.
- 📱 **[docs/06-inventario-apps.md](docs/06-inventario-apps.md)** — los 261 paquetes actuales (15 de usuario + 246 de sistema).
- 🧹 **[docs/debloat/README.md](docs/debloat/README.md)** — las 34 apps retiradas para el usuario 0 y cómo restaurarlas.
- 🛠️ **[docs/08-comandos.md](docs/08-comandos.md)** — runbook de comandos ADB.
- ⚠️ **[docs/09-pendientes-y-riesgos.md](docs/09-pendientes-y-riesgos.md)** — lo que falta.

## Herramientas

| Archivo | Para qué |
|---|---|
| `start_shizuku.sh` | Arrancar el servidor de Shizuku por ADB (tras cada reinicio) |
| `tools/estado.sh` | Snapshot de solo lectura del equipo (evidencia) |
| `tools/inventario.sh` | Regenerar el inventario de paquetes |
| `tools/adbui.py` | Ver/tocar/escribir en la UI por ADB |
| `tools/shark/*` | Utilidades del intento de root descartado |
| `artifacts/apk/` | F-Droid 2.0.3, Aurora Store 4.8.5 y launcher de fábrica (con SHA-256) |
| `artifacts/shark/` | APKs del intento de root descartado (`Shark-en_2.6.1*`) |
| `docs/debloat/restaurar.sh` | Restaurar las 34 apps retiradas en el debloat |
| `SHA256SUMS` | Hashes de todos los archivos (`sha256sum -c SHA256SUMS`) |

## Conexión

```bash
adb devices -l
# HA1NKLG3              device usb:...
# 192.168.1.99:5555     device
adb -s HA1NKLG3 shell echo ok
```

## Aviso

- El **FRP sigue armado** a nivel de arranque; su bloque ya fue reescrito con la cuenta
  actual. **No hacer restablecimiento de fábrica** sin la cuenta y su 2FA a mano.
- No se tocó la partición FRP, el bootloader ni el sistema de arranque.
- Detalle completo en [docs/07-frp-y-seguridad.md](docs/07-frp-y-seguridad.md).
