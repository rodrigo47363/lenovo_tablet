# 10 — Herramientas y archivos

## Estructura del repositorio

```
/home/rodrigo47363/lenovo_tablet/
├── .gitignore                    # excluye binarios grandes (*.apk, *.idsig) y .keys/
├── .keys/
│   └── shark-debug.jks           # keystore del intento Shark (alias shark)
├── README.md                     # entrada rápida
├── SHA256SUMS                    # hashes de todos los archivos del repo
├── start_shizuku.sh              # arranca el servidor de Shizuku por ADB
├── tools/
│   ├── estado.sh                 # snapshot de solo lectura (equivalente al doc 05)
│   ├── inventario.sh             # regenera docs/inventario/
│   ├── adbui.py                  # helper de UI por ADB (show / tap / type)
│   └── shark/
│       ├── apk_minsdk.py         # lee/cambia minSdkVersion del APK
│       └── patch_minsdk.py       # parchea minSdk + NOP a VarHandle
├── artifacts/
│   ├── apk/
│   │   ├── F-Droid_2.0.3.apk             # copia oficial verificada
│   │   ├── AuroraStore_4.8.5.apk         # copia oficial verificada (repo F-Droid)
│   │   └── LenovoLauncher_stock.apk      # launcher de fábrica (extraído)
│   └── shark/                            # APKs del intento de root descartado
│       ├── Shark-en_2.6.1.apk
│       ├── Shark-en_2.6.1-patched.apk
│       ├── Shark-en_2.6.1-patched-unsigned.apk
│       ├── Shark-en_2.6.1-patched-aligned.apk
│       └── Shark-en_2.6.1-patched.apk.idsig
└── docs/
    ├── README.md
    ├── 01-dispositivo.md … 10-herramientas-y-archivos.md
    ├── debloat/
    │   ├── README.md                     # detalle de las 34 apps retiradas y reversión
    │   ├── restaurar.sh                  # restaura las 34 apps con install-existing
    │   ├── desinstaladas.txt / .csv      # listado final (34) con grupo, tamaño y motivo
    │   ├── lista-tanda-1.txt / 2.txt     # listas enviadas a pm uninstall --user 0
    │   ├── resultado-tanda-1.txt / 2.txt # salida real de cada tanda
    │   └── paquetes-*-antes.txt          # baseline previo (295: 15 usuario + 280 sistema)
    ├── evidencia/
    │   └── estado-AAAAMMDD_HHMM.txt      # salidas reales de tools/estado.sh
    └── inventario/
        ├── apps_inventario.csv           # 261 filas (+ cabecera): paquete, nombre, categoría, versión, UID, ruta
        ├── apps_all_raw.txt              # salida cruda de pm list packages -f -U --show-versioncode
        ├── apps_third.txt                # 15 de usuario
        ├── apps_system.txt               # 246 de sistema (tras debloat)
        ├── apps_disabled.txt             # vacío (0 deshabilitadas)
        └── apps_uninstalled_kept.txt     # desinstaladas con datos
```

---

## Scripts

### `start_shizuku.sh`

Arranca el servidor de Shizuku usando la librería nativa del APK y comprueba que
quedó corriendo como `shell`.

```bash
SERIAL=HA1NKLG3 ./start_shizuku.sh
```

- El serial se puede sobreescribir con la variable `SERIAL`.
- Localiza `libshizuku.so` con `pm path` (soporta actualizaciones de la app).
- Tras reiniciar la tablet **hay que volver a ejecutarlo**.

### `tools/adbui.py`

Helper mínimo de automatización de UI (usa `uiautomator dump`).

```bash
python3 tools/adbui.py show              # árbol de la pantalla actual
python3 tools/adbui.py tap "Ajustes"     # toca el primer nodo con ese texto
python3 tools/adbui.py tap "OK" --exact  # coincidencia exacta
python3 tools/adbui.py type "texto"      # escribe en el campo enfocado
```

> Compite por el foco con el usuario. No usarlo mientras la persona use la tablet.

### `tools/estado.sh`

Snapshot de **solo lectura** (no escribe nada en la tablet). Sirve para reproducir el
doc 05 y archivar evidencia:

```bash
./tools/estado.sh > docs/evidencia/estado-$(date +%Y-%m-%d_%H%M).txt
```

Incluye identidad, flags FRP, bloqueo, cuentas, accesibilidad, Shizuku, batería,
almacenamiento, primer plano, conteo de paquetes y últimas líneas FRP del logcat.

### `tools/inventario.sh`

Regenera `docs/inventario/` (crudo + listas de usuario/sistema/deshabilitadas):

```bash
./tools/inventario.sh
```

### `tools/shark/`

Utilidades del intento de root descartado:

- `apk_minsdk.py`: lee y reescribe `minSdkVersion` en el manifiesto binario.
- `patch_minsdk.py`: aplica el parche y el NOP a `VarHandle.storeStoreFence`.

Se conservan como referencia; **no se usan**.

---

## APKs y hashes

### Instaladores verificados

| Archivo | SHA-256 | Verificado contra |
|---|---|---|
| `F-Droid_2.0.3.apk` | `dac55a0d17b1edf7e7286b48cfbd70c7c52fbb32a00af062c68830a437c47959` | `https://f-droid.org/F-Droid.apk` |
| `AuroraStore_4.8.5.apk` | `925f1ab362c0dab909df1329599fdcbe7b8f1191b07da4f5b270091416296c1d` | `https://f-droid.org/repo/com.aurora.store_77.apk` |
| `LenovoLauncher_stock.apk` | `e8dc5f3572e81e826620c52fcbfe8b0e19ff199c0dcb1f73bbda9477f4a30272` | APK extraído de la tablet |

Comprobación:

```bash
sha256sum artifacts/apk/*.apk
```

### Shark (abandonado, en `artifacts/shark/`)

| Archivo | SHA-256 |
|---|---|
| `Shark-en_2.6.1.apk` | `e1cbcf06a3ebaf7316c8de36127eb559e45b53feac6b185fc98d175b033e40a1` |
| `Shark-en_2.6.1-patched.apk` | `425a2dbcb3ae929301be18274c53e783db0a5810de329c7b1f0ad93d777dc939` |
| `Shark-en_2.6.1-patched-unsigned.apk` | `e27efb602ce7fca795e3c7a01eb780794a816f84d96755db5a13f9539b951478` |
| `Shark-en_2.6.1-patched-aligned.apk` | `867cdb110c77ad6da3e6fbf04ef2f86973e729742a979b0a2f14c54efc4df7c4` |
| `Shark-en_2.6.1-patched.apk.idsig` | `19ec31229219f399efd1022f66a1dcc9f9472c13ef648e2cc5d15aab0790a965` |
| `.keys/shark-debug.jks` | `a2c669190bd5de9c96864f08685366f5761fe80d0f40b371b3f4773be123f735` |

> Firmados con `.keys/shark-debug.jks` (alias `shark`).
> `com.shark.kty` **no está instalado** en la tablet.

### `SHA256SUMS`

En la raíz del repo hay un archivo `SHA256SUMS` con el hash de **todos** los archivos
(incluidos docs e inventario), para detectar cambios o corrupción:

```bash
sha256sum -c SHA256SUMS
```

---

## Artefactos de análisis (en `/tmp/opencode`, temporales)

Se usaron para confirmar las causas raíz contra código real:

| Ruta | Contenido |
|---|---|
| `/tmp/opencode/services.jar` | `services.jar` extraído de la tablet |
| `/tmp/opencode/svc/` | clases desempaquetadas |
| `/tmp/opencode/svc_smali2/` | baksmali de servicios (incluye la guarda FRP de `PackageInstallerSession`) |
| `/tmp/opencode/launcher_smali/` | launcher Lenovo decompilado |
| `/tmp/opencode/launcher_smali/smali/com/android/quickstep/OverviewCommandHelper.smali` | lógica de Recientes / screen pinning |
| `/tmp/opencode/LenovoLauncher_row.apk` | APK del launcher extraído |

> `/tmp` puede limpiarse. Las copias que importan ya están en `artifacts/apk/` y en
> `docs/inventario/`; los smali se pueden regenerar con `baksmali` desde el
> `services.jar` de la tablet si hiciera falta.

---

## Comandos de referencia rápida

```bash
# Estado
adb -s HA1NKLG3 shell 'settings get secure secure_frp_mode; \
  settings get secure user_setup_complete; settings get global device_provisioned'

# Reiniciar Shizuku
cd /home/rodrigo47363/lenovo_tablet && ./start_shizuku.sh

# Reinstalar F-Droid verificado
adb -s HA1NKLG3 install -r -g artifacts/apk/F-Droid_2.0.3.apk

# Regenerar inventario
adb -s HA1NKLG3 shell pm list packages -f -U --show-versioncode \
  > docs/inventario/apps_all_raw.txt
```
