# Lectura de adivinanzas — V3

## Estado vigente: aprobación y ajuste de velocidad

El usuario aprueba las tres muestras iniciales y solicita un 25 % más de velocidad.
La lectura de pistas usa `playbackRate = 1.25` y `preservesPitch = true`; la síntesis
original de Sabina se conserva a velocidad −1. El cambio no acelera los nombres.
La revisión de texto conserva el reparto 227 Codex / 226 Mistral, sin reescribir las
453 adivinanzas. La aprobación de tres muestras no acredita escucha individual de
las 453 grabaciones ni permisos definitivos.

La integración añade un altavoz «Escuchar adivinanzas» activado inicialmente, con
preferencia en memoria durante la sesión, y acciones Repetir/Detener. Revelar,
avanzar, silenciar o salir detiene la pista. El nombre solo se puede escuchar tras
revelarlo. Se controla el bloqueo de reproducción automática del navegador con
una indicación para pulsar Repetir; los fallos no bloquean el juego textual.

Formato elegido para mantener el límite total existente de 30 MB: MP3 mono,
22.050 Hz y 32 kbps, sin etiquetas de respuesta. Los WAV originales quedan fuera
de Git. Se conservan sus hashes junto con el hash del MP3, del texto y la revisión.
La conversión usa FFmpeg/libmp3lame instalado en desarrollo; no añade bibliotecas
al runtime ni depende de un proveedor para narrar. La selección de Sabina y la
aprobación del piloto se registran para uso provisional del MVP; los permisos
definitivos permanecen pendientes.

Después de completar las revisiones del plan:

```powershell
# Reanuda únicamente las revisiones Mistral pendientes, guardando recibos y consumo.
scripts/.venv/Scripts/python scripts/assets/review_riddle_batch.py
# Reanuda WAV pendientes; conserva los tres del piloto sin regenerarlos.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/assets/export_riddle_audio.ps1 -All -Limit 453
# Valida WAV y revisiones, comprime pendientes e importa solo una colección completa.
scripts/.venv/Scripts/python scripts/assets/prepare_riddle_audio.py
scripts/.venv/Scripts/python scripts/assets/validate_riddle_audio.py frontend/src/assets/riddles
```

El revisor por lotes conserva progreso ante HTTP 429 y espera 35 segundos entre
lotes. No cambia el reparto ni reescribe contenido para superar un límite. Las
observaciones de Mistral son sugerencias del modelo, no defectos comprobados;
no se aplican automáticamente y pueden ser incorrectas. Se conservan aparte de
la aceptación humana y de la validación técnica.

Los apartados siguientes conservan el historial del piloto a velocidad original.
La vista previa local se actualiza a 1,25×; el registro de sus primeras mediciones
conserva las duraciones originales del WAV.

## Resultado de la integración a 1,25×

- 453 WAV originales: 133.774.332 bytes y 3.032,96 segundos; los tres del piloto
  se conservaron sin regenerar. 453 MP3: 12.250.488 bytes y 3.062,62 segundos de
  archivo antes de aplicar 1,25×. La diferencia de duración corresponde al
  empaquetado/retardo de codificación; no se aplica el aumento dos veces.
- Paquete final: **27.500.597 bytes**, por debajo de 30 MB, con 778 entradas en el
  manifiesto de caché. El audio se acelera al reproducir, no en la codificación.
- Revisión de narración completada: 227 textos Codex y 226 Mistral. Se conservan
  101 textos con observaciones del modelo sin cambios automáticos. No se presentan
  esas sugerencias como defectos comprobados o una revisión humana de exactitud.
- Mistral: 16 consultas exitosas incluyendo el piloto; consumo reportado acumulado
  12.830 tokens de entrada y 8.080 de salida (20.910). En este incremento: 20.631;
  el piloto previo consumió 279. Hubo dos respuestas 429 sin uso reportado, con
  progreso conservado y reanudación pausada. No se afirma consumo cero de esas
  respuestas ni se estima el coste de cuenta. Consumo de Codex no medido.
- Vitest 16, Pytest scripts 48 y backend 15 aprobadas. E2E general: **73 aprobadas
  y 2 omitidas**, piloto: 18 aprobadas. Repetición específica de controles a 360 px:
  3 aprobadas. Build/tipos y comprobación del paquete correctos; permanece el aviso
  conocido de deprecación de `inlineDynamicImports` del tooling PWA.
- Audio real offline en los tres niveles, velocidad 1,25× y conservación del tono
  activada, silencio persistente en sesión, ausencia de nombre oculto, cancelación,
  errores, rangos MP3 y reparación de un MP3 corrupto verificados automáticamente
  en Chromium, Firefox y WebKit. Las pruebas no miden acústicamente el tono.
- Reanudar: cero WAV nuevos, cero MP3 nuevos y cero revisiones/consultas nuevas.
  Sin publicación de este incremento en GitHub Pages. V3 no se declara cerrada.

Las pruebas del Detective necesitan compilar una URL, aunque usen respuestas
simuladas. Para reproducir toda la suite sin llamar al proveedor:

```powershell
Set-Location frontend
$previousDetectiveTestUrl = $env:VITE_DETECTIVE_API_URL
try {
    $env:VITE_DETECTIVE_API_URL = 'https://detective.example.invalid'
    npm run build
} finally { $env:VITE_DETECTIVE_API_URL = $previousDetectiveTestUrl }
npm run e2e
# Restaurar el build con la configuración habitual después de probar.
npm run build
python ../scripts/check_build.py
```

Evidencias y archivos modificados en
[v3-riddle-audio.json](evidence/v3-riddle-audio.json). Permanecen pendientes móviles
reales, revisión auditiva individual, revisión humana completa de las pistas y
permisos definitivos; el MVP conserva su aprobación provisional de recursos.

## Historial del piloto

El usuario eligió comenzar V3 por narración, Microsoft Sabina con reproducción
automática al mostrar la pista y reparto 50/50. Requisitos y límites en
[SPEC-V3.md](specs/SPEC-V3.md). Los textos de `scripts/data/riddles.json` no se
reescriben. No se ha integrado todavía la lectura de pistas en el juego público.

## Muestras y revisión

Se preparan 001/Fácil y 025/Difícil para revisión de texto de Codex, y 007/Intermedia
para revisión de Mistral. El reparto completo queda fijado por alternancia en orden
ID/dificultad: 227 Codex y 226 Mistral. Esta revisión para narración no sustituye
exactitud factual, permisos, escucha humana ni aceptación individual de las pistas.

La consulta real a `ministral-8b-2512` revisó un texto: 144 tokens de entrada y 135
de salida (279 en total). Señaló la metáfora «mi caparazón es mi casa» y la expresión
«hacer de fuente» como posibles dificultades de comprensión infantil. Se conservan
como observaciones pendientes de decisión humana; no se aplicaron reescrituras.
Codex revisó sus dos textos asignados para narración sin proponer modificaciones;
la comprensión de las metáforas de la pista difícil debe comprobarse con el usuario.
El consumo de Codex no se midió; las validaciones Python y síntesis Windows no usan
Mistral. Repetir la revisión del piloto produjo cero llamadas nuevas.

Voz: Microsoft Sabina Desktop, es-MX, velocidad −1, WAV PCM mono de 22.050 Hz y
16 bits. La síntesis escribe directamente al archivo, sin micrófono ni cambios de
volumen del sistema. Las muestras siguen locales, con `listeningReviewed: false`,
`distributionAuthorized: false` y sin aprobación de publicación registrada para
este lote. No se modifica la aprobación provisional de los 151 nombres existentes.

## Reproducir y reanudar

Desde la raíz, preparar el plan completo y exportar solo las tres muestras:

```powershell
scripts/.venv/Scripts/python scripts/assets/riddle_audio.py prepare
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/assets/export_riddle_audio.ps1 -Limit 3
scripts/.venv/Scripts/python scripts/assets/riddle_audio.py validate
scripts/.venv/Scripts/python scripts/assets/riddle_audio.py review --limit 1
```

La revisión Mistral requiere la clave local ya configurada, nunca se imprime ni
se envía a la vista previa. El resultado se guarda en `scripts/tmp/voices/riddles/reviews/`
con hash de texto, modelo y uso real. Codex conserva sus revisiones en el mismo
directorio; el generador de vista previa exige los tres registros. Un clon nuevo
necesita completar y registrar también las dos revisiones de Codex antes de crear
la página; no se marca como realizada una revisión por ejecutar un comando.

La configuración y los audios se guardan en `scripts/tmp/voices/riddles/`, fuera de
Git. Cada archivo enlaza ID/dificultad, texto exacto, SHA-256 de texto y WAV. El plan
está ligado al hash del JSON fuente. Una configuración distinta, audio modificado
o archivo sin registro detienen la reanudación. Repetir la exportación real del
piloto produjo cero audios nuevos. Una interrupción tras escribir un WAV y antes de
su manifiesto deja un archivo sin registro: se conserva aparte antes de reintentar,
sin sobrescribirlo automáticamente.

Con las revisiones registradas, generar y servir la vista previa:

```powershell
scripts/.venv/Scripts/python scripts/assets/riddle_audio.py preview
python -m http.server 4183 --bind 127.0.0.1 --directory scripts/tmp/voices/riddles
```

Abrir <http://127.0.0.1:4183/>. Elegir dificultad muestra y reproduce la pista;
silenciar la detiene e impide el siguiente inicio automático, repetir permite
escucha manual y detener reinicia la reproducción. El navegador puede requerir un
clic para permitir audio; en ese caso se muestra la acción manual. La página no
incluye nombres de respuestas ni recursos remotos, y no es una PWA o una prueba de
caché offline del producto. La preferencia de este piloto dura mientras la página
esté abierta; la preferencia de sesión del juego se implementará en la integración.

## Tamaño y siguiente paso

Resultado real del piloto: 3 WAV, **794.270 bytes**, **18,01 segundos**, 221
caracteres. La colección completa tiene 37.340 caracteres. Proyectar por caracteres
da aproximadamente 134 MB solo de narración WAV; es una estimación de una muestra
pequeña, no el tamaño medido de las 453 narraciones. No conviene incorporar el lote
completo con este formato al paquete público sin decidir compresión y presupuesto.
El comprobador actual limita el paquete completo a 30 MB; la especificación V1
excluía audio de su objetivo de tamaño. Este incremento no cambia ninguno de esos
límites ni afirma que el paquete de narración completo los cumpla.

Después de la escucha de estas tres muestras, acordar ajustes si hacen falta,
completar la revisión repartida sin duplicar el trabajo, generar pendientes e
integrar reproducción automática y controles en Adivinanzas. Verificar entonces
cancelación al revelar/avanzar/salir, ausencia de solapamientos con nombres,
descarga completa, integridad de caché, actualización y reproducción offline.

## Comandos de comprobación

```powershell
Set-Location scripts
.venv/Scripts/python -m pytest -q
Set-Location ../backend
.venv/Scripts/python -m pytest -q
Set-Location ../frontend
npm test
npm run build
npx playwright test --config playwright.riddle.config.ts
npm run e2e
Set-Location ..
python scripts/check_build.py
git diff --check
```

La suite del piloto requiere los tres audios y `index.html` locales. Usa reproducción
real silenciada por elemento en Chromium, Firefox y WebKit; no cambia el volumen
del sistema. También simula bloqueo del navegador y rechazo tardío de reproducción.
Las pruebas automáticas no constituyen escucha humana ni validación en teléfonos
reales. Los resultados de esta ejecución se conservan en el registro de evidencia.

## Resultados ejecutados

- Pytest de scripts: 41 aprobadas; Pytest backend: 15 aprobadas; Vitest: 16 aprobadas.
- Piloto: 15 E2E aprobadas en tres navegadores; después, 3 E2E adicionales aprobadas
  abriendo el archivo HTML local con la red desactivada. No implica PWA offline.
- Regresión general inicial: 58 aprobadas, 6 fallidas por falta de URL de API en el
  build local y 2 omitidas de rendimiento en Firefox/WebKit. Las 6 del Detective
  se repitieron con una URL reservada `.invalid` y respuestas simuladas: aprobadas.
  No se presenta este resultado como una única ejecución completa de 64 aprobadas.
- Build público restaurado sin la URL de pruebas, catálogo y tipos correctos;
  `check_build.py`: 14.810.770 bytes. Aviso conocido del tooling PWA por
  `inlineDynamicImports`. La narración del piloto no está incluida en el build.
- Reanudación: cero WAV y cero revisiones nuevas. Una copia de prueba con un WAV
  deliberadamente corrupto fue rechazada, sin sobrescribirlo. `git diff --check`
  sin errores.

Registro con hashes, observaciones y consumo:
[v3-riddle-pilot.json](evidence/v3-riddle-pilot.json).

Archivos de este incremento: `docs/specs/SPEC-V3.md`, este documento,
`docs/ROADMAP.md`, el registro de evidencia, `scripts/assets/riddle_audio.py`,
`export_riddle_audio.ps1`, `riddle_audio_preview.html`,
`scripts/tests/test_riddle_audio.py`, `frontend/playwright.riddle.config.ts` y
`frontend/riddle-e2e/pilot.spec.ts`. Los cambios previos del usuario en README y
los utilitarios/datos de scraping se conservaron sin editar.

La revisión automática de herramientas rechazó iniciar el servidor de vista previa
en segundo plano con el mensaje «blocked by policy». Se entrega el HTML local,
cuya reproducción con la red desactivada se verificó en los tres navegadores.
