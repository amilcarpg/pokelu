# Poke Lu — Generación I

V1 en desarrollo. La demo local permite probar los cuatro modos con tres criaturas originales y nueve pistas de prueba. Las ilustraciones SVG y las pistas se crearon para esta demo. Las fuentes locales incluyen sus licencias OFL en `frontend/public/`.

En Detective, elige una de las ocho categorías o escribe una palabra. Selecciona una sugerencia para aplicar la pista. Por ejemplo, «volador» permite escoger entre el tipo aire y el rasgo alas. Varios colores admiten cualquiera de ellos. Al añadir otra categoría también debe coincidir. Se puede deshacer incluso después de limpiar las pistas.

## Ejecutar en PowerShell

Probado con Node 24 y Python 3.11. Desde la raíz, con npm y pip disponibles, ejecutar una vez lo siguiente.

```powershell
python -m venv backend/.venv
backend/.venv/Scripts/python -m pip install -r backend/requirements.txt
python -m venv scripts/.venv
scripts/.venv/Scripts/python -m pip install -r scripts/requirements.txt
Set-Location frontend
npm ci
npx playwright install chromium firefox webkit
npm run dev
```

Abrir [Poke Lu local](http://localhost:5173/pokelu/) o la ruta indicada por Vite. La demo es independiente del backend. Para probar la API desde otra terminal en la raíz, ejecutar lo siguiente y visitar [health](http://127.0.0.1:8000/health).

```powershell
Set-Location backend
.venv/Scripts/python -m uvicorn app.main:app
```

### Probar la web compilada y la API en esta PC

Tras compilar la web, desde la raíz del repositorio y con el puerto 8000 libre, inicia esta vista previa en lugar del servidor anterior. Solo sirve la distribución pública y la ruta de salud.

```powershell
backend/.venv/Scripts/python -m uvicorn app.preview:app --factory --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log --no-proxy-headers
```

Abre [la vista previa local](http://127.0.0.1:8000/pokelu/). Para compartirla temporalmente con un móvil, ejecuta en otra terminal el siguiente comando si tienes cloudflared instalado en la carpeta local de Poke Lu.

```powershell
& "$env:LOCALAPPDATA\PokeLu\cloudflared.exe" tunnel --no-autoupdate --url http://127.0.0.1:8000 --protocol http2
```

La URL HTTPS que muestra cloudflared es pública, cambia al reiniciar y funciona mientras sigan activos los dos procesos. Para cerrar la conexión iniciada en tu terminal, pulsa Ctrl+C en la terminal del túnel. Comparte únicamente la vista previa de la compilación y evita exponer el servidor de desarrollo.

## Verificación desde la raíz

```powershell
Set-Location backend
.venv/Scripts/python -m pytest -q
Set-Location ../scripts
.venv/Scripts/python -m pytest -q
Set-Location ../frontend
npm test
npm run build
npm run e2e
```

El build valida el catálogo de muestra, sus pistas y sus imágenes, comprueba tipos y genera `frontend/dist/`. El modo Adivinanzas combina `demo.json` y `demo-riddles.json` por versión, ID y dificultad. Vitest comprueba por separado la correspondencia de los 453 textos con las 151 fichas. Playwright verifica las nueve pistas de la demo en los tres niveles. El archivo local `.env` se mantiene en la raíz. La demo y el build no requieren credenciales. La variable de `.env.example` queda reservada para la preparación de adivinanzas.

## Despliegue

Cada actualización de `main`, incluidos los merges y los pushes directos, ejecuta las pruebas Vitest, valida la demo y compila la web. Si pasan los controles del paquete, GitHub Actions publica únicamente `frontend/dist/` en [GitHub Pages](https://amilcarpg.github.io/pokelu/). Se puede repetir manualmente desde `main`. FastAPI permanece independiente. Para construir la API desde la raíz usa `docker build -t pokelu-api:v1 backend`.

Para probar la PWA localmente ejecuta `npm run preview` después del build. Espera a que aparezca “Demo lista sin conexión”. El navegador conserva la versión activa hasta que se cierren las pestañas de la aplicación.

## Datos de desarrollo

### Ilustraciones provisionales (RG07 y CP08)

Los archivos `frontend/src/assets/pokemon/001.webp` a `151.webp` son copias del mismo cuadrado original de Poke Lu, versión 2 del 28/12/2026. La plantilla `scripts/assets/square.webp` mide 512 × 512 px y tiene fondo transparente. El número del archivo corresponde al ID del catálogo. No se incluyen en el paquete de la demo hasta que se conecte el catálogo.

Para recuperar dibujos faltantes, ejecuta `scripts/.venv/Scripts/python scripts/assets/create_squares.py` desde la raíz. Se conservan todos los archivos existentes. Para sustituir un dibujo, documenta el permiso del recurso nuevo y guarda su WebP transparente con el mismo nombre. El registro de origen anterior solo se aplica a los cuadrados originales.

### Catálogo

Desde `scripts/`, ejecuta `python catalog/fetch_pokemon.py` y `python catalog/build_catalog.py` para reconstruir las 151 fichas técnicas de PokéAPI en `data/species.json`. Estas fichas tienen pendiente la revisión visual y quedan fuera de la demo.

Los siguientes utilitarios usan el entorno virtual de scripts. Mantén los materiales locales en `scripts/tmp/input/`, fuera de Git.

- `assets/optimize_images.py` procesa PNG transparentes numerados de 001 a 151 y exige un archivo `permissions.json` con una lista ordenada de registros con id, source, date (ISO), version, permission, attribution y authorized. La revisión de permisos es humana.
- `riddles/prepare_facts.py` extrae atributos de las fichas de PokéAPI sin leer las imágenes. Escribe `tmp/input/reviewed-facts.json` con la revisión pendiente y conserva cualquier archivo existente.
- `riddles/generate_riddles.py` procesa únicamente fichas revisadas. Envía solo id, name y facts a Mistral y guarda borradores reanudables en `tmp/drafts/`. Solo la acción `generar` necesita una clave local y puede consumir cuota.

### Reutilizar la herramienta de adivinanzas

La colección de texto [riddles.json](scripts/data/riddles.json) tiene 453 pistas de las 151 fichas. Los borradores se generaron con Ministral 8B y se editaron para corregir datos, mejorar la lectura en voz alta y distinguir las tres dificultades. La revisión editorial de Codex y las comprobaciones de CP04 no sustituyen la aprobación humana. El conjunto sigue separado de la demo pública.

El modelo predeterminado es `ministral-8b-latest`. Puedes elegir otro modelo de Mistral mediante la variable de entorno `MISTRAL_MODEL`. La exportación conserva el conjunto anterior si los datos coinciden y se detiene si el resultado es distinto para evitar perder una edición.

Desde la raíz, con el entorno de scripts instalado, ejecuta estos comandos por etapas.

```powershell
scripts/.venv/Scripts/python scripts/riddles/prepare_facts.py
scripts/.venv/Scripts/python scripts/riddles/generate_riddles.py estado
```

Comprueba los datos de cada ficha en `scripts/tmp/input/reviewed-facts.json`. Marca `reviewed` como `true` solo en las fichas verificadas. El siguiente ejemplo procesa hasta cinco fichas nuevas. Repite el comando para continuar. Sin límite recorre todas las fichas revisadas pendientes.

```powershell
scripts/.venv/Scripts/python scripts/riddles/generate_riddles.py generar --limite 5
```

Revisa exactitud, dificultad y redacción en cada archivo de `scripts/tmp/drafts/` antes de marcar su propio campo `reviewed` como `true`. Para regenerar una ficha, conserva el borrador anterior fuera de esa carpeta. Si han cambiado los datos de origen, la herramienta detecta el borrador desactualizado. La exportación local requiere 151 fichas y 453 pistas aprobadas y distintas. El resultado es `scripts/data/riddles.json`.

```powershell
scripts/.venv/Scripts/python scripts/riddles/generate_riddles.py exportar
```

## Lectura recomendada

1. [PRODUCT.md](docs/PRODUCT.md): visión y límites del producto.
2. [ROADMAP.md](docs/ROADMAP.md): evolución por versiones.
3. [SPEC-V1.md](docs/specs/SPEC-V1.md): alcance y criterios de aceptación de la V1.
4. [ARCHITECTURE.md](docs/ARCHITECTURE.md): stack y decisiones técnicas.
5. [AGENTS.md](AGENTS.md): reglas para agentes y desarrolladores.

La V1 es web responsive e instalable (PWA), con Svelte, TypeScript, Vite y FastAPI. No incluye publicación en tiendas, cuentas ni audio. La experiencia principal debe funcionar offline después de preparar el caché. Los cuatro modos funcionan sin IA en ejecución; las 453 adivinanzas se preparan con Mistral durante el desarrollo. La interpretación de frases mediante Mistral queda para V2.
