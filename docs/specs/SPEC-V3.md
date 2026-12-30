# V3 — Lectura de adivinanzas

Alcance autorizado en esta conversación: comenzar por la lectura de las 453
adivinanzas existentes, con Microsoft Sabina y reproducción automática al mostrar
la pista. Estrategia elegida: 50/50. No autoriza iniciar las demás propuestas de V3.

Decisión posterior: el usuario aprueba las muestras y solicita un 25 % más de
velocidad. Reproducción a **1,25×**, conservando el tono, sobre los archivos de
Sabina ya generados a velocidad de síntesis −1. Continuar con el lote y la
integración. Decisión técnica de empaquetado: MP3 mono de 32 kbps para mantener
el paquete completo bajo el límite existente de 30 MB; no se amplía ese umbral.
La selección explícita de estos
recursos para el MVP queda registrada como aprobación provisional, sin convertir
en verificados los permisos definitivos o la escucha individual de 453 archivos.

## Primer incremento: muestras para escuchar

Antes del lote completo se preparan tres muestras, una por dificultad. Se conserva
el texto versionado sin reescritura automática. La revisión editorial para narración
se reparte en orden ID/dificultad: 227 textos Codex y 226 Mistral, alternados. Las
muestras son 001/Fácil (Codex), 007/Intermedia (Mistral) y 025/Difícil (Codex).
Son revisiones nuevas para narración, distintas de la preparación histórica de V1.

| ID | Requisito | Aceptación |
|---|---|---|
| V3-RF01 | Narrar pistas con Sabina | Muestras locales que conservan exactamente el texto original y no añaden el nombre de la respuesta. Voz y velocidad registradas. |
| V3-RF02 | Lectura automática opcional | Al elegir una muestra se muestra y reproduce la pista; controles para silenciar, repetir y detener. Si el navegador bloquea la reproducción, permite iniciarla con un botón. Cambiar de muestra cancela la anterior. |
| V3-RNF01 | Trazabilidad y privacidad | Registrar hashes del texto y WAV, versión, revisión asignada y consumo real de Mistral. Sin secretos en archivos ni salidas. Sin micrófono. |
| V3-CP01 | Integridad del lote | Validar IDs, niveles, asignación, hashes, formato, señal y archivos sin registro; reanudación sin sobrescritura. |
| V3-CP02 | Vista previa | Probar lectura automática, silencio, repetición, detención, cambio de muestra y error controlado. Distinguir simulación, reproducción real y escucha humana. |
| V3-RF03 | Narración integrada | Reproducir automáticamente la pista de cada ID/nivel a 1,25× al mostrarla. Preferencia de silencio propia durante la sesión, independiente de nombres y efectos. Repetir y detener por teclado. Detener al revelar, avanzar o salir; los nombres conservan su velocidad. |
| V3-RNF02 | Recursos offline | 453 MP3 locales validados, sin solicitudes de síntesis o IA en ejecución para leer pistas. Descargar y verificar los recursos antes de declarar offline. Caché y rangos MP3 coherentes con las actualizaciones. Conservar límite total de build de 30 MB. |
| V3-CP03 | Juego con narración | Verificar tres niveles, audio real offline, origen ID/nivel, velocidad 1,25× y conservación del tono, silencio persistente en sesión, ausencia de nombre oculto, cancelación, fallos y rangos MP3. Mantener regresión V1/V2. |

La selección de Sabina autoriza preparar las muestras locales. No acredita permisos
definitivos ni aprobación auditiva. No se publica una colección incompleta en Pages.
El lote de 453 se completará después de la escucha de las muestras; generar y validar
una onda de audio no equivale a aprobar su claridad o pronunciación.

## Integración posterior a las muestras

Integrar en Adivinanzas, con preferencia de silencio durante la sesión, cancelación
al revelar/avanzar/salir y sin solapar nombre y pista. El juego textual debe continuar
ante un fallo. Mantener los cuatro modos base y verificar caché versionada, audio
offline, teclado, controles grandes y móviles reales.

Antes del lote completo, medir la duración y los bytes de las muestras para decidir
formato y presupuesto de audio; el objetivo V1 de 30 MB excluía audio, mientras que
el comprobador actual del build limita el paquete completo a 30 MB. No modificar
ese umbral silenciosamente. La vista previa de muestras no es la integración final.

## Evidencia de la integración

453 MP3 incorporados localmente: 12.250.488 bytes. Paquete completo verificado:
27.500.597 bytes, incluyendo los audios de nombres existentes y las nuevas pistas.
Reproducción de pistas a 1,25×, nombres sin acelerar. Los tres WAV originales del
piloto conservan sus hashes. Reanudar síntesis y compresión produjo cero archivos
nuevos; repetir la revisión Mistral completa produjo cero consultas nuevas.

Verificación automática: Vitest 16, Pytest scripts 48 y backend 15 aprobadas;
Playwright general 73 aprobadas y 2 omitidas de rendimiento en Firefox/WebKit;
piloto actualizado 18 aprobadas; comprobación adicional a 360 px de los controles
de silencio/repetición/detención, 3 aprobadas. Build y validación del paquete
correctos. Las pruebas generales se compilan con una URL reservada de API y
respuestas simuladas; el build final restaura la configuración local sin esa URL.

La prueba de narración verifica los tres niveles con audio real offline, selección
de recurso ID/nivel, velocidad y propiedad de conservación del tono, rangos MP3,
cancelación al revelar/salir, preferencia de silencio y recuperación de un MP3
deliberadamente dañado en la caché. No constituye medición acústica del tono,
escucha individual de los 453 audios, revisión humana de todas las pistas,
validación en móviles reales ni permisos definitivos. Sin push o publicación de
este incremento. V3 permanece abierta y la precisión del Detective no se modifica.

Registro: [v3-riddle-audio.json](../evidence/v3-riddle-audio.json).
