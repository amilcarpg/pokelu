# Poke Lu — Arquitectura técnica V1

Referencia de la base V1 cerrada por el usuario. Las extensiones autorizadas para la versión en curso se describen en [SPEC-V2.md](specs/SPEC-V2.md); las exclusiones de voz y LLM de este documento corresponden a V1.

V3 autoriza primero narración de adivinanzas conforme a [SPEC-V3.md](specs/SPEC-V3.md): 453 MP3 de Sabina preparados fuera del runtime, reproducción a 1,25× conservando tono y controles independientes. Reutiliza la PWA y la caché verificada, añadiendo soporte de rangos MP3. FFmpeg solo se usa en preparación local; el juego y el build con assets ya preparados no necesitan ese ejecutable ni llamadas a IA para narrar.

Decisión vigente V2: las frases del Detective se introducen solo con teclado físico o virtual. El flujo previsto es texto editado → solicitud explícita a FastAPI/Mistral → ID candidato validado → rechazo o confirmación con animación. No se incorpora captura de audio, permisos de micrófono ni reconocimiento de voz. La reproducción de nombres y efectos funciona por separado. La implementación vigente y sus límites se describen en [DETECTIVE.md](DETECTIVE.md).

Versión documental: 1.1 · 28/12/2026 · Stack y alcance aprobados

## Stack

| Capa | Selección |
|---|---|
| UI | Svelte 5, TypeScript estricto, CSS nativo |
| Build | Vite |
| PWA | vite-plugin-pwa / Service Worker, Web App Manifest |
| Backend | Python + FastAPI, Pydantic |
| Catálogo | JSON versionado y validado |
| Recursos | Official Artwork autorizado, optimizado a WebP con transparencia; siluetas por CSS |
| IA en preparación de datos | Mistral, generación de adivinanzas fuera del runtime; no dependencia en V1 |
| Pruebas | Vitest, Pytest, Playwright |
| Entrega | GitHub Pages para la web y FastAPI independiente en Docker |

Fijar versiones compatibles mediante lockfiles al iniciar el desarrollo. No se fijan versiones exactas de dependencias sin resolver y verificar su compatibilidad.

## Componentes y comunicación

```mermaid
flowchart TD
    N["Navegador PWA"] --> F["Svelte: UI y lógica local"]
    F --> C["Catálogo, pistas e imágenes locales"]
    F --> SW["Service Worker: caché versionado"]
    F -->|"Build estático"| B["GitHub Pages"]
    M["Mistral: generación de adivinanzas en desarrollo"] -.-> C
    P["PokéAPI: preparación del catálogo"] -.-> C
    B -->|"Shell y recursos"| N
```

El servidor no es requisito para jugar una vez disponible el caché. No se consulta PokéAPI ni Mistral en tiempo de juego. Los filtros y el reconocimiento de palabras clave son módulos deterministas en el cliente; no se implementa endpoint LLM en V1.

## Estructura objetivo

```text
frontend/
  src/
    components/
    games/
    lib/
      catalog.ts
      game-state.ts
      filters.ts
      detective.ts
  public/
    data/
    assets/
  tests/
backend/
  app/
    main.py
  tests/
scripts/
  build_catalog.py
frontend/e2e/
docs/
  specs/
```

La estructura es orientativa; mantener módulos pequeños sin crear capas vacías.

## Catálogo y preparación

1. Consultar la fuente de generaciones, por ejemplo https://pokeapi.co/api/v2/generation/1/ (campo pokemon_species).
2. Normalizar la lista de especies con sus números de Pokédex nacional, verificando que sea exactamente 1–151.
3. Obtener y normalizar metadatos pertinentes desde los endpoints de especie y Pokémon. Excluir variantes, formas regionales, megaevoluciones y especies externas. Adoptar tipos contemporáneos de las especies base, sin pretender simular las reglas de los juegos originales de 1996.
4. Enriquecer colores secundarios, parecido animal y rasgos visuales con datos curados; normalizar tamaño mediante altura y registrar evolución dentro del catálogo y condición especial. Generar con Mistral tres adivinanzas en español por especie (fácil, intermedia, difícil), validar su exactitud y guardar las 453 entradas en JSON. No presentar inferencias como datos oficiales.
5. Validar el esquema, IDs, referencias y unicidad; no depender de URLs remotas en ejecución.
6. Registrar fuente, fecha, versión, permisos y atribución de cada recurso. Recursos sin autorización verificable no se incorporan; usar fixtures originales para desarrollar mientras se resuelve el permiso. No existe aún una licencia comprobada para el conjunto de imágenes.
7. Generar un artefacto local reproducible y versionado. Las adivinanzas se generan como texto original y se verifican antes de publicar; registrar modelo, fecha y versión del conjunto. No incluir credenciales ni resultados sin revisión.

Referencia técnica: https://pokeapi.co/docs/v2

## API y búsqueda local

| Método y ruta | Finalidad |
|---|---|
| GET /health | Comprobación básica del proceso sin secretos ni dependencias externas. |

FastAPI expone la ruta de salud de forma independiente. No se crea un endpoint LLM hasta V2. El reconocimiento de palabras clave en V1 utiliza un diccionario versionado de valores y sinónimos: normalizar mayúsculas, espacios, acentos y puntuación; reconocer palabras o expresiones por coincidencias completas; mostrar coincidencias ambiguas para selección y no aplicar términos desconocidos. La lógica de filtros es la misma para entradas visuales y escritas.

Preparación de adivinanzas: script de desarrollo que recibe el catálogo validado y llama a Mistral fuera del producto desplegado; almacenar modelo y fecha, validar esquema y exactamente tres niveles por especie, revisar contenido y publicar JSON estático. La clave se proporciona por entorno de desarrollo, nunca al frontend ni a la imagen Docker final. El script puede reanudar lotes fallidos sin duplicar registros. No requiere acceso a Mistral en ejecución.

V2: se evaluará la API gratuita de Mistral, disponibilidad, condiciones y límites; no crear su configuración, endpoints o dependencias de runtime en V1.

## PWA y caché

- Manifest con nombre, iconos propios autorizados, start_url, display standalone y colores de marca; HTTPS en producción.
- Precargar shell, catálogo y adivinanzas; descargar progresivamente imágenes y otros recursos en segundo plano. Priorizar recursos de la pregunta actual, permitir iniciar online sin esperar la descarga completa y comunicar progreso. Verificar los 151 recursos antes de declarar disponibilidad offline completa; permitir reintentar descargas fallidas.
- Mostrar estado de descarga offline; no declarar disponibilidad hasta comprobar todos los recursos.
- Versionar cachés y publicar actualizaciones coherentes de catálogo y assets. No mezclar versiones; avisar y aplicar actualización al reiniciar la sesión.
- No cachear secretos; en V1 no existe tráfico de IA durante el juego.
- Considerar cuotas, expulsión de caché y diferencias de instalación en Safari/iOS y otros navegadores. Si el navegador elimina datos, ofrecer volver a preparar offline.
- localStorage únicamente para preferencias simples si se necesitan. No guardar historial personal ni implementar SQLite en V1 sin requisito aprobado.

## Despliegue

GitHub Actions compila la web con Node y publica frontend/dist en GitHub Pages con base /pokelu/. El contenedor de FastAPI se construirá con contexto backend/. HTTPS mediante infraestructura frontal. Sin servidor Vite de desarrollo en producción. Imagen de contenedor sin secretos. Configurar logs mínimos y sin texto de menores.

## Rendimiento y almacenamiento

Objetivos aprobados: carga inicial del menú ≤3 s; p95 ≤200 ms para cambio de Pokémon, revelado y aplicación de filtros con caché preparado; recursos offline totales ≤30 MB, sin audio. Referencias: iPhone/Safari, Android/Chrome, tablet/Safari o Chrome y PC/Chrome. Definir y documentar modelo de dispositivo y condiciones de red reproducibles antes de medir; los objetivos no son resultados medidos.

## Decisiones explícitas

- ADR-01: Svelte + Vite por simplicidad y organización de componentes, no porque exista una garantía medida de superioridad.
- ADR-02: PWA desde V1, sin Capacitor ni Flutter.
- ADR-03: FastAPI definitivo; lógica del juego local, sin proveedor de IA durante V1.
- ADR-04: JSON, no base de datos; no cuentas ni sincronización.
- ADR-05: recursos locales para juego offline, sujetos a permisos y límites de navegador.
- ADR-06: no SvelteKit, Redux, Tailwind, microservicios ni motor de videojuegos en V1.
- ADR-07: Web estática en GitHub Pages y FastAPI independiente. npm para la web y pip con entornos venv separados y versiones fijadas en requirements.txt para backend y scripts.
