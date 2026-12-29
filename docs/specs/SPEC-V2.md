# Poke Lu — Especificación V2

Estado: inicio y alcance aprobados por el usuario en esta conversación. V1 cerrada por decisión del usuario. La decisión de cierre no sustituye evidencias de medición, pruebas manuales o permisos que aún falten en el repositorio.

## Alcance aprobado

Voz para los 151 nombres, sonidos e interpretación del Detective con Mistral. Por decisión posterior del usuario, la lectura de las 453 adivinanzas pasa a V3. Se conservan los cuatro modos, catálogo local, identidad visual, ausencia de cuentas, publicidad y seguimiento. Las adivinanzas continúan disponibles como texto en V2.

## Requisitos y aceptación

| ID | Requisito | Criterio de aceptación |
|---|---|---|
| V2-RF01 | Leer nombres en español | Descubre y Silueta: revelar mediante botón o imagen reproduce el nombre si está activado el botón de altavoz «Escuchar nombres». Activo al abrir la aplicación; silenciar detiene la lectura e impide las siguientes, conservando una preferencia compartida entre ambos modos y al volver al menú durante la sesión. Icono distinto para activado/desactivado y `aria-pressed`, accesible por teclado. Adivinanzas y Detective mantienen escucha manual tras revelar. Nunca pronunciar el nombre oculto ni leer adivinanzas en V2. Detener al avanzar o salir. Audios guardados localmente, sujetos a permisos de distribución; mientras tanto, vista previa privada con archivos y versión pública con voces locales. Fallos de audio o falta de voz no bloquean el juego textual. |
| V2-RF02 | Pronunciación y reconocimiento de voz | Activación explícita del micrófono, explicación del procesamiento y permiso antes de capturar. Mostrar transcripción editable y confirmarla antes de usarla. Denegación, silencio, cancelación y falta de soporte no bloquean el juego. No guardar audio ni transcripciones. Proveedor, tratamiento remoto y condiciones de privacidad pendientes de decisión antes de implementar captura. |
| V2-RF03 | Sonidos autorizados | Efectos originales o con permiso documentado; control para silenciar, sin música ni sonidos extraídos de juegos. El juego funciona sin audio. Selección y producción de recursos pendientes. |
| V2-RF04 | Interpretar frases del Detective con Mistral | FastAPI recibe texto limitado y devuelve únicamente propuestas de filtros del vocabulario permitido. Validar entrada y salida; mostrar propuestas para confirmar antes de aplicarlas. Las especies y candidatos siempre los determina el motor local AND/OR. Clave exclusivamente en servidor. |
| V2-RF05 | Alternativa local | Sin red, cuota, proveedor o configuración: mantener palabras clave y filtros V1; informar del fallo sin alterar pistas. Cancelación y errores no aplican filtros. |

| ID | Restricción | Verificación |
|---|---|---|
| V2-RNF01 | Privacidad | Sin almacenamiento de audio, frases libres o datos personales de menores en aplicación o logs. Revisar retención y tratamiento del proveedor antes de habilitar tráfico real. |
| V2-RNF02 | Offline | Los cuatro modos base siguen funcionando offline. Vista previa con audios guardados: verificar y cachear los 151 archivos. Versión pública con voces locales mientras los permisos de los archivos sigan pendientes; no prometer disponibilidad de voz en todos los dispositivos. |
| V2-RNF03 | Seguridad | Validar filtros frente al vocabulario, límites de texto y peticiones, timeout y errores controlados. Definir protección del endpoint público antes de desplegarlo; CORS no sustituye controles de abuso. |
| V2-RNF04 | Accesibilidad | Controles de al menos 44 px, teclado, foco y estado accesible. Audio opcional, sin depender exclusivamente del sonido. |

## Incrementos y pruebas

1. V2-CP01 / RF01: lectura local opcional, cancelación, ausencia de revelado por audio, voces tardías, ausencia de API y errores. Unitarias y E2E con servicio simulado; audición y pronunciación en dispositivos reales pendientes.
2. V2-CP02 / RF02: decidir proveedor y privacidad; probar permisos, edición, confirmación y cancelación.
3. V2-CP03 / RF03: incorporar efectos autorizados y comprobar silencio y funcionamiento offline.
4. V2-CP04 / RF04–05: verificar condiciones actuales de Mistral, contrato FastAPI, validación de respuestas, confirmación, abuso y alternativa local. Probar con respuestas simuladas antes de llamadas reales.
5. Regresión V1, mediciones, móviles reales y aceptación humana de V2.

## Decisiones técnicas del primer incremento

Lectura mediante Web Speech API, exclusivamente voces españolas con `localService: true`, sin dependencias nuevas ni servicios externos. Reutilizar textos existentes. La lista de voces puede llegar posteriormente mediante `voiceschanged`. La voz local no garantiza pronunciación correcta de los nombres: requiere escucha manual.

Referencias: [SpeechSynthesis](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesis), [localService](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesisVoice/localService).

La arquitectura V1 se conserva como referencia histórica. Esta especificación autoriza las extensiones indicadas para V2; no autoriza versiones posteriores ni da por aprobadas decisiones pendientes de proveedor, publicación o tratamiento de voz.

## Evidencia del primer incremento

Este apartado conserva los resultados de la implementación inicial, que incluía lectura de pistas. La revisión de alcance posterior retira ese botón de V2; las verificaciones de dicha revisión se registran al final.

Implementación inicial de V2-RF01 en Descubre, Silueta y Adivinanzas: `frontend/src/lib/speech.ts`, `frontend/src/ReadAloud.svelte` y `frontend/src/Round.svelte`. Pruebas nuevas en `frontend/tests/speech.test.ts` y `frontend/e2e/speech.spec.ts`. Lectura en Detective pendiente. Sin dependencias nuevas ni modificación del catálogo o las adivinanzas.

Comandos ejecutados desde sus respectivos directorios y resultados reales:

- Frontend: `npm test`: 11 aprobadas.
- Frontend: `npm run build`: catálogo, 151 imágenes y 453 adivinanzas validados; svelte-check sin errores ni avisos; build correcto. Aviso de deprecación `inlineDynamicImports` del tooling PWA.
- Frontend: `npm run e2e`: 37 aprobadas y 2 omitidas (rendimiento en Firefox y WebKit). Incluye regresión offline y caché, y lectura con servicio simulado en los tres navegadores.
- Backend: `.venv/Scripts/python -m pytest -q`: 2 aprobadas.
- Scripts: `.venv/Scripts/python -m pytest -q`: 22 aprobadas, incluyendo pruebas locales preexistentes de scraping ajenas a este incremento.
- Raíz: `python scripts/check_build.py`: distribución validada, 3.983.441 bytes.
- Raíz: `git diff --check`: sin errores de espacios; avisos locales LF/CRLF.

No se han realizado llamadas a Mistral, grabaciones, pruebas auditivas o validación en dispositivos reales. Sin publicación en este incremento. V2-RF02–05 permanecen pendientes; V2-RF01 requiere completar Detective y revisión auditiva para aceptarse íntegramente.

## Revisión de alcance: audio de nombres

El usuario limita por ahora la lectura a los 151 nombres y aplaza la lectura de adivinanzas a V3. Se retira el botón de lectura de pistas y se adapta V2-CP01 para verificar que no está disponible y que solo se pronuncia la respuesta revelada. No se altera el contenido de las 453 pistas.

Propuesta de preparación: generar una vez 151 archivos y servirlos localmente con la PWA. El catálogo actual suma 1.103 caracteres de nombres, sin instrucciones ni repeticiones. ElevenLabs se ha evaluado como opción; no se ha aprobado ni ejecutado un lote, contratado un plan o integrado el proveedor. La implementación actual sigue usando la voz local del dispositivo hasta completar esa decisión y revisar muestras y permisos.

Validación tras retirar la lectura de pistas: `npm test` (11 aprobadas), `npm run build` (catálogo y tipos correctos, build PWA correcto; mismo aviso de deprecación), `npx playwright test e2e/speech.spec.ts` (6 aprobadas en Chromium, Firefox y WebKit). No se repitió la suite E2E completa ni Pytest para este cambio de alcance.

Alternativa solicitada por el usuario: exportar audio con voces instaladas de Windows usando `System.Speech.Synthesis.SpeechSynthesizer.SetOutputToWaveFile`. Inventario local comprobado: Sabina y Raúl (es-MX), Helena, Laura y Pablo (es-ES), entre otras variantes. Todavía sin muestra, exportación ni validación de permisos de distribución del audio. No requiere llamadas a modelos ni pago por caracteres a un proveedor externo. Referencia: [Microsoft Learn](https://learn.microsoft.com/en-us/dotnet/api/system.speech.synthesis.speechsynthesizer.setoutputtowavefile).

## Incremento: nombres guardados con la voz de Windows

El usuario autorizó la exportación y eligió más ChatGPT/Codex, sin intervención de Mistral. Se generó primero una muestra de tres archivos y después los 151 con Microsoft Sabina Desktop (es-MX). Validación automática completa correcta: 10.716.112 bytes y 242,84 segundos. Reanudar el lote produjo cero archivos nuevos.

La vista previa local usa los WAV e incluye lectura de un único candidato revelado en Detective. Caché progresiva verificada y soporte de rangos de audio offline. Los archivos permanecen fuera de Git y del build público; revisión humana de pronunciación y permiso documental de distribución pendientes. Comandos, archivos y criterios en [AUDIO.md](../AUDIO.md). No se modifica el catálogo ni las adivinanzas.

Resultados: 12 pruebas unitarias frontend, 24 Pytest de scripts y 2 de backend aprobadas; build público y de voces correctos. E2E de regresión: 37 aprobadas y 2 omitidas. Tras el ajuste del reproductor, E2E de lectura: 6 aprobadas; E2E de archivos guardados: 6 aprobadas en los tres navegadores. Paquete local: 14.716.959 bytes. No se declara aceptación auditiva ni compatibilidad móvil real; V2-RF01 sigue pendiente de esas comprobaciones y de permisos para publicación.

## Ajuste aprobado: altavoz en Descubre

Por petición del usuario, Descubre lee el nombre al revelar, con un botón de icono de altavoz activado/desactivado que sustituye a los controles de lectura manual de ese modo. La preferencia se conserva en memoria de App durante la sesión; no se almacena historial. Al silenciar, avanzar o salir se cancela la lectura. Activar el altavoz con una respuesta ya revelada permite escuchar ese nombre; activarlo mientras está oculta no lo pronuncia. Se conserva la escucha manual en los demás modos y la lectura de pistas sigue fuera de V2.

Validación del ajuste: 12 unitarias, build público y local correctos; E2E general 40 aprobadas y 2 omitidas; E2E de archivos guardados 6 aprobadas en Chromium, Firefox y WebKit. Detalles en AUDIO.md. Sin regeneración de recursos o pruebas manuales en móviles reales.

## Ajuste aprobado: Silueta y despliegue del incremento

El usuario solicita el mismo altavoz y lectura al revelar en Silueta, push a GitHub, frontend en GitHub Pages y backend local. Descubre y Silueta comparten la preferencia de sonido durante la sesión. Se conserva la lectura manual de los otros modos. La entrega pública usa las voces locales del dispositivo; la vista previa con WAV sigue siendo local por los permisos pendientes. Esto entrega un incremento de V2-RF01, no declara completados micrófono, efectos o Detective con Mistral.

Verificación antes del push: Vitest 12 aprobadas; Pytest backend 2 y scripts 24 aprobadas; Playwright general 43 aprobadas y 2 omitidas; Playwright de archivos de voz 6 aprobadas en los tres navegadores. Builds público y local correctos con validación de catálogo y tipos. Paquetes: 3.986.301 y 14.718.523 bytes, respectivamente. Backend arrancado en localhost:8001; `/health` devuelve `{"status":"ok"}` y `/docs` HTTP 200. Despliegue web mediante el workflow existente de push a main; verificar el resultado de Actions y el bundle servido antes de declarar publicación completada. No se ha realizado validación auditiva o móvil real adicional.
