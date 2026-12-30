# Publicación del incremento de narración V3

El 30/12/2026 el responsable solicita «Publícalos», autorizando subir el incremento
de narración a GitHub y publicarlo mediante el workflow existente de Pages.
Alcance: 453 MP3 de Sabina, lectura automática de pistas a 1,25×, silencio,
repetición/detención y funcionamiento offline. V3-RF01–03, V3-RNF01–02 y
V3-CP01–03. No cierra V3 ni modifica la precisión del Detective.

La aprobación provisional del MVP y la selección de Sabina se conservan en el
manifiesto junto con hashes de textos, WAV originales y MP3. Permisos definitivos,
escucha individual de los 453 archivos, exactitud humana completa y móviles reales
permanecen pendientes. No se regeneran recursos ni se consulta Mistral al publicar.

## Comprobación de publicación

1. Conservar la variable existente `DETECTIVE_API_URL` al compilar, sin modificarla.
2. Ejecutar unitarias, Pytest, build con catálogo/recursos validados y comprobación
   del paquete; comprobar el flujo E2E aplicable en los tres navegadores.
3. Incluir únicamente archivos del incremento y sus evidencias. Excluir los
   archivos de scraping preexistentes y su apartado del README; conservarlos en
   el directorio de trabajo. No incluir `.env`, WAV temporales o secretos.
4. Publicar desde `main` con el workflow ya configurado y comprobar su conclusión.
5. Comparar los hashes de los 453 MP3 servidos con el manifiesto, comprobar el
   bundle/Service Worker y probar lectura a 1,25×, caché y recarga offline desde
   Pages. Distinguir la evidencia automática de la aceptación humana pendiente.

La evidencia de implementación anterior a este despliegue se conserva en
[v3-riddle-audio.json](evidence/v3-riddle-audio.json). Sus campos de publicación
describen aquel momento, cuando todavía no se había autorizado publicar.
El workflow de este push y la comprobación posterior de la URL pública son la
evidencia de publicación; un commit o un build local no bastan para afirmarla.

## Portabilidad del registro de origen

Antes del push se detectó que Windows usaba CRLF y el checkout de Actions usa LF.
La huella `sourceSha256` del JSON se calcula ahora normalizando únicamente CRLF
a LF, sin modificar textos o niveles. El manifiesto conserva además
`originalSourceFileSha256`, la huella exacta de los bytes usados al generar los
WAV, y declara `sourceHashNormalization: "LF"`. Los hashes de los 453 MP3 y los
WAV originales no cambian. Se añade una prueba que compara planes derivados de
ambos estilos de saltos de línea. Las evidencias anteriores conservan la huella
original y sus mediciones históricas.

## Comprobaciones previas al push

La entrega se preparó en un worktree aislado para no incorporar los cambios locales
de scraping o iconos, ni depender de una carpeta `dist` modificada por otro proceso.
La primera corrida compartida se interrumpió al cambiar esa carpeta; no se considera
una regresión aprobada. La repetición completa sobre el checkout aislado terminó
con 73 E2E aprobadas y 2 omitidas de rendimiento en Firefox/WebKit.

En ese checkout: `npm ci`, Vitest 16 aprobadas, Pytest scripts 47 aprobadas y
backend 15 aprobadas. El conjunto de scripts excluye dos pruebas locales de
scraping ajenas a este incremento. Build y `check_build.py` correctos; paquete
local de 27.501.017 bytes con la configuración pública existente del Detective.
Permanece el aviso de deprecación del tooling PWA; no se amplía el límite de 30 MB.

Se verificaron los hashes de los 453 MP3 ya preparados en el índice de Git y la
huella canónica del JSON de ese índice, además de ausencia de secretos conocidos
y archivos fuera de alcance. Tras la corrección de metadatos, reanudar síntesis y
compresión produjo cero archivos nuevos. No se realizaron llamadas a Mistral.

Sitio: <https://amilcarpg.github.io/pokelu/>.
Si había una versión anterior instalada, cerrar todas las pestañas de Poke Lu y
volver a abrir permite activar la actualización. Esperar «Demo lista sin conexión»
antes de desconectarse; si faltan recursos, utilizar Reintentar descarga.
