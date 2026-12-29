# Poke Lu v1.0.0

V1 cerrada y publicación aprobada por el responsable del proyecto en esta conversación. Incluye los cuatro modos, 151 especies, 453 adivinanzas y las 151 ilustraciones proporcionadas. La web se distribuye desde GitHub Pages. FastAPI funciona de forma independiente en la PC.

## Evidencias de publicación

- Build validado y paquete offline de 3.982.013 bytes.
- Vitest con 8 pruebas aprobadas.
- Playwright con 31 pruebas aprobadas y 2 omitidas de rendimiento fuera de Chromium.
- Pytest del importador con 2 pruebas aprobadas. Backend con 2 pruebas aprobadas en la integración anterior.
- Verificación en GitHub Pages de las 151 ilustraciones disponibles sin red.
- Procedencia y declaración de autorización registradas en art-permissions.json. Créditos distribuidos en CREDITS.txt.

## Pendientes conservados al cierre

El usuario solicita dar por terminada la V1. Esta aceptación no convierte en verificadas las pruebas manuales en dispositivos reales, la revisión completa de contraste, la medición de carga inicial con perfil de red documentado, la aprobación humana individual de las pistas o la referencia documental adicional del permiso. Se conservan como pendientes de evidencia. Docker permanece aplazado por indicación del usuario.

## Probar el despliegue separado

La web está en https://amilcarpg.github.io/pokelu/. Los cuatro modos se ejecutan en el navegador y no necesitan una conexión con FastAPI en V1. El backend expone GET /health y la documentación interactiva /docs.

Desde la raíz del repositorio se puede iniciar FastAPI en esta PC con el siguiente comando.

```powershell
backend/.venv/Scripts/python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8001 --no-access-log --no-proxy-headers
```

Comprobar http://127.0.0.1:8001/health y http://127.0.0.1:8001/docs. Para acceso HTTPS temporal desde otro dispositivo, ejecutar en otra terminal el siguiente comando.

```powershell
& "$env:LOCALAPPDATA\PokeLu\cloudflared.exe" tunnel --no-autoupdate --url http://127.0.0.1:8001 --protocol http2
```

La URL del túnel cambia al reiniciarlo y requiere mantener la PC, FastAPI y cloudflared activos. El puerto 8001 se eligió porque el 8000 ya estaba ocupado por la vista previa anterior. No hay arranque automático al reiniciar Windows.
