# 09 — Pendientes y riesgos

## Pendientes (por decidir / hacer)

| # | Pendiente | Prioridad | Nota |
|---|---|---|---|
| 1 | **Cambiar la contraseña** de `<tu-cuenta>@gmail.com` | **Alta** | Si se compartió en el chat; es la llave del FRP |
| 2 | Activar **2FA + recuperación** en esa cuenta | **Alta** | Sin 2FA, perder la cuenta = perder la llave del FRP |
| 3 | **Agregar una segunda cuenta Google** de respaldo | Media | Google mete todas las cuentas al bloque FRP |
| 4 | Guardar el **patrón** en un lugar seguro | Media | Única credencial local; `Quality 0` |
| 5 | **Probar un reinicio** (solo con consentimiento) | Media | Verificar si el setup vuelve o no |
| 6 | Verificar en vivo Home / Recientes / panel | Baja | Ya probado por flags y logs |
| 7 | Exportar inventario a CSV/Excel si se necesita | Baja | Ya existe `apps_inventario.csv` |

---

## Riesgos abiertos

### 1. Reinicio no verificado (el principal)

El equipo lleva **4 h sin reiniciar**. Los flags dicen que está provisionado y el
Setup Wizard está deshabilitado, así que **en teoría** arrancaría directo al launcher.
Pero:

- La partición FRP **sigue intacta**.
- `ro.boot.bootreason=reboot,factory_reset` sigue presente.
- No se ha comprobado que el FRP "acepte" el estado actual al arrancar.

**No es un riesgo de pérdida de datos**, pero sí de volver a la pantalla de verificación.
Mitigación: hacer la prueba de forma controlada, con ADB autorizado y la cuenta a mano.

### 2. Una sola cuenta Google

Si esa cuenta se pierde o se elimina del equipo, el FRP podría quedar **sin llave
válida** para un futuro reset. Mitigación: agregar una segunda cuenta propia.

### 3. Contraseña compartida

La contraseña de la cuenta se escribió en el chat. Cualquiera con acceso a esa
conversación podría intentar usarla. **Cambiarla ya** y activar 2FA.

### 4. El FRP no se puede "eliminar"

Es por diseño. Cualquier intento de borrar/parchear la partición o desactivar el flag
de protección se consideró **fuera de alcance** (bypass). No hay root ni forma limpia.

### 5. Shizuku se detiene al reiniciar

No es un fallo: el servidor se lanza por ADB y muere con el reinicio. Mitigación:
volver a ejecutar `./start_shizuku.sh`.

### 6. ADB por Wi-Fi tras reiniciar

`service.adb.tcp.port=5555` está puesto, pero si la tablet no reconecta a la misma red
o cambia de IP, `192.168.1.99:5555` dejará de responder. El USB (`HA1NKLG3`) sigue
siendo la vía fiable.

### 7. Credencial de calidad 0

El patrón tiene `Quality: 0`, es decir, **sin hardware reforzado** (no hay StrongBox /
TEE-backed credential). No afecta al uso normal, pero es menos resistente a ataques
físicos.

### 8. Apps de terceros

F-Droid y Aurora se instalaron tras **verificar SHA-256** contra las copias oficiales.
Canta se instaló desde F-Droid. Aun así, conviene:

- Instalar solo desde F-Droid/Aurora con firmas verificadas.
- No dar permisos de root a apps desconocidas (Shizuku es potente).
- Revisar qué apps tienen `REQUEST_INSTALL_PACKAGES`.

### 9. Restos de Shark

`com.shark.kty` ya no está instalado. Solo quedan **logs de crash** en el buffer
(20:51–20:52), que se borran solos o con `adb logcat -c`. No hay riesgo activo.

### 10. `com.tblenovo.center` desinstalada con datos

Está desinstalada para el usuario 0 pero **conserva datos** (`pm list packages -u`).
Si se necesita, se puede reinstalar desde la tienda Lenovo o restaurar el APK de
fábrica. No afecta al funcionamiento.

### 11. Apps retiradas en el debloat (34)

Se retiraron 34 paquetes de sistema con `pm uninstall --user 0` (ver `docs/debloat/`).
Si alguna función dependiera de una app retirada (por ejemplo Chrome, YouTube, Maps,
Fotos o Lenovo ID), se restaura al instante con `cmd package install-existing --user 0 <pkg>`
o `./docs/debloat/restaurar.sh`. No se tocaron `com.lenovo.ue.device` ni
`com.lenovo.tbengine` (riesgo de bootloop/reset) ni `com.google.android.setupwizard`
(ya deshabilitado).

---

## Lo que NO se debe hacer

- ❌ Restablecer de fábrica "para probar" sin cuenta/2FA a mano.
- ❌ Borrar o parchear la partición FRP.
- ❌ Desbloquear el bootloader / flashear imágenes no oficiales.
- ❌ Quitar la única cuenta Google sin agregar otra antes.
- ❌ Dar `INSTALL_PACKAGES` o root a apps que no se controlen.
- ❌ Ejecutar `pm install /sdcard/...` (falla por SELinux; usar `/data/local/tmp`).
