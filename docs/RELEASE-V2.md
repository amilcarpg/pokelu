# Cierre de V2 — MVP

El responsable autoriza cerrar V2 después de restablecer el túnel HTTPS del backend local y publicar el frontend en GitHub Pages. La mejora y verificación de precisión del Detective pasa expresamente a V3. Registrar ese trabajo no autoriza iniciar V3.

Entregado: 151 nombres grabados con Sabina y controles de audio en Descubre/Silueta; efectos locales con control independiente; Detective por teclado con Interpretar, rechazo, nuevas pistas y confirmación animada; filtros y cuatro modos base offline. Sin micrófono. La narración de adivinanzas permanece en V3. Mistral devuelve solo un nombre que se valida y convierte al ID local.

Despliegue: [Poke Lu en Pages](https://amilcarpg.github.io/pokelu/), backend en `127.0.0.1:8001`, accesible mediante túnel HTTPS temporal. La dirección pública se configura en la variable de repositorio `DETECTIVE_API_URL`; Pages la incorpora al compilar. El backend permanece en esta PC. Al apagarla, cerrar el proceso o expirar/cambiar el túnel, Detective con IA deja de estar disponible hasta restablecerlo y actualizar la publicación. El cierre del MVP no promete disponibilidad permanente.

Evidencia funcional previa conservada: 16 unitarias frontend, 15 Pytest backend y 9 E2E de Detective/offline en tres navegadores aprobadas en la última simplificación, además de la regresión completa anterior de 64 aprobadas y 2 omitidas. No se presentan como pruebas repetidas en este cierre documental/de configuración.

Verificación del cierre: `/health` local y público; publicación de Pages y coincidencia del bundle con el build configurado para el nuevo túnel; petición POST desde el origen público de Pages con un cuerpo inválido, esperando 422 y mensaje controlado. Esa prueba comprueba ruta, CORS y contrato sin consumir Mistral ni afirmar precisión. Build y validación de catálogo/recursos se ejecutan con la nueva configuración; Actions vuelve a ejecutar unitarias y build. Evidencia operacional y ejecución de Actions quedan en los registros de esta entrega.

Limitaciones aceptadas para el cierre: el modelo puede confundir especies, las propuestas requieren confirmación y la precisión se trabajará en V3. Los WAV e ilustraciones conservan la aprobación provisional de assets de prueba del MVP; no se dan por comprobados permisos definitivos, revisión auditiva completa o dispositivos móviles reales. Revisar el tratamiento del proveedor antes de usar datos reales y evitar datos personales en las pistas.
