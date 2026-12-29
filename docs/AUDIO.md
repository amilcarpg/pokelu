# Audio de nombres — V2

Estado vigente: MVP con assets de prueba, publicación provisional de los WAV aprobada por el responsable conforme a AGENTS.md. `mvpUseApproved` no equivale a licencia definitiva verificada. Los apartados de preparación anteriores se conservan como historial.

## Entrega del MVP con voz uniforme

Se incluyen los 151 WAV de Sabina en el repositorio y el build público. Se comprobó que todos conservan exactamente los bytes de los originales: 10.716.112 bytes, 242,84 segundos. No se regeneraron nombres ni pistas. La aprobación provisional está registrada en el manifiesto; `distributionAuthorized` sigue en `false` y la revisión auditiva completa permanece pendiente.

Verificación real: `npm test` 12 aprobadas; Pytest de scripts 27 y de backend 2 aprobadas; `npm run build` correcto con catálogo y tipos validados; `npm run e2e` 49 aprobadas y 2 omitidas (rendimiento en Firefox y WebKit). La suite pública incluye ahora las seis pruebas de archivos guardados, con reproducción real offline en los cuatro modos, altavoz y errores controlados. Se silencian los elementos de audio de las pruebas sin modificar el volumen del sistema. Validación del paquete: 14.742.258 bytes, con 151 WAV y el manifiesto. Reimportar la colección idéntica no modifica los archivos. No se han añadido dependencias ni usado Mistral.

## Publicación provisional de Sabina en Pages

El responsable confirma que el proyecto es un MVP con assets de prueba y solicita que Pages use los WAV guardados. Los 151 archivos se importan sin regeneración a `frontend/src/assets/names/`; el build normal los incluye bajo `art/names/`. Todos los dispositivos reproducen los mismos archivos, con descarga progresiva, validación de caché y control de sonido.

El manifiesto conserva `distributionAuthorized: false` y la revisión definitiva pendiente. La decisión del responsable se registra por separado con `mvpUseApproved: true` y `mvpUseReference` hacia la política aprobada en AGENTS.md. Esta aprobación provisional permite publicar los assets de prueba del MVP sin afirmar que exista una licencia verificada del proveedor. La pronunciación tampoco se marca como revisada automáticamente.

Con la aprobación registrada, desde la raíz:

```powershell
python scripts/assets/import_name_audio.py scripts/tmp/voices/names
Set-Location frontend
npm run build
npm run e2e
python ../scripts/check_build.py
```

El importador comprueba la colección completa, conserva cada byte y hash, permite repetir una importación idéntica y rechaza reemplazar una colección distinta. El validador previo, Vite y la revisión del paquete público exigen autorización documentada o aprobación provisional del MVP con referencia. Las pruebas de lectura sirven tanto para voces del dispositivo como para archivos guardados; las pruebas de reproducción real se incluyen en la suite pública con el manifiesto importado.

Referencia de investigación anterior: la respuesta de [Microsoft Q&A sobre TTS y uso comercial](https://learn.microsoft.com/en-us/answers/questions/3181452/microsoft-text-to-speech-and-commercial-use) está firmada por un asesor independiente; no se toma como una licencia específica de redistribución de Sabina. La publicación actual se registra como prueba del MVP aprobada por el responsable.

Verificación de la preparación: Vitest 12 aprobadas, Pytest scripts 26 y backend 2 aprobadas; tras añadir la comprobación del paquete sin permiso se repitió `tests/test_name_audio.py` (4 aprobadas). Builds normal y de vista previa correctos. Playwright general 43 aprobadas y 2 omitidas; reproducción real de WAV 6 aprobadas. Colección fuente intacta: 151 archivos, 10.716.112 bytes y 242,84 segundos. La importación de la colección real fue rechazada por falta de autorización, sin crear el directorio público. Tamaño del paquete normal 3.986.301 bytes; vista previa con audios y manifiesto 14.741.696 bytes. No se verificó ni publicó un paquete público con Sabina: sigue pendiente la referencia de autorización.

Archivos de la integración: `scripts/assets/import_name_audio.py`, `scripts/assets/validate_name_audio.py`, `scripts/validate_catalog.py`, `scripts/check_build.py`, `scripts/tests/test_name_audio.py`, `frontend/vite.config.ts`, `frontend/playwright.config.ts`, `frontend/e2e/speech.spec.ts`, los 151 WAV y su manifiesto bajo `frontend/src/assets/names/`, AGENTS.md, créditos, PRODUCT.md, README, AUDIO.md y SPEC-V2.md. Sin dependencias nuevas, regeneración de contenido o consumo de Mistral. Las secciones siguientes conservan evidencias históricas de cada etapa.

Requisito: V2-RF01. El usuario aprobó generar una vez los 151 nombres con una voz instalada en su PC y eligió más ChatGPT/Codex: síntesis de Windows, validación local y ninguna intervención de Mistral. La lectura de las 453 adivinanzas queda para V3.

## Archivos generados

Voz: Microsoft Sabina Desktop, es-MX, velocidad -1. Exportación local mediante System.Speech a WAV PCM mono de 22.050 Hz y 16 bits. No se graba el micrófono ni el sonido de los altavoces; no se modifica el volumen del sistema. Sin llamadas a servicios de voz, Mistral o ElevenLabs ni dependencias nuevas.

Los archivos `001.wav` a `151.wav` y `manifest.json` están en `scripts/tmp/voices/names/`, excluidos de Git. El registro enlaza cada ID y nombre con un hash SHA-256 y conserva `pronunciationReviewed: false` y `distributionAuthorized: false`. No se redistribuyen archivos del motor o las voces de Windows.

Resultado automático: 151 archivos, 10.716.112 bytes de audio, 242,84 segundos. Se comprobó primero una muestra de tres archivos y luego el conjunto completo. Validación de IDs, nombres, rutas, integridad, formato, duración y señal no silenciosa. No equivale a revisión auditiva, aprobación humana ni autorización de distribución.

## Preparar y validar

Desde la raíz, con Windows PowerShell y una voz española instalada:

```powershell
# Genera hasta tres pendientes y guarda el progreso tras cada archivo.
& scripts/assets/export_name_audio.ps1 -Limit 3
# Continúa hasta completar los 151; no regenera los existentes.
& scripts/assets/export_name_audio.ps1 -Limit 151
python scripts/assets/validate_name_audio.py scripts/tmp/voices/names --complete
```

La reejecución del lote completo se verificó: cero archivos nuevos. Un archivo modificado o una configuración incompatible detienen la reanudación. Para probar otra voz, usar un nuevo directorio bajo `scripts/tmp/` mediante `-Voice` y `-OutputDirectory`, sin sobrescribir la colección actual. El script restringe la salida a ese directorio temporal mientras los permisos sigan pendientes.

## Probar en el juego

```powershell
Set-Location frontend
npm run build:voices
npm run preview:voices
```

Abrir [la vista previa local](http://127.0.0.1:4181/pokelu/). Su distribución se guarda en `scripts/tmp/voice-site/pokelu/`. En Descubre y Silueta, Revelar o tocar la imagen reproduce el nombre si el altavoz está activo. El botón de altavoz permite activar/silenciar: silenciar detiene la lectura y la elección se comparte entre ambos modos y se conserva al ir al menú y volver, durante la sesión. En Adivinanzas se escucha manualmente después de revelar; en Detective, después de revelar un único candidato. No hay lectura de pistas ni audio antes de revelar. Detener, avanzar o salir cancela la reproducción. Un archivo ausente muestra un error y permite continuar.

Esperar a «Demo lista sin conexión» antes de cortar la red. El Service Worker incluye y verifica los 151 WAV y permite solicitudes parciales de audio desde la caché, necesarias para la reproducción en WebKit. El paquete local con voces ocupa 14.716.959 bytes, por debajo de 30 MB. Mantener la vista previa limitada a localhost.

La compilación pública normal sigue utilizando las voces locales del dispositivo. Se verificó que `frontend/dist/` no contiene WAV. Los audios exportados no se incluyen ni publican automáticamente: sigue pendiente la referencia de permiso de distribución aplicable a esta voz y la escucha humana de los nombres. La documentación técnica de exportación no acredita esos permisos: [Microsoft Learn](https://learn.microsoft.com/en-us/dotnet/api/system.speech.synthesis.speechsynthesizer.setoutputtowavefile).

## Verificación

```powershell
Set-Location frontend
npm test
npm run build
npm run e2e
npm run build:voices
npx playwright test --config=playwright.voices.config.ts
```

La configuración E2E adicional usa el puerto 4181 y únicamente la vista previa de voces. Prueba reproducción real de los archivos en los cuatro modos sin red, sin voces del dispositivo; control de parada, rangos desde caché y archivo ausente. Las pruebas silencian el elemento de audio sin alterar el volumen del sistema. No certifican la pronunciación ni la instalación en móviles reales.

Resultados reales del incremento:

- `npm test`: 12 aprobadas, incluido el manejo de rangos de audio.
- Pytest de scripts: 24 aprobadas; Pytest de backend: 2 aprobadas.
- `npm run build` y `npm run build:voices`: correctos, con catálogo y tipos validados. Sigue el aviso preexistente de deprecación de `inlineDynamicImports` del tooling PWA.
- `npm run e2e`: 37 aprobadas y 2 omitidas (rendimiento fuera de Chromium). Tras añadir el límite de espera de reproducción se repitió la suite de lectura: 6 aprobadas.
- `npx playwright test --config=playwright.voices.config.ts`: 6 aprobadas, incluida reproducción offline real y archivo ausente en Chromium, Firefox y WebKit.
- Validación de distribución pública: 3.984.737 bytes y cero WAV; distribución local con voces: 14.716.959 bytes.
- `git diff --check`: sin errores de espacios; avisos LF/CRLF locales.

Durante las pruebas se ajustó la tolerancia del reinicio a 50 ms por el primer instante reproducible de WebKit (10 ms). Para probar errores de media en ese navegador se utiliza una URL realmente ausente, dado que la interceptación de peticiones no simulaba el fallo de forma fiable. El reproductor incluye un límite de espera de cinco segundos y evita mostrar errores de peticiones canceladas después de cambiar de pregunta.

Archivos principales: `scripts/assets/export_name_audio.ps1`, `scripts/assets/validate_name_audio.py`, `scripts/tests/test_name_audio.py`, `frontend/src/ReadAloud.svelte`, `frontend/src/lib/saved-name-audio.ts`, `frontend/src/Round.svelte`, `frontend/src/Detective.svelte`, `frontend/vite.config.ts`, `frontend/package.json`, `frontend/worker/sw.ts`, `frontend/worker/audio-range.ts`, `frontend/tests/audio-range.test.ts`, `frontend/e2e/saved-audio.spec.ts` y las configuraciones de Playwright. README y SPEC-V2 enlazan este registro. Cambios de scraping preexistentes ajenos a este incremento conservados.

## Ajuste de Descubre: altavoz y lectura al revelar

Solicitud aprobada del usuario, V2-RF01/V2-CP01: en Descubre, revelar o tocar la imagen lee el nombre con el altavoz activo. El control usa un icono original de altavoz con ondas o con aspa, área de 48×48 px, nombre accesible «Escuchar nombres», estado `aria-pressed` y teclado. Activo al abrir la aplicación; la elección se conserva en memoria al volver al menú, sin persistir datos. Silenciar cancela la lectura y evita las siguientes. Los otros modos mantienen los botones de lectura manual.

Archivos de este ajuste: `frontend/src/App.svelte` (preferencia en memoria), `frontend/src/Round.svelte` (icono y revelado), `frontend/src/ReadAloud.svelte` (lectura al montar y cancelación), suites `speech.spec.ts` y `saved-audio.spec.ts`, configuración de la vista previa de Playwright, este registro y SPEC-V2. No se regeneraron audios ni se modificaron pistas.

Verificación real: `npm test` (12 aprobadas), ambos builds correctos con catálogo y tipos validados; `npm run e2e` (40 aprobadas y 2 omitidas), suite de voces guardadas (6 aprobadas). Las pruebas comprueban lectura única al revelar, silencio antes de revelar y con el altavoz desactivado, cambio mediante teclado, cancelación y preferencia al regresar desde el menú. También se comprobó reproducción de los archivos al revelar en los tres navegadores sin red. No se repitió Pytest: este ajuste solo modifica frontend y documentación. Validación de paquetes: público 3.986.306 bytes y vista previa 14.718.528 bytes. Sin publicación ni validación en dispositivos móviles reales.

## Extensión aprobada a Silueta y entrega

El mismo control se aplica a Silueta y comparte la preferencia con Descubre. V2-RF01/V2-CP01: las pruebas simulan cada modo como punto de partida y verifican lectura al revelar, cancelación al silenciar, silencio en el otro modo y reactivación explícita. También se verifica reproducción real offline en ambos modos con los WAV locales. No se generan nuevos recursos.

Verificación del incremento para push y Pages: 12 unitarias, 24 Pytest de scripts y 2 de backend, 43 E2E generales aprobadas con 2 omitidas y 6 E2E de voz guardada aprobadas. Builds correctos; tamaño público 3.986.301 bytes y vista previa 14.718.523 bytes. Health local en puerto 8001 y documentación interactiva responden correctamente. El frontend público sigue utilizando voces locales del dispositivo y funciona sin el backend para los cuatro modos base; no publica los WAV pendientes de autorización.
