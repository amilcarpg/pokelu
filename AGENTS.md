# Instrucciones para agentes de desarrollo

## Fuente de verdad

1. Leer docs/PRODUCT.md para entender el propósito.
2. Leer docs/specs/SPEC-V3.md para el incremento aprobado de narración de adivinanzas; docs/specs/SPEC-V2.md y docs/specs/SPEC-V1.md conservan las bases cerradas. La precisión del Detective sigue pendiente; el resto de propuestas V3 no queda autorizado por este incremento.
3. Leer docs/ARCHITECTURE.md para restricciones técnicas.
4. Consultar docs/ROADMAP.md solo como contexto. No autoriza construir V2+.

Si existe una contradicción, no decidir silenciosamente: pedir aclaración o documentar la decisión propuesta antes de ampliar el alcance. La especificación vigente y las decisiones aprobadas del usuario prevalecen. El alcance V1 y objetivos numéricos han sido aprobados. Las condiciones de medición, permisos y evidencias de implementación todavía deben verificarse.

## Estado actual: MVP con assets de prueba

- Por decisión explícita del responsable, Poke Lu es un MVP y los assets actuales son de prueba. Está autorizado incorporar y publicar provisionalmente en GitHub Pages los recursos seleccionados por el usuario, incluidos los 151 audios de nombres ya generados con Microsoft Sabina.
- Conservar origen, hashes y registro de esa aprobación provisional. No presentar los permisos definitivos o la pronunciación como verificados si siguen pendientes; una aprobación de prueba del responsable no constituye una licencia del proveedor.
- La falta de una referencia definitiva de licencia no bloquea esta publicación de prueba aprobada. Antes de una entrega definitiva o comercial, revisar permisos y sustituir los recursos provisionales que corresponda.
- Esta decisión no autoriza descargar recursos nuevos sin selección del usuario, divulgar secretos o datos personales, ampliar el alcance funcional ni omitir pruebas de integridad, accesibilidad y offline.

## Forma de trabajo

- Implementar incrementos pequeños, vinculados a IDs RF/RNF/CP, con pruebas y verificación.
- Antes de cambiar código, identificar requisito y criterio de aceptación. No añadir dependencias o funcionalidades sin justificar necesidad.
- Preferir simplicidad, módulos pequeños, tipos explícitos y separación de lógica de juego e interfaz.
- Mantener identidad Poke Lu (Kawaii pastel + minimalista infantil), diseño original, controles grandes, responsive y accesibilidad. No recrear interfaz ni assets de juegos existentes. Incorporar recursos con autorización documentada o con la aprobación provisional del MVP descrita arriba; conservar pendientes los permisos definitivos cuando corresponda.
- No incluir ni exponer claves, tokens u otros secretos en frontend, archivos versionados o logs. No incluir integración LLM en el runtime V1. En V2 se decidirá la configuración de la API de Mistral desde FastAPI.
- No registrar datos personales de menores ni introducir seguimiento, publicidad o compras.
- Mantener los cuatro modos base offline después de verificar recursos. No consultar PokéAPI en ejecución.
- En V2, las frases del Detective se introducen exclusivamente escribiendo con teclado físico o virtual. No implementar micrófono, captura de audio, dictado ni reconocimiento de voz. Mantener la reproducción opcional de nombres y efectos como funciones independientes de la entrada de pistas.
- No crear servicios o arquitectura anticipada: sin Capacitor, Flutter, SvelteKit, base de datos, autenticación, voz, microservicios, Redux o motor de juegos en V1.
- Mistral se usa exclusivamente como herramienta de preparación de las 453 adivinanzas V1; revisar su salida y versionar el conjunto JSON. El juego en ejecución no necesita credenciales ni hace llamadas a IA. La interpretación de frases libres con Mistral corresponde a V2.

## Ahorro de tokens y reparto de trabajo

- Antes de generar o reescribir contenido en lote, preguntar al usuario qué estrategia prefiere para ese lote y esperar su elección. Ofrecer **más Mistral**, **50/50** o **más ChatGPT/Codex**. Explicar brevemente qué hará cada uno, el volumen y el consumo estimado si se conoce. No volver a preguntar si ya eligió para ese lote.
- **Más Mistral**. Mistral genera y corrige los casos señalados. Codex revisa las excepciones y una muestra del 5 % repartida entre dificultades, redondeada hacia arriba.
- **50/50**. Distribuir aproximadamente por mitades el trabajo editorial entre ambos, por lotes o por etapas acordadas. Evitar procesar dos veces el mismo contenido.
- **Más ChatGPT/Codex**. Codex asume la mayor parte de la revisión y edición. Acordar previamente qué parte queda para Mistral. Las proporciones describen el trabajo, no garantizan un porcentaje de tokens. Si el reparto cambia un requisito de V1, pedir aprobación explícita del cambio.
- Reutilizar datos y borradores existentes. Para integrar, probar o validar sin generar contenido, continuar sin consultas a modelos externos. Usar primero Python o TypeScript para revisar el 100 % de IDs, estructura, niveles, duplicados y nombres revelados. Leer resúmenes y casos fallidos en vez de volcar colecciones completas al chat.
- Probar primero un lote pequeño. Guardar el progreso y reanudar únicamente pendientes. Si la calidad o la cuota exigen cambiar el reparto o reescribir en masa, informar y consultar antes de continuar. Distinguir consumo de Mistral, consumo de Codex y validaciones locales. No estimar ahorros sin evidencia.
- El muestreo no equivale a una revisión completa ni a aprobación humana. Conservar los criterios de exactitud, permisos y revisión previos a publicar. Mantener toda la preparación de contenido fuera del juego.

## Calidad y entrega

- TypeScript estricto; Python con validación de tipos de entrada y salida; manejar errores explícitamente.
- Ejecutar pruebas unitarias (Vitest/Pytest), E2E (Playwright) y build; registrar comandos y resultados reales, no afirmar pruebas no ejecutadas.
- Validar catálogo y recursos antes del build. Evitar dependencias remotas para assets en producción.
- Mantener lockfiles, .env.example sin secretos y README de instalación/despliegue cuando exista código.
- Verificar coherencia de actualizaciones de Service Worker y caché, además de modo offline.
- Reportar archivos modificados, RF/RNF cubiertos, pruebas realizadas, incidencias, supuestos y pendientes.
- No marcar un requisito como cumplido si su criterio de aceptación no se ha verificado; distinguir validación automática de validación manual y aprobación humana.
- No cambiar alcance ni comenzar una versión posterior sin aprobación explícita.
