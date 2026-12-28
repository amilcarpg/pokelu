# Instrucciones para agentes de desarrollo

## Fuente de verdad

1. Leer docs/PRODUCT.md para entender el propósito.
2. Leer docs/specs/SPEC-V1.md para requisitos y criterios de aceptación vigentes.
3. Leer docs/ARCHITECTURE.md para restricciones técnicas.
4. Consultar docs/ROADMAP.md solo como contexto. No autoriza construir V2+.

Si existe una contradicción, no decidir silenciosamente: pedir aclaración o documentar la decisión propuesta antes de ampliar el alcance. La especificación vigente y las decisiones aprobadas del usuario prevalecen. El alcance V1 y objetivos numéricos han sido aprobados. Las condiciones de medición, permisos y evidencias de implementación todavía deben verificarse.

## Forma de trabajo

- Implementar incrementos pequeños, vinculados a IDs RF/RNF/CP, con pruebas y verificación.
- Antes de cambiar código, identificar requisito y criterio de aceptación. No añadir dependencias o funcionalidades sin justificar necesidad.
- Preferir simplicidad, módulos pequeños, tipos explícitos y separación de lógica de juego e interfaz.
- Mantener identidad Poke Lu (Kawaii pastel + minimalista infantil), diseño original, controles grandes, responsive y accesibilidad. No recrear interfaz ni assets de juegos existentes. Incorporar únicamente recursos autorizados; usar placeholders originales en desarrollo si los permisos están pendientes.
- No incluir ni exponer claves, tokens u otros secretos en frontend, archivos versionados o logs. No incluir integración LLM en el runtime V1. En V2 se decidirá la configuración de la API de Mistral desde FastAPI.
- No registrar datos personales de menores ni introducir seguimiento, publicidad o compras.
- Mantener los cuatro modos base offline después de verificar recursos. No consultar PokéAPI en ejecución.
- No crear servicios o arquitectura anticipada: sin Capacitor, Flutter, SvelteKit, base de datos, autenticación, voz, microservicios, Redux o motor de juegos en V1.
- Mistral se usa exclusivamente como herramienta de preparación de las 453 adivinanzas V1; revisar su salida y versionar el conjunto JSON. El juego en ejecución no necesita credenciales ni hace llamadas a IA. La interpretación de frases libres con Mistral corresponde a V2.

## Calidad y entrega

- TypeScript estricto; Python con validación de tipos de entrada y salida; manejar errores explícitamente.
- Ejecutar pruebas unitarias (Vitest/Pytest), E2E (Playwright) y build; registrar comandos y resultados reales, no afirmar pruebas no ejecutadas.
- Validar catálogo y recursos antes del build. Evitar dependencias remotas para assets en producción.
- Mantener lockfiles, .env.example sin secretos y README de instalación/despliegue cuando exista código.
- Verificar coherencia de actualizaciones de Service Worker y caché, además de modo offline.
- Reportar archivos modificados, RF/RNF cubiertos, pruebas realizadas, incidencias, supuestos y pendientes.
- No marcar un requisito como cumplido si su criterio de aceptación no se ha verificado; distinguir validación automática de validación manual y aprobación humana.
- No cambiar alcance ni comenzar una versión posterior sin aprobación explícita.
