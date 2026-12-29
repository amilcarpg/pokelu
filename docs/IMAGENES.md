# Imágenes de Poke Lu

Las 151 respuestas se asocian por ID, del 001 al 151. La imagen es independiente del nombre, los filtros y las tres pistas. Cambiarla no consume cuota de Mistral.

## Probar las imágenes en la PC

1. Guarda los PNG transparentes como `001.png` a `151.png` en `scripts/tmp/input/`. Comprueba que los números coincidan con el catálogo.
2. Desde la raíz del proyecto en PowerShell ejecuta los comandos siguientes. El entorno de scripts debe tener instalados los paquetes de `scripts/requirements.txt`.

```powershell
scripts/.venv/Scripts/python scripts/assets/prepare_preview.py
Set-Location frontend
npm run build:private
npm run preview:private
```

3. Abre [la vista local](http://127.0.0.1:4180/pokelu/). El servidor solo escucha en esta PC. No compartas este puerto por túnel. Si ya estaba abierto, cierra todas las pestañas de la vista local y vuelve a abrirla para activar la actualización de la PWA.

Los originales se conservan. Las copias WebP se guardan en `scripts/tmp/local-art/` y la web de prueba en `scripts/tmp/site/pokelu/`. Estas carpetas no se versionan. GitHub Pages y el servidor del puerto 8000 usan únicamente `frontend/dist/`.

## Sustituir los cuadrados en la versión distribuible

Verifica primero la autorización para el uso y la distribución previstos. La URL de descarga solo documenta el origen. En `scripts/tmp/input/permissions.json` guarda una lista de 151 registros en orden, uno por archivo. El siguiente ejemplo muestra un registro pendiente. Completa las referencias reales y marca `authorized` como verdadero solo cuando el permiso esté comprobado.

```json
[
  {
    "id": 1,
    "source": "URL exacta de procedencia",
    "date": "2026-12-28",
    "version": "Versión de la imagen",
    "permission": "Referencia al documento de autorización",
    "attribution": "Crédito que debe figurar en la publicación",
    "authorized": false
  }
]
```

Ejecuta desde la raíz y detente si falla cualquier paso.

```powershell
scripts/.venv/Scripts/python scripts/assets/import_art.py
Set-Location frontend
npm test
npm run build
python ../scripts/check_build.py
npm run e2e
```

La importación prepara el lote completo antes de sustituir `frontend/src/assets/pokemon/`. Guarda una copia anterior en `scripts/tmp/backups/`. Los originales y la evidencia privada no se publican. Comprueba los créditos exigidos antes de distribuir. Revisa los cambios en Git, las imágenes en Descubre y Silueta, las respuestas de Adivinanzas y la recarga offline. La publicación en Pages se activa al actualizar `main`.

Para volver a los cuadrados ejecuta desde la raíz `scripts/.venv/Scripts/python scripts/assets/import_art.py --cuadrados` y repite la compilación y las pruebas.
