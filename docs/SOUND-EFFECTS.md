# Efectos de sonido — V2-RF03 / V2-CP03

El usuario solicita efectos con un botón de audio para activar y desactivar, y elige más ChatGPT/Codex para este lote de dos efectos. Codex prepara las descripciones y la integración; Sound genera ambos archivos. Mistral no interviene. Sin estimación de coste o ahorro de tokens.

## Comportamiento

El botón global «Efectos de sonido» muestra un altavoz con ondas o aspa, etiqueta visible «Efectos» y estado `aria-pressed`. Está disponible en el menú y en todos los modos, activo inicialmente. La elección se conserva en memoria durante la sesión; no se guarda historial. Silenciar detiene el efecto actual y evita los siguientes, sin afectar a la lectura de nombres.

Toque: navegar, elegir dificultad, siguiente, filtros y otras acciones de botones. Revelado: mostrar respuesta, tocar la imagen para revelar o consultar candidatos en Detective. Cambiar el propio control de efectos no produce sonido. La reproducción es breve, a volumen de elemento 0,18, sin modificar el volumen del sistema; no hay reproducción antes de una acción. Un fallo avisa y deja continuar; la cancelación no causa avisos tardíos.

## Recursos y procedencia

Sound generó dos clips originales solicitados como efectos no musicales, sin voces, sin melodías ni referencias a juegos existentes: burbuja suave de toque (0,4 s) y soplo/papel de revelado (0,8 s). Se conservaron los WAV originales y sus continuaciones en `scripts/tmp/sound-originals/`, fuera de Git. Los WAV distribuidos se convirtieron a mono PCM16 de 24 kHz, manteniendo la duración. Exportaciones MP3 para escucha en `scripts/tmp/sound-exports/`.

`frontend/public/art/effects/manifest.json` registra procedencia, hashes, duraciones y aprobación de prueba del MVP. No contiene IDs de tareas, enlaces firmados ni continuaciones. Se comprobaron decodificación, duración, niveles y ausencia de silencio digital. La sesión no permite escuchar audio: `auditoryReview` permanece en `false`; la revisión auditiva humana está pendiente. No se afirma verificación de timbre o contenido por escucha.

El build valida ambos archivos antes de compilar. El Service Worker los descarga progresivamente y verifica su integridad junto al resto de recursos. No se necesita Sound ni otro proveedor durante el juego, online u offline.

## Detective: entrada aprobada solo mediante teclado

El usuario sustituye la propuesta de micrófono por entrada exclusiva con teclado físico o virtual. El flujo aprobado de V2-RF02/RF04 es: escribir y corregir una frase, enviarla explícitamente, recibir propuestas de filtros de Mistral y confirmarlas antes de aplicarlas con el motor local. Cancelar o un fallo conserva los filtros. No hay captura, dictado, reconocimiento de voz ni permisos de micrófono. La interpretación con Mistral sigue pendiente; este documento no afirma que ya esté implementada.

Ejemplo de frase escrita: «Es azul y parece una tortuga» puede proponer color azul y parecido tortuga. Mistral no decide la especie ni cambia filtros sin confirmación. No se envía texto mientras se escribe ni se registran frases libres en logs. La búsqueda local actual por palabras clave continúa disponible sin red. Nombres y efectos mantienen sus propios controles de audio de salida.

## Verificación del incremento

- `npm test`: 14 aprobadas.
- Pytest de scripts: 28 aprobadas; backend: 2 aprobadas. Tras ampliar la comprobación de silencio se repitió `tests/test_effects.py`: 1 aprobada.
- `npm run build`: catálogo, voces y efectos validados; tipos sin errores y build correcto. Sigue el aviso preexistente de deprecación de `inlineDynamicImports` del tooling PWA.
- `npm run e2e`: ejecución final con 58 aprobadas y 2 omitidas, incluyendo nueve escenarios de efectos entre Chromium, Firefox y WebKit. Se prueba el mismo URL cacheado que usa el reproductor; la comprobación inicial con un blob no era compatible con WebKit y se sustituyó por el recurso real, sin cambiar el audio.
- `python scripts/check_build.py`: distribución de 14.803.699 bytes, por debajo de 30 MB; efectos y 151 nombres incluidos en la caché verificada.
- Validación de duración y niveles de ambos WAV; MP3 decodificables de 0,456 y 0,864 s, incluyendo padding del codificador.
- `git diff --check`: sin errores de espacios; avisos de normalización LF/CRLF locales.

Archivos principales: App.svelte (control global y eventos), Round.svelte y Detective.svelte (revelado), lib/effects.ts (reproducción y cancelación), dos WAV y manifiesto bajo public/art/effects, validación Python, pruebas unitarias y E2E y créditos. No se implementó micrófono, no hubo llamadas a Mistral ni cambios de backend. Revisión auditiva y pruebas en móviles reales pendientes.
