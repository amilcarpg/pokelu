# Poke Lu — Roadmap del producto

Versión documental: 1.1 · 28/12/2026
Este documento expresa intención futura; no amplía el alcance aprobado de una versión.

| Versión | Propósito | Funcionalidades | Estado |
|---|---|---|---|
| V1 | Experiencia web básica completa | Cuatro modos; PWA responsive; catálogo local; siluetas; 453 adivinanzas generadas con Mistral durante el desarrollo y revisadas; detective con ocho filtros reversibles y palabras clave escritas; sin LLM en ejecución. | Cerrada por decisión del usuario; no sustituye evidencias pendientes |
| V2 | Audio y Detective por texto | Lectura de los 151 nombres; efectos de sonido; Detective con teclado y ministral-8b-2512 según acceso y cuota de la cuenta; propuestas con rechazo y confirmación animada. Sin micrófono ni reconocimiento de voz. | Cerrada como MVP por decisión del usuario tras restablecer túnel y despliegue; precisión del Detective aplazada a V3; véase RELEASE-V2.md |
| V3 | Lectura de adivinanzas primero | Lectura automática con Sabina de las 453 adivinanzas existentes a 1,25×; mejora y verificación de precisión del Detective posteriormente. Evoluciones, más dificultad, adivinanzas por sonido y colección/progreso siguen como propuestas. | Narración integrada y verificada automáticamente en local, con MP3 offline y reparto de revisión 227 Codex / 226 Mistral. Muestras aprobadas; escucha individual, móviles reales y permisos definitivos pendientes. Sin publicación de este incremento ni cierre de V3. Véase SPEC-V3.md. |
| V4 o posterior | Distribución y extensión | Evaluar empaquetado con Capacitor, tiendas móviles, perfiles o sincronización únicamente según necesidad y permisos. | No comprometida |

## Reglas de evolución

- Mistral en V1 solo se emplea para generar adivinanzas fuera del runtime. No requiere credenciales en el despliegue V1.
- Las funciones V2+ no se anticipan en código, esquema, dependencias ni pantallas de V1.
- La fecha y orden de las versiones siguientes se decidirán después de validar V1.
- Priorizar voz tras V1 si el objetivo principal es autonomía de usuarios que no leen.
- Antes de distribuir públicamente o monetizar, verificar permisos de marcas, nombres, imágenes, sonidos y demás recursos, así como cumplimiento de privacidad aplicable.
- Capacitor solo se incorpora si una versión requiere distribución nativa; PWA es parte de V1.
