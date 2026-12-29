# Poke Lu — Especificación V2

Estado vigente: V2 cerrada como MVP por decisión explícita del usuario, con backend local y túnel HTTPS restablecido y publicación en Pages verificada. La precisión del Detective se aplaza a V3; no se presenta como resuelta. Véase [RELEASE-V2.md](../RELEASE-V2.md). Inicio y alcance aprobados por el usuario en esta conversación. V1 cerrada por decisión del usuario. La decisión de cierre no sustituye evidencias de medición, pruebas manuales o permisos que aún falten en el repositorio.

Decisión posterior vigente: MVP con assets de prueba. El responsable autoriza la publicación provisional de los 151 WAV de Sabina también en GitHub Pages, conforme a AGENTS.md. La aprobación se registra como `mvpUseApproved` y su referencia, manteniendo los permisos definitivos pendientes. Las secciones de evidencias anteriores conservan el estado histórico de cada incremento.

## Alcance aprobado

Voz para los 151 nombres, sonidos e interpretación del Detective con Mistral. Por decisión posterior del usuario, la lectura de las 453 adivinanzas pasa a V3. Se conservan los cuatro modos, catálogo local, identidad visual, ausencia de cuentas, publicidad y seguimiento. Las adivinanzas continúan disponibles como texto en V2.

Entrada vigente del Detective: solo frases escritas con teclado físico o virtual, por decisión explícita posterior del usuario. Micrófono, dictado y reconocimiento de voz quedan fuera de V2 y no se asignan automáticamente a otra versión. El audio de nombres y efectos es de salida y mantiene su alcance aprobado.

Flujo vigente aprobado posteriormente: el usuario escribe y pulsa Interpretar; Mistral usa su conocimiento de primera generación y recibe pistas y restricciones compactas de nombres permitidos o excluidos, sin enviar las 151 fichas; el catálogo JSON local valida la propuesta. Modelo aprobado: ministral-8b-2512. No se crea una base de datos nueva. Si falla, «No, prueba otro» excluye esa propuesta para el siguiente intento y se pueden añadir pistas. «Sí, ese es» confirma el resultado y muestra una animación original de éxito, respetando movimiento reducido. Los filtros manuales siguen siendo deterministas y no se modifican por una propuesta. La propuesta nunca se presenta como certeza sin confirmación del usuario.

Registro histórico del ajuste inicial a teclado: actualizados AGENTS.md, PRODUCT.md, ARCHITECTURE.md, ROADMAP.md, README, SOUND-EFFECTS.md y los criterios V2-RF02/RF04/CP02. Verificación local de ausencia de APIs de captura/reconocimiento en frontend/src y backend/app, y `git diff --check` sin errores de espacios. Ese ajuste fue exclusivamente documental; la implementación posterior se registra al final.

## Requisitos y aceptación

| ID | Requisito | Criterio de aceptación |
|---|---|---|
| V2-RF01 | Leer nombres en español | Descubre y Silueta: revelar mediante botón o imagen reproduce el nombre si está activado el botón de altavoz «Escuchar nombres». Activo al abrir la aplicación; silenciar detiene la lectura e impide las siguientes, conservando una preferencia compartida entre ambos modos y al volver al menú durante la sesión. Icono distinto para activado/desactivado y `aria-pressed`, accesible por teclado. Adivinanzas y Detective mantienen escucha manual tras revelar. Nunca pronunciar el nombre oculto ni leer adivinanzas en V2. Detener al avanzar o salir. Pages y la vista previa reproducen los mismos 151 WAV de Sabina, con aprobación provisional de assets de prueba del MVP. Fallos de audio no bloquean el juego textual. |
| V2-RF02 | Entrada de frases por teclado | Campo de texto accesible para escribir y corregir una frase en español con teclado físico o virtual. Acción explícita para solicitar interpretación; no enviar texto al escribir ni aplicar pistas automáticamente. Permitir cancelar y conservar filtros actuales. Sin micrófono, permisos de audio, dictado o reconocimiento de voz. La búsqueda local por palabras clave continúa disponible offline. |
| V2-RF03 | Sonidos autorizados | Dos efectos originales locales: toque en acciones y revelado al mostrar respuestas o candidatos. Botón global de altavoz «Efectos de sonido», visible desde menú y modos, activado inicialmente, con `aria-pressed` y acceso por teclado. Silenciar detiene el efecto activo e impide los siguientes; preferencia compartida durante la sesión e independiente del altavoz de nombres. Sin música ni sonidos extraídos de juegos. Fallos de audio no bloquean el juego; ambos efectos se incluyen en la descarga offline. |
| V2-RF04 | Proponer un Pokémon con las pistas escritas y Mistral | FastAPI recibe solo pistas enviadas explícitamente y candidatos derivados del catálogo/filtros locales. Mistral recibe las pistas y la lista más corta entre nombres permitidos y excluidos (como máximo 75 nombres), sin fichas del catálogo y propone un ID permitido o pide otra pista. Validar ID, pertenencia al catálogo y candidatos, exclusión de rechazados y texto de respuesta; nunca inventar especies ni presentar porcentajes de probabilidad sin medición. «No, prueba otro» permite continuar y añadir pistas. «Sí, ese es» confirma y activa una animación de éxito con alternativa de movimiento reducido. No cambiar filtros manuales. Clave exclusivamente en servidor; sin frases libres ni claves en logs. |
| V2-RF05 | Alternativa local | Sin red, cuota, proveedor o configuración: mantener palabras clave y filtros V1; informar del fallo sin alterar pistas. Cancelación y errores no aplican filtros. |

| ID | Restricción | Verificación |
|---|---|---|
| V2-RNF01 | Privacidad | Sin almacenamiento de audio, frases libres o datos personales de menores en aplicación o logs. Revisar retención y tratamiento del proveedor antes de habilitar tráfico real. |
| V2-RNF02 | Offline | Los cuatro modos base siguen funcionando offline. El paquete público y la vista previa incluyen los 151 WAV; verificar descarga completa y caché antes de confirmar offline. La voz no depende de voces instaladas ni proveedores externos durante el juego. |
| V2-RNF03 | Seguridad | Validar filtros frente al vocabulario, límites de texto y peticiones, timeout y errores controlados. Definir protección del endpoint público antes de desplegarlo; CORS no sustituye controles de abuso. |
| V2-RNF04 | Accesibilidad | Controles de al menos 44 px, teclado, foco y estado accesible. Audio opcional, sin depender exclusivamente del sonido. |

## Incrementos y pruebas

1. V2-CP01 / RF01: lectura local opcional, cancelación, ausencia de revelado por audio, voces tardías, ausencia de API y errores. Unitarias y E2E con servicio simulado; audición y pronunciación en dispositivos reales pendientes.
2. V2-CP02 / RF02: probar escritura con teclado físico/virtual, edición, envío explícito, cancelación, ausencia de solicitudes durante la escritura y conservación de filtros. Verificar ausencia de captura o permisos de micrófono.
3. V2-CP03 / RF03: incorporar efectos autorizados y comprobar silencio y funcionamiento offline.
4. V2-CP04 / RF04–05: verificar condiciones actuales de Mistral, contrato FastAPI, validación de respuestas, confirmación, abuso y alternativa local. Probar con respuestas simuladas antes de llamadas reales.
5. Regresión V1, mediciones, móviles reales y aceptación humana de V2.

## Decisiones técnicas del primer incremento

Lectura mediante Web Speech API, exclusivamente voces españolas con `localService: true`, sin dependencias nuevas ni servicios externos. Reutilizar textos existentes. La lista de voces puede llegar posteriormente mediante `voiceschanged`. La voz local no garantiza pronunciación correcta de los nombres: requiere escucha manual.

Referencias: [SpeechSynthesis](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesis), [localService](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesisVoice/localService).

La arquitectura V1 se conserva como referencia histórica. Esta especificación autoriza las extensiones indicadas para V2; no autoriza versiones posteriores ni da por aprobadas decisiones pendientes de proveedor, publicación o tratamiento de voz.

La exclusión posterior del reconocimiento de voz sustituye las propuestas históricas de captura que puedan aparecer en los registros de incrementos. La configuración de Mistral para interpretar texto sigue pendiente de implementación y verificación.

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

## Solicitud: la misma voz Sabina en GitHub Pages

El usuario solicita reproducir también en Pages los 151 WAV ya generados, sin depender de la voz instalada en cada dispositivo. V2-RF01/RNF02/CP01: importar los archivos existentes sin regeneración, comprobar identidad e integridad, incluirlos en el paquete y verificar descarga progresiva y reproducción offline. Se conserva el altavoz compartido de Descubre y Silueta.

Preparación técnica: `scripts/assets/import_name_audio.py` valida el catálogo completo y la autorización antes de copiar a `frontend/src/assets/names/`. El build detecta esa colección, verifica los hashes y publica archivos y manifiesto bajo `art/names/`; deja de usar síntesis del dispositivo cuando dispone de la colección. Las validaciones previas y del paquete exigen `distributionAuthorized: true` y una `permissionReference` no vacía. No se actualizan esos campos por el mero pedido de publicación.

El manifiesto real sigue con autorización pendiente y referencia vacía. La publicación de los WAV permanece pendiente de documentar la licencia o autorización aplicable, según AGENTS.md. No se han generado nuevos audios, modificado los existentes, usado Mistral ni publicado esta preparación.

Verificación: 12 unitarias frontend, 26 Pytest de scripts y 2 de backend aprobadas; builds normal y privado correctos; E2E general 43 aprobadas y 2 omitidas, E2E de WAV 6 aprobadas. Importación real rechazada sin efectos por falta de autorización. Ver detalles y límites en AUDIO.md. No se marca cumplida la distribución pública de Sabina.

## Decisión posterior: assets de prueba del MVP

El responsable modifica AGENTS.md para declarar el proyecto MVP y los assets de prueba, aprobando su publicación provisional. Se registra `mvpUseApproved: true` y una referencia a esa decisión, conservando pendientes los permisos definitivos. No se presenta esa aprobación como licencia del proveedor. El importador, Vite y la validación de distribución reconocen la autorización documentada o la aprobación provisional del MVP.

Se importan los 151 WAV originales sin alterar bytes ni regenerar contenido. El build público incluye los mismos audios de Sabina que la vista previa y no necesita voces instaladas para leer los nombres. Evidencias: 12 unitarias, 27 Pytest de scripts y 2 de backend aprobadas; build correcto; 49 E2E aprobadas y 2 omitidas, incluida reproducción real de WAV offline en los tres navegadores. Paquete de 14.742.258 bytes. Esta entrega de V2-RF01/RNF02/CP01 conserva como pendientes la revisión auditiva completa, los dispositivos móviles reales y los permisos definitivos; no declara terminada toda V2.

## Incremento: efectos con altavoz global

V2-RF03/V2-CP03: se generan dos efectos originales con Sound y se guardan como archivos locales de toque y revelado. El usuario elige más ChatGPT/Codex para el lote, sin Mistral. Control global visible «Efectos», activo inicialmente, accesible por teclado y `aria-pressed`, con iconos de altavoz activado/silenciado. Preferencia compartida entre modos durante la sesión e independiente de la lectura de nombres. Silenciar detiene la reproducción; un fallo no bloquea el juego.

Verificación: 14 unitarias, 28 Pytest de scripts y 2 de backend aprobadas; build correcto; E2E final 58 aprobadas y 2 omitidas, con reproducción offline de efectos en Chromium, Firefox y WebKit. Paquete total de 14.803.699 bytes. Procedencia, límites y archivos en [SOUND-EFFECTS.md](../SOUND-EFFECTS.md). La revisión auditiva humana y los móviles reales siguen pendientes. El micrófono solo se explicó: V2-RF02 y V2-RF04 no se implementan en este incremento.


## Incremento: Detective por texto con propuestas e intentos

V2-RF02/RF04/RF05, RNF01/RNF03/RNF04 y CP02/CP04: `GuessDetective.svelte` y `lib/guess.ts` añaden envío explícito, pistas acumuladas, cancelación, rechazo de propuestas y confirmación animada con movimiento reducido. `backend/app/detective.py` y `main.py` validan contrato, IDs, errores, tamaño, timeout y presupuesto global. No hay micrófono ni dependencias nuevas. `scripts/run_backend.py` carga la clave ignorada exclusivamente para el servidor. Configuración pública de Pages mediante variable de repositorio, sin secretos en frontend. Detalles y límites en [DETECTIVE.md](../DETECTIVE.md).

Verificación automática: `npm test`, 16 aprobadas; backend `.venv/Scripts/python -m pytest -q`, 15 aprobadas; scripts, mismo comando, 28 aprobadas (incluye pruebas locales preexistentes de scraping, que no forman parte de esta entrega). Build público: catálogo y recursos validados, svelte-check y TypeScript sin errores ni avisos; persiste aviso de deprecación del tooling PWA. E2E completo: 64 aprobadas y 2 omitidas (rendimiento Firefox/WebKit), incluida regresión offline en los tres navegadores.

La primera ejecución E2E detectó que el service worker podía eludir la interceptación de Playwright: algunas peticiones llegaron al proveedor real. Se corrigió bloqueando el worker solo en las pruebas de contrato y abortando por defecto las llamadas no simuladas. La regresión offline conserva su worker real. No se dispone de una medición completa del consumo de Mistral de esos intentos, ni se afirma ahorro porcentual. La llamada sintética inicial respondió HTTP 200 y propuso Lapras a «Es azul y parece una tortuga»: evidencia de funcionamiento del contrato, no de exactitud. También se observaron explicaciones inexactas; siguen siendo propuestas sujetas a confirmación, sin garantía factual.

Túnel HTTPS temporal aprobado desde esta PC, sin plan contratado; CORS público verificado con el origen de Pages. No se marca cerrada V2: siguen pendientes aceptación humana, móviles reales, precisión de propuestas y revisión de preferencias de tratamiento del proveedor antes de uso con datos reales. No introducir datos personales en las pistas de prueba.


Refinamiento tras prueba pública: el modelo confundió también números de Pokédex. Ahora devuelve un nombre canónico y el servidor lo resuelve con un índice local de 151 pares ID/nombre derivado del catálogo fuente y comprobado por Pytest. Sin filtros ni rechazos el prompt contiene solo las pistas; después usa la restricción más corta (nombres permitidos o excluidos, nunca el catálogo completo). Las pruebas adicionales verifican el índice, las especies inexistentes y el contexto compacto. Las pruebas reales también confundieron especies con pistas claras, por lo que la hipótesis de conocimiento suficiente del modelo no se considera validada. Mantener revisión de precisión pendiente; no presentar el flujo como identificación garantizada.


## Simplificación solicitada del MVP

Se conserva V2-RF02/RF04/RF05 y CP02/CP04: escribir, proponer, rechazar/añadir pistas y confirmar con animación. Se elimina la explicación generada: Mistral devuelve solo el nombre y la API solo el ID validado. Prompt más corto y máximo de salida reducido de 180 a 60 tokens (límite, no consumo medido). La interfaz usa una única operación para interpretar y reintentar; el timeout se concentra en la petición HTTP, sin temporizador manual en el componente. Se conserva cancelación, validación, privacidad, límites básicos, filtros y modo offline. El cambio reduce complejidad; no demuestra mayor precisión del modelo.

Archivos: `frontend/src/GuessDetective.svelte`, `frontend/src/lib/guess.ts`, `backend/app/detective.py`, sus pruebas y `docs/DETECTIVE.md`. Verificación: 16 unitarias frontend y 15 Pytest backend aprobadas; build público con catálogo y recursos validados, sin errores ni avisos de tipos; 9 E2E aprobadas (flujo de Detective y regresión offline en Chromium, Firefox y WebKit). Se conserva el aviso de deprecación del tooling PWA. No se realizaron llamadas reales a Mistral en este ajuste ni se cambió de modelo.


## Decisión final de cierre del MVP

El usuario autoriza cerrar V2 al restablecer el túnel HTTPS y publicar Pages con el backend local. Traslada expresamente a V3 la mejora y verificación de precisión del Detective. Este ajuste sustituye la precisión como bloqueo de cierre de V2, pero no convierte las propuestas en aciertos garantizados ni autoriza iniciar V3.

Se mantienen los audios Sabina, sus controles, efectos, entrada por teclado, propuestas con rechazo y confirmación animada, filtros y alternativa offline. No se añaden funciones ni se cambia de modelo. El cierre del responsable no equivale a comprobar móviles reales, pronunciación completa, preferencias de tratamiento del proveedor o permisos definitivos de los assets de prueba. Las evidencias históricas conservan sus límites. Despliegue y verificación del cierre en [RELEASE-V2.md](../RELEASE-V2.md).
