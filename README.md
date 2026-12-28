# Poke Lu — Generación I

V1 en desarrollo. La demo local permite probar los cuatro modos con tres criaturas originales y nueve pistas de prueba. Las ilustraciones SVG y las pistas se crearon para esta demo. Las fuentes locales incluyen sus licencias OFL en `frontend/public/`.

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

El build valida exclusivamente el catálogo de muestra y sus imágenes, comprueba tipos y genera `frontend/dist/`. Playwright prueba ese resultado desde `frontend/e2e/`. Mantener el archivo local `.env` en la raíz. La demo y el build no requieren credenciales. La variable de `.env.example` queda reservada para la preparación de adivinanzas.

## Despliegue

Cada actualización de `main`, incluidos los merges y los pushes directos, ejecuta las pruebas Vitest, valida la demo y compila la web. Si pasan los controles del paquete, GitHub Actions publica únicamente `frontend/dist/` en [GitHub Pages](https://amilcarpg.github.io/pokelu/). Se puede repetir manualmente desde `main`. FastAPI permanece independiente. Para construir la API desde la raíz usa `docker build -t pokelu-api:v1 backend`.

Para probar la PWA localmente ejecuta `npm run preview` después del build. Espera a que aparezca “Demo lista sin conexión”. El navegador conserva la versión activa hasta que se cierren las pestañas de la aplicación.

## Datos de desarrollo

Desde `scripts/`, ejecuta `python catalog/fetch_pokemon.py` y `python catalog/build_catalog.py` para reconstruir las 151 fichas técnicas de PokéAPI en `data/species.json`. Estas fichas tienen pendiente la revisión visual y quedan fuera de la demo.

Los siguientes utilitarios usan el entorno virtual de scripts. Mantén los materiales locales en `scripts/tmp/input/`, fuera de Git.

- `assets/optimize_images.py` procesa PNG transparentes numerados de 001 a 151 y exige un archivo `permissions.json` con una lista ordenada de registros con id, source, date (ISO), version, permission, attribution y authorized. La revisión de permisos es humana.
- `riddles/generate_riddles.py` requiere `reviewed-facts.json` con una lista ordenada de 151 registros con id, name, facts y reviewed. Envía solo los tres primeros campos a Mistral y guarda borradores reanudables en `tmp/drafts/`. Requiere una clave local y puede consumir cuota. Las 453 pistas requieren revisión antes de incorporarse.

## Lectura recomendada

1. [PRODUCT.md](docs/PRODUCT.md): visión y límites del producto.
2. [ROADMAP.md](docs/ROADMAP.md): evolución por versiones.
3. [SPEC-V1.md](docs/specs/SPEC-V1.md): alcance y criterios de aceptación de la V1.
4. [ARCHITECTURE.md](docs/ARCHITECTURE.md): stack y decisiones técnicas.
5. [AGENTS.md](AGENTS.md): reglas para agentes y desarrolladores.

La V1 es web responsive e instalable (PWA), con Svelte, TypeScript, Vite y FastAPI. No incluye publicación en tiendas, cuentas ni audio. La experiencia principal debe funcionar offline después de preparar el caché. Los cuatro modos funcionan sin IA en ejecución; las 453 adivinanzas se preparan con Mistral durante el desarrollo. La interpretación de frases mediante Mistral queda para V2.
