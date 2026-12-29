# Poke Lu — Especificación funcional y no funcional V1

Estado posterior: V1 cerrada por decisión explícita del usuario. Véase [RELEASE-V1.md](../RELEASE-V1.md) para evidencias y pendientes conservados. Esta especificación se mantiene como referencia de regresión. Versión en curso: [V2](SPEC-V2.md), con inicio y alcance completo aprobados.

Versión documental: 1.1 · 28/12/2026 · Alcance y criterios aprobados; implementación pendiente

## 1. Objetivo y alcance

Aplicación web responsive, instalable como PWA, en español, para explorar y adivinar las 151 especies de primera generación. Cuatro modos, catálogo local y juego offline una vez completada la descarga. Sin registro, perfiles, publicidad, compras, puntuación competitiva, cronómetro, audio, micrófono, distribución nativa ni multijugador. No incluye IA en ejecución ni chatbot libre. El detective permite escribir palabras clave offline. Las adivinanzas se generan previamente con Mistral. La interpretación de frases naturales mediante la API gratuita de Mistral corresponde a V2, según disponibilidad y condiciones vigentes en esa versión.

## 2. Reglas transversales

- RG01. Catálogo exacto: especies nacionales #001–#151, una entrada por especie, forma base. Tipos contemporáneos, sin simular mecánicas del juego original.
- RG02. En modos Descubre, Silueta y Adivinanzas, selección aleatoria sin repetir especie dentro de una ronda del modo; tras agotar 151, ofrecer iniciar una nueva ronda. Reiniciar explícitamente permite barajar de nuevo; cambiar de modo reinicia la ronda si no se preserva en memoria.
- RG03. El nombre de la especie no aparece visualmente ni en texto alternativo/etiquetas accesibles de la pregunta antes de revelar; después se muestra en todos los modos. No se pretende ocultarlo de quien inspeccione datos locales.
- RG04. No exigir escribir ni verificar una respuesta en Descubre, Silueta o Adivinanzas: el usuario intenta adivinar y revela libremente.
- RG05. El siguiente elemento empieza oculto, una sola pulsación revela; revelar varias veces no causa cambio de pregunta. Botón de regreso al menú siempre disponible.
- RG06. En caso de imagen o dato ausente, mostrar error controlado y permitir reintentar o volver al menú; no revelar una especie equivocada ni declarar catálogo offline completo.
- RG07. Se prefiere Official Artwork para las 151 especies, optimizado en WebP con transparencia. Las imágenes y demás assets requieren autorización verificable para la distribución prevista. Fixtures originales durante desarrollo; si el catálogo real no puede utilizarse legítimamente, el lanzamiento queda pendiente de decisión.
- RG08. No recoger datos identificativos ni solicitar información de menores. No sancionar errores.

## 3. Navegación

Identidad aprobada: Poke Lu, Kawaii pastel + minimalista infantil. Paleta lavanda #B69CEB, rosado #F5B6D3, menta #B8E8D2, amarillo #FFE39A y fondo #FFF7FC. Fredoka y Nunito, alojadas localmente con licencia verificada. Usar tarjetas redondeadas, iconos de fácil identificación, contraste suficiente y animaciones suaves. Menú inicial con cuatro tarjetas visuales y etiquetas claras. Cada modo tiene una pantalla de juego, acción principal y regreso. No se exigen pantallas de login ni configuración compleja. En móviles, interacción táctil con un dedo, sin depender de hover. Instalación PWA mediante mecanismo disponible en el navegador; la web funciona también sin instalar.

## 4. Requisitos funcionales y criterios de aceptación

| ID | Requisito | Criterios verificables |
|---|---|---|
| RF01 | Descubre | Dada una ronda iniciada, se muestra una imagen sin nombre. Al tocar imagen o Revelar, aparece nombre e imagen. Siguiente oculta el nombre y selecciona una especie no vista en esa ronda. |
| RF02 | Silueta | Se muestra la silueta negra generada a partir de la misma imagen con fondo transparente, sin nombre. Revelar restaura la imagen completa y presenta el nombre. Siguiente restablece la silueta. |
| RF03 | Adivinanzas | Elegir dificultad fácil, intermedia o difícil. Se presenta una pista original en español sin imagen ni nombre de la respuesta antes de revelar. Revelar presenta ambos. Cada especie tiene exactamente tres adivinanzas generadas con Mistral y revisadas durante desarrollo, una por nivel (453 en total); no se necesita IA durante el juego. |
| RF04 | Detective | Al iniciar hay 151 candidatos. El usuario agrega pistas mediante ocho filtros seleccionables o búsqueda escrita por palabras clave, observa la cantidad restante y puede consultar candidatos. Agregar criterios aplica filtros deterministas; retirar o deshacer revierte resultados; limpiar restablece 151. |
| RF05 | Búsqueda escrita offline | Escribir un término o expresión reconocida en español (ej.: caballo, fuego, grande) y elegir/agregar criterios del diccionario local. Sinónimos y diferencias de mayúsculas/acentos se reconocen; si el término tiene varios significados se presentan opciones para elegir. Términos desconocidos no cambian los candidatos. No hay llamadas a IA ni interpretación de frases complejas. |
| RF06 | Catálogo local | Se validan 151 entradas con IDs únicos 1–151; todas contienen nombre, imagen válida, atributos mínimos y adivinanza. Ningún modo consulta PokéAPI durante juego. |
| RF07 | Offline e instalación | Una vez descargados y verificados los recursos, recargar sin red permite entrar al menú y completar RF01–RF04. RF05 también funciona offline. Cargar primero el menú y descargar recursos progresivamente en segundo plano, con indicador de progreso; se puede jugar online antes de concluir la descarga y se confirma offline completo solo tras verificar todos los recursos. Manifest válido y opción de instalación cuando el navegador la ofrece; en iOS se puede mostrar instrucción de agregar a inicio. |
| RF08 | Navegación y errores | Se puede regresar a menú desde cada modo. Los fallos se muestran con mensaje y acción útil; no hay pantallas bloqueadas ni botones sin función. |

### Detective: reglas y ejemplos de aceptación

- Ocho filtros: color; tipo elemental; parecido animal; características físicas (alas, cuernos, cola, caparazón, forma); hábitat; evolución (sin evolución, primera, intermedia, final, relativo a las especies de la generación I); condición especial (legendario, mítico, ninguno); tamaño (pequeño, mediano, grande, gigante). Valores desconocidos no se inventan. Los atributos multivalor pueden tener sinónimos curados.
- Clasificación de tamaño inicial propuesta, ajustable durante la curación: pequeño por debajo de 1 m; mediano desde 1 hasta menos de 2 m; grande desde 2 hasta menos de 5 m; gigante desde 5 m. Usar altura registrada por la fuente en metros (puede representar longitud según especie); no inferir tamaño a partir de la imagen.
- Criterios de dimensiones distintas se combinan mediante AND. Por facilidad de uso, múltiples valores seleccionados de una misma dimensión se combinan con OR; debe indicarse en interfaz. Si no hay criterio de una dimensión, no restringe.
- Candidatos calculados siempre desde el catálogo y lista actual de pistas; historial de cambios permite deshacer la última operación, incluido retiro de filtros. No es un historial de datos personales y no requiere persistencia.
- Entrada escrita: sugerencias locales al escribir, coincidencias por palabras o expresiones completas, agregar el filtro explícitamente. Ejemplos: caballo, fuego, grande. Normalizar caso y acentos, permitir sinónimos curados; no buscar por coincidencias parciales accidentales. Eliminar/deshacer funciona igual para pistas visuales y escritas.
- Sin coincidencias: mostrar 0 y ofrecer deshacer, modificar o limpiar; no elegir falsos candidatos.
- Un candidato: permitir revelar el nombre e imagen como resultado; con varios candidatos permitir explorarlos sin declarar ganador. No revelar un candidato automáticamente como si fuera correcto.
- Ejemplo de prueba con catálogo de referencia controlado: aplicar color azul; aplicar parecido tortuga; verificar intersección con el catálogo de prueba. Deshacer devuelve conjunto azul; retirar la pista restante restablece el total.
- Ejemplo de prueba de palabras clave: escribir una palabra conocida con mayúsculas y acentos alternativos; verificar criterios idénticos al filtro visual. Escribir término inexistente: conservar filtros. Término ambiguo: elegir entre las opciones antes de aplicar.
- El criterio de aprobación de todos los modos no depende de tener una cuenta o conexión a Mistral durante el juego.

## 5. Datos mínimos

| Campo | Tipo | Regla |
|---|---|---|
| id | entero | único 1–151 |
| name | texto | nombre de la especie |
| image | ruta local | recurso autorizado y disponible |
| types | lista | tipos normalizados en español |
| colors | lista | principal y secundarios curados si disponibles |
| shape | texto o null | forma normalizada |
| habitat | texto o null | hábitat conocido |
| animals | lista | etiquetas de parecido curadas, vacía si desconocido |
| traits | lista | rasgos visuales verificados |
| heightMeters | número o null | altura normalizada desde fuente, si consta |
| size | enum o null | pequeño, mediano, grande, gigante |
| evolutionStage | enum o null | sin evolución, primera, intermedia, final dentro de Gen I |
| special | enum o null | legendario, mítico, ninguno |
| riddles | lista de objetos {difficulty, text} | exactamente tres originales, correctas, una por nivel, sin nombre explícito |

El manifiesto de catálogo incluye schemaVersion, catalogVersion y registro de procedencia/autorización asociado. Valores desconocidos no deben coincidir con filtros específicos. Las pistas curadas deben revisarse especialmente para evitar atributos ambiguos que dejen fuera especies correctas.

## 6. Requisitos no funcionales

| ID | Requisito | Verificación de aceptación |
|---|---|---|
| RNF01 | Responsive | Probar anchos 360, 390, 768 y 1280 px; sin desplazamiento horizontal ni acciones fuera de pantalla en flujos críticos. |
| RNF02 | Accesibilidad | Navegación por teclado, foco visible, botones con nombre accesible, contraste WCAG 2.1 AA como objetivo y áreas táctiles de al menos 44×44 CSS px; respetar preferencia de movimiento reducido. No implica certificación formal. |
| RNF03 | Rendimiento | Carga inicial del menú sin caché ≤3 s con conexión de referencia documentada; p95 ≤200 ms para cambio de pregunta, revelado y filtro con caché preparado. Registrar dispositivo, navegador, condiciones de red, 30 mediciones por operación local y resultados. |
| RNF04 | Tamaño | Paquete total offline ≤30 MB (sin audio), incluyendo shell, catálogo, adivinanzas, fuentes, iconos e imágenes; medir bytes de los recursos distribuidos. Si excede, optimizar o acordar excepción. |
| RNF05 | Robustez | Ausencia de errores no controlados en consola durante flujos E2E; errores de red y catálogo incompleto manejados. |
| RNF06 | Seguridad y privacidad | HTTPS en despliegue; secretos solo en servidor; validación del catálogo y entradas locales; no publicidad ni seguimiento innecesario. |
| RNF07 | Compatibilidad | Playwright Chromium, Firefox y WebKit para flujos web; verificar manualmente PWA, offline e instalación en Android Chrome e iOS Safari reales, y flujos en tablet Safari/Chrome y PC Chrome antes de declarar compatibilidad móvil completa. |
| RNF08 | Mantenibilidad | TypeScript estricto, lógica de selección y filtros desacoplada de UI, lockfiles, catálogo versionado, pruebas automatizadas y documentación de ejecución. |

Los objetivos numéricos fueron aprobados el 28/12/2026; definir los modelos concretos y el perfil de red antes de medir. La carga inicial se considera desde navegación hasta menú interactivo, no hasta completar todos los assets. Son criterios de aceptación, no resultados medidos.

## 7. Pruebas mínimas

| ID | Tipo | Escenario | Trazabilidad |
|---|---|---|---|
| CP01 | Unit | Selección sin repetición en 151 elementos; fin de ronda. | RG02, RF01–RF03 |
| CP02 | E2E | Imagen, revelar, siguiente; nombre oculto al avanzar. | RF01 |
| CP03 | E2E | Silueta, revelación y restablecimiento. | RF02 |
| CP04 | Unit/E2E | 453 adivinanzas, tres por especie y dificultad; revisar exactitud, ausencia del nombre y revelar imagen/nombre. | RF03 |
| CP05 | Unit | Filtros AND/OR, valores desconocidos, 0/1/N resultados, deduplicación. | RF04 |
| CP06 | E2E | Añadir, retirar, deshacer y limpiar pistas; comparar IDs esperados. | RF04 |
| CP07 | Unit/E2E | Palabras clave, sinónimos, normalización, ambigüedad, término desconocido y modo offline; mismos resultados que filtros visuales. | RF05 |
| CP08 | Unit | Integridad de JSON y existencia de imágenes, trazabilidad de recursos. | RF06 |
| CP09 | E2E/manual | Carga inicial y progreso de descarga, juego online antes de completarla, precarga verificada, corte de conexión y recarga offline; actualización de caché y caché incompleto. | RF07 |
| CP10 | E2E | Regreso al menú y fallos de imagen/datos controlados. | RF08 |
| CP11 | Manual/E2E | Responsive, foco, contraste, teclado, áreas táctiles, movimiento reducido. | RNF01–02 |
| CP12 | Medición | Rendimiento y tamaño real, registrar condiciones y evidencia. | RNF03–04 |
| CP13 | Backend/build | Ausencia de secretos en bundle, validación de catálogo, health y ausencia de llamadas a IA en runtime. | RNF05–06, RNF08 |
| CP14 | Manual | Instalación y offline en dispositivos reales; revisión de permisos de distribución. | RNF07, RG07 |

## 8. Incrementos propuestos

1. Base Svelte/Vite/FastAPI y catálogo validado (fixtures originales si permisos pendientes). Configurar pruebas.
2. Menú, Descubre y Silueta con selección común.
3. Generar 453 adivinanzas con Mistral, revisar y preparar JSON; desarrollar Detective con ocho filtros reversibles y palabras clave.
4. PWA, descarga progresiva verificada y manejo de actualización/offline.
5. Pruebas, mediciones, revisión de permisos y generación de imagen Docker.

## 9. Definición de terminado

- RF01–RF08 y reglas transversales aceptados; 453 adivinanzas verificadas.
- Suite aplicable aprobada: unitarias, backend y E2E; pruebas manuales y evidencias de RNF registradas.
- Catálogo de 151 validado; código y recursos no incorporan material sin autorización de distribución.
- Build reproducible; instrucciones de ejecución, offline, configuración de secretos y despliegue documentadas.
- No existen defectos bloqueantes o críticos abiertos. Cualquier excepción de alcance o umbral se documenta y se aprueba, no se da por cumplida.
- PWA no requiere red en los cuatro modos (incluida la búsqueda escrita) una vez completada la descarga; si el navegador elimina caché, el usuario recibe instrucción clara.
- El usuario valida el resultado. No se inicia automáticamente V2.

## 10. Decisiones aprobadas y pendientes de ejecución

| Decisión | Estado |
|---|---|
| Nombre y diseño | Poke Lu; Kawaii pastel + minimalista infantil. Aprobado. |
| Imagen preferida | Official Artwork, WebP transparente. Aprobado como estilo; permisos de uso aún por verificar. |
| IA en juego | Exclusivamente V2, Mistral API gratuita si está disponible. V1 sin IA en ejecución. Aprobado. |
| Detective | Ocho filtros más palabras clave offline; deshacer, eliminar y limpiar. Aprobado. |
| Adivinanzas | 453, tres dificultades, generadas con Mistral durante desarrollo y revisadas. Aprobado. |
| Rendimiento/offline | Menú ≤3 s, operaciones locales ≤200 ms p95, offline ≤30 MB, 151 especies y cuatro modos. Descarga progresiva. Aprobado. |

Pendientes de ejecución: comprobar licencias, preparar y revisar el catálogo y las 453 adivinanzas, validar vocabularios/umbrales de tamaño, concretar modelo de dispositivo y perfil de red, implementar y medir. No implica que la aplicación, los recursos o pruebas ya existan.
