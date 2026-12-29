# Efectos de sonido — V2-RF03 / V2-CP03

El usuario solicita efectos con un botón de audio para activar y desactivar, y elige más ChatGPT/Codex para este lote de dos efectos. Codex prepara las descripciones y la integración; Sound genera ambos archivos. Mistral no interviene. Sin estimación de coste o ahorro de tokens.

## Comportamiento

El botón global «Efectos de sonido» muestra un altavoz con ondas o aspa, etiqueta visible «Efectos» y estado `aria-pressed`. Está disponible en el menú y en todos los modos, activo inicialmente. La elección se conserva en memoria durante la sesión; no se guarda historial. Silenciar detiene el efecto actual y evita los siguientes, sin afectar a la lectura de nombres.

Toque: navegar, elegir dificultad, siguiente, filtros y otras acciones de botones. Revelado: mostrar respuesta, tocar la imagen para revelar o consultar candidatos en Detective. Cambiar el propio control de efectos no produce sonido. La reproducción es breve, a volumen de elemento 0,18, sin modificar el volumen del sistema; no hay reproducción antes de una acción. Un fallo avisa y deja continuar; la cancelación no causa avisos tardíos.

## Recursos y procedencia

Sound generó dos clips originales solicitados como efectos no musicales, sin voces, sin melodías ni referencias a juegos existentes: burbuja suave de toque (0,4 s) y soplo/papel de revelado (0,8 s). Se conservaron los WAV originales y sus continuaciones en `scripts/tmp/sound-originals/`, fuera de Git. Los WAV distribuidos se convirtieron a mono PCM16 de 24 kHz, manteniendo la duración. Exportaciones MP3 para escucha en `scripts/tmp/sound-exports/`.

`frontend/public/art/effects/manifest.json` registra procedencia, hashes, duraciones y aprobación de prueba del MVP. No contiene IDs de tareas, enlaces firmados ni continuaciones. Se comprobaron decodificación, duración, niveles y ausencia de silencio digital. La sesión no permite escuchar audio: `auditoryReview` permanece en `false`; la revisión auditiva humana está pendiente. No se afirma verificación de timbre o contenido por escucha.

El build valida ambos archivos antes de compilar. El Service Worker los descarga progresivamente y verifica su integridad junto al resto de recursos. No se necesita Sound ni otro proveedor durante el juego, online u offline.

## Micrófono: explicación del flujo previsto

No se implementa captura en este incremento. El flujo de V2-RF02 sería: pulsar micrófono, explicar el procesamiento y pedir permiso; reconocer una frase; mostrar una transcripción editable; confirmar el texto; enviar a Mistral solamente el texto confirmado para proponer filtros del vocabulario; revisar y confirmar esas pistas antes de aplicarlas con el motor local. Silencio, denegación, cancelación o fallos conservan la entrada escrita. La app no guardaría grabaciones ni transcripciones en logs.

Ejemplo de intención: «Es azul y parece una tortuga» puede proponer color azul y parecido tortuga. Mistral no decide la especie ni cambia filtros sin confirmación. Debe elegirse y revisar el proveedor antes de habilitar captura real: [SpeechRecognition](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition) tiene compatibilidad limitada y algunos navegadores procesan audio en un servicio remoto. El reconocimiento local depende del soporte y de los paquetes de idioma disponibles. La ausencia de almacenamiento en la app no garantiza las condiciones de retención de un proveedor externo.

## Verificación del incremento

- `npm test`: 14 aprobadas.
- Pytest de scripts: 28 aprobadas; backend: 2 aprobadas. Tras ampliar la comprobación de silencio se repitió `tests/test_effects.py`: 1 aprobada.
- `npm run build`: catálogo, voces y efectos validados; tipos sin errores y build correcto. Sigue el aviso preexistente de deprecación de `inlineDynamicImports` del tooling PWA.
- `npm run e2e`: ejecución final con 58 aprobadas y 2 omitidas, incluyendo nueve escenarios de efectos entre Chromium, Firefox y WebKit. Se prueba el mismo URL cacheado que usa el reproductor; la comprobación inicial con un blob no era compatible con WebKit y se sustituyó por el recurso real, sin cambiar el audio.
- `python scripts/check_build.py`: distribución de 14.803.699 bytes, por debajo de 30 MB; efectos y 151 nombres incluidos en la caché verificada.
- Validación de duración y niveles de ambos WAV; MP3 decodificables de 0,456 y 0,864 s, incluyendo padding del codificador.
- `git diff --check`: sin errores de espacios; avisos de normalización LF/CRLF locales.

Archivos principales: App.svelte (control global y eventos), Round.svelte y Detective.svelte (revelado), lib/effects.ts (reproducción y cancelación), dos WAV y manifiesto bajo public/art/effects, validación Python, pruebas unitarias y E2E y créditos. No se implementó micrófono, no hubo llamadas a Mistral ni cambios de backend. Revisión auditiva y pruebas en móviles reales pendientes.
