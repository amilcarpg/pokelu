# Poke Lu — Roadmap del producto

Versión documental: 1.1 · 28/12/2026
Este documento expresa intención futura; no amplía el alcance aprobado de una versión.

| Versión | Propósito | Funcionalidades | Estado |
|---|---|---|---|
| V1 | Experiencia web básica completa | Cuatro modos; PWA responsive; catálogo local; siluetas; 453 adivinanzas generadas con Mistral durante el desarrollo y revisadas; detective con ocho filtros reversibles y palabras clave escritas; sin LLM en ejecución. | Cerrada por decisión del usuario; no sustituye evidencias pendientes |
| V2 | Juego por voz | Lectura de los 151 nombres; pronunciación y reconocimiento de voz; sonidos autorizados; interpretación de frases del detective mediante API Mistral en su nivel gratuito, sujeto a disponibilidad, condiciones y límites entonces vigentes; confirmación de pistas. | Inicio aprobado; lectura de adivinanzas aplazada a V3 por el usuario; véase specs/SPEC-V2.md |
| V3 | Mayor variedad | Lectura de las 453 adivinanzas; evoluciones; niveles de dificultad; adivinanzas por sonido; colección y progreso local mejorado. | Lectura de adivinanzas asignada por el usuario; resto propuesto; implementación no iniciada |
| V4 o posterior | Distribución y extensión | Evaluar empaquetado con Capacitor, tiendas móviles, perfiles o sincronización únicamente según necesidad y permisos. | No comprometida |

## Reglas de evolución

- Mistral en V1 solo se emplea para generar adivinanzas fuera del runtime. No requiere credenciales en el despliegue V1.
- Las funciones V2+ no se anticipan en código, esquema, dependencias ni pantallas de V1.
- La fecha y orden de las versiones siguientes se decidirán después de validar V1.
- Priorizar voz tras V1 si el objetivo principal es autonomía de usuarios que no leen.
- Antes de distribuir públicamente o monetizar, verificar permisos de marcas, nombres, imágenes, sonidos y demás recursos, así como cumplimiento de privacidad aplicable.
- Capacitor solo se incorpora si una versión requiere distribución nativa; PWA es parte de V1.
