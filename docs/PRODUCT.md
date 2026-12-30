# Visión del producto

Versión documental: 1.2 · 29/12/2026 · Decisiones de producto aprobadas

Estado actual aprobado por el responsable: MVP con assets de prueba. Su publicación provisional, incluidos los audios de Sabina, se registra conforme a AGENTS.md; no implica aprobación definitiva de permisos o revisión auditiva.

## Propósito

Crear una experiencia web interactiva de aprendizaje y entretenimiento para reconocer y descubrir las 151 especies originales de Pokémon (primera generación), con una interfaz visual, simple y adecuada para niños y adultos que juegan juntos. Nombre visual: **Poke Lu**; no implica afiliación oficial.

## Público y objetivos

- Niños que están aprendiendo a reconocer personajes, incluso sin saber leer, con acompañamiento de un adulto cuando el modo dependa de texto.
- Familiares que desean jugar, practicar memoria visual y formular pistas.
- Priorizar una interacción táctil, botones grandes y respuestas sin penalizaciones; evitar registro, publicidad, compras y presión por tiempo.
- La autonomía completa en modos textuales no es objetivo de V1; dependerá de voz y accesibilidad futura.

## Experiencias principales

| Modo | Experiencia |
|---|---|
| Descubre | Ver la imagen sin nombre, intentar reconocerla y tocar para revelar el nombre. |
| Silueta | Observar la sombra y revelar imagen y nombre cuando se desee. |
| Adivinanzas | Leer o escuchar automáticamente una pista en español con Sabina a 1,25×, intentar resolverla y revelar la respuesta. Silenciar, repetir y detener la narración de forma independiente de nombres y efectos. |
| Detective | Identificar una especie mediante ocho filtros visuales y palabras clave escritas, consultar candidatos, retirar pistas y retroceder. |

## Principios

- Catálogo fijo, no competitivo: 151 especies, sin formas alternativas ni especies de generaciones posteriores.
- Experiencia útil sin conexión una vez descargados y verificados los recursos.
- El catálogo es la fuente de verdad. V1 no usa IA durante el juego; V2 podrá interpretar frases con Mistral sin inventar especies ni reemplazar filtros deterministas.
- Las frases del Detective V2 se escriben mediante teclado físico o virtual y sus propuestas se confirman con «Sí, ese es» sin modificar filtros manuales. No se incluye micrófono, dictado o reconocimiento de voz. Los nombres hablados y efectos son reproducción opcional independiente.
- Diseño original y funcional; no reproducir interfaces, niveles, arte o sonidos de juegos existentes. Utilizar solo recursos de terceros cuyo uso esté autorizado, o sustitutos originales. PokéAPI es una fuente técnica; no constituye por sí sola autorización sobre propiedad intelectual.
- Sin recolección innecesaria de datos personales; no solicitar identificación de menores.

## Identidad visual aprobada

Kawaii pastel + minimalista infantil. Paleta: lavanda #B69CEB, rosado #F5B6D3, menta #B8E8D2, amarillo #FFE39A y fondo #FFF7FC; texto y controles con contraste suficiente. Fredoka en títulos y Nunito en textos (fuentes locales con licencia verificada). Tarjetas redondeadas, iconos propios, imágenes protagonistas, animaciones suaves, controles grandes y diseño mobile-first. Ilustraciones preferidas: Official Artwork, condicionadas a autorización para el uso y distribución previstos.

## Éxito de la V1

Los cuatro modos se pueden completar en navegador de escritorio y móvil, con el catálogo completo validado, sin depender de un proveedor externo durante la experiencia offline. Las pruebas de aceptación y las autorizaciones de recursos determinan la aprobación, no el número de funciones desarrolladas.
