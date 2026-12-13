# 07 — FRP y seguridad

## Qué es el FRP (Factory Reset Protection)

Es una protección **anti-robo** de Android: al restablecer de fábrica, el equipo exige
la **cuenta Google** que estaba sincronizada antes del reset (o el bloqueo de pantalla,
según configuración). No es un candado que se "active" o "desactive" a voluntad: se
**arma automáticamente en cada restablecimiento**.

En este equipo:

```
ro.boot.bootreason = reboot,factory_reset
ro.frp.pst         = /dev/block/bootdevice/by-name/frp   (→ /dev/block/sda5)
ro.boot.flash.locked = 1
sys.oem_unlock_allowed = 0
```

La partición FRP **sigue existiendo y no se tocó**. El bootloader está bloqueado y el
desbloqueo OEM no está permitido.

---

## Qué se logró (y qué no)

### Logrado

- `secure_frp_mode = 0`: el sistema **ya no bloquea** instalaciones ni ajustes.
- El equipo quedó **provisionado** (`device_provisioned=1`, `user_setup_complete=1`).
- Al agregar `<tu-cuenta>@gmail.com` (~21:04), Google Play Services **reescribió el
  bloque FRP**:

```
[FrpUpdateIntentOperation] No FRP data present in app restriction,
                           using current Google accounts.
[FactoryResetProtectionManager] Updating data block with N accountIds
[PersistentDataBlockImpl] Writing container to disk
[FactoryResetProtectionManager] Write complete
```

- Resultado: el FRP **ya no está atado únicamente a la cuenta del dueño anterior**;
  ahora incluye la cuenta actual y, probablemente, el patrón.

### No logrado (ni intentado por diseño)

- **No** se borró ni parcheó la partición FRP.
- **No** se desactivó el flag de protección de arranque.
- **No** hay root ni forma de leer el bloque FRP desde `shell`
  (`Permission denied` sobre `/dev/block/.../frp`).
- **No** se puede garantizar el comportamiento tras un reset sin probarlo.

---

## ¿Se puede "quitar" el FRP?

**No de forma limpia ni permanente**, y no hace falta:

1. El FRP **se re-arma en cada restablecimiento de fábrica**. Aunque se borrara hoy,
   volvería en el siguiente reset.
2. La forma legítima de "resolverlo" es que el equipo tenga **una cuenta que controles**
   (y/o un bloqueo de pantalla), que es exactamente lo que ya pasó.
3. Las vías legítimas si algún día falla:
   - La cuenta Google vinculada (`<tu-cuenta>@gmail.com`) y su contraseña/2FA.
   - El **formulario de soporte de FRP de Google** con prueba de compra.
   - **Servicio técnico Lenovo** con factura.
4. Las vías no legítimas (parchear la partición, bypass, flasheo no autorizado) no se
   usaron y no se recomiendan: pueden dejar el equipo brickeado o con verified boot rojo.

> Si el objetivo es "que no me vuelva a pedir la cuenta vieja", **ya está cumplido**
> mientras la cuenta nueva siga en el equipo.

---

## Riesgos actuales

| Riesgo | Nivel | Mitigación |
|---|---|---|
| Solo hay **una** cuenta Google | Medio | Agregar una segunda cuenta propia como respaldo |
| La contraseña de esa cuenta **fue compartida** en el chat | **Alto** | Cambiarla ya; activar 2FA y recuperación |
| El patrón es la única credencial local | Medio | Recordarlo; considerar PIN numérico más fácil de teclear |
| Un reset de fábrica borraría cuentas, ajustes y ADB | Medio | No resetear "para probar" sin respaldo |
| Shizuku se detiene al reiniciar | Bajo | Volver a ejecutar `./start_shizuku.sh` |
| El bloque FRP podría no aceptar la cuenta nueva tras un reset | **No verificado** | No hacer reset sin antes confirmar cuenta/2FA |

---

## Recomendaciones concretas

1. **Cambiar la contraseña** de `<tu-cuenta>@gmail.com` (si se compartió en el chat).
2. Activar **verificación en dos pasos** y un método de recuperación (teléfono/correo
   alterno).
3. **Agregar una segunda cuenta Google** que el usuario controle. Google mete todas las
   cuentas actuales en el bloque FRP: dos cuentas = dos llaves.
4. **No hacer restablecimiento de fábrica** solo para comprobar el FRP. Si se hace:
   - Anotar la cuenta y contraseña actuales.
   - Verificar que la 2FA sea accesible.
   - Asumir que se perderá ADB hasta completar el setup.
5. Guardar el **patrón** en un lugar seguro; es la llave local del equipo.

---

## Cómo cambiar la cuenta temporal por la del cliente

Cada vez que se agregan o quitan cuentas Google, Google Play Services ejecuta
`FrpUpdateIntentOperation` y reescribe el bloque FRP con las cuentas activas. Para
entregar el equipo al cliente sin dejar el FRP sin llave:

1. **Agregar primero la cuenta del cliente** (con Wi-Fi): **Ajustes → Cuentas →
   Agregar cuenta → Google**.
2. **Verificar (opcional por ADB)** que Play Services reescribió el bloque
   (`Updating data block` → `Write complete`).
3. **Solo después, quitar la cuenta temporal**: **Ajustes → Cuentas → Google** →
   elegir la cuenta temporal → **Quitar cuenta**. Play Services volverá a reescribir
   el bloque FRP dejando únicamente la cuenta del cliente.
4. **Cambiar o quitar el patrón de pantalla** desde **Ajustes → Seguridad → Bloqueo
   de pantalla** según lo que pida el cliente.

> **Regla:** nunca dejar **0 cuentas Google** antes de agregar la del cliente, ni
> hacer restablecimiento de fábrica con la cuenta temporal todavía vinculada.

---

## Estado del FRP en una línea

> La protección **sigue armada a nivel de arranque**, pero su contenido ya apunta a la
> cuenta/patrón nuevos. No hace falta "quitarla"; hace falta **no perder esas llaves**.
