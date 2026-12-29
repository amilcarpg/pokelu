# Detective V2 (MVP)

Flujo: escribir una pista → Interpretar → propuesta → «No, prueba otro» o «Sí, ese es» con animación. Se pueden añadir pistas antes de reintentar. Nueva búsqueda reinicia el intento; los filtros manuales y las palabras clave siguen disponibles offline.

Una petición a FastAPI llama a `ministral-8b-2512`. El modelo devuelve únicamente un nombre; el servidor lo resuelve al ID local y comprueba que sea un candidato permitido. El navegador también valida ese ID. No se generan explicaciones ni porcentajes. Cancelar o cambiar filtros descarta respuestas tardías; el cliente tiene un timeout de 25 s y el proveedor de 20 s.

No se envían las 151 fichas. El primer intento sin filtros envía solo las pistas; después se incluye la lista más corta de nombres permitidos o excluidos (máximo 75). El índice local `backend/app/catalog.json` contiene solo pares ID/nombre derivados del catálogo fuente, cuya coherencia comprueba Pytest. No hay una base de datos nueva.

Contrato: `POST /detective/guess` recibe `{ "clues": ["Es azul"], "candidateIds": [7,8,9] }` y devuelve `{ "pokemonId": 7 }`. Un ID nulo pide otra pista. Máximo ocho pistas, 240 caracteres por pista y 1.200 en total.

Desarrollo Windows, desde la raíz: `scripts/.venv/Scripts/python scripts/run_backend.py`. Carga la clave desde `.env` ignorado y ejecuta en `127.0.0.1:8001`. Docker recibe `MISTRAL_API_KEY` por entorno. La web usa solo el origen público `VITE_DETECTIVE_API_URL`; Pages lo obtiene de la variable de repositorio `DETECTIVE_API_URL`. El túnel HTTPS temporal depende de esta PC y puede cambiar de dirección; cambiar la variable exige reconstruir Pages.

La clave permanece en el servidor. Las pistas se envían solo al interpretar o pedir otra propuesta, permanecen en memoria durante el modo y no se guardan en logs ni almacenamiento del navegador. El tratamiento del proveedor depende de la cuenta; evitar datos personales. La cancelación puede llegar después de que el proveedor haya consumido la consulta. No se promete cuota gratuita ni retención cero.

Protecciones básicas: cuerpo de 16 KiB, esquema estricto, una consulta simultánea, seis intentos/minuto y veinte/día para todo el proceso. Los límites se reinician al reiniciar el servidor. CORS y Origin no constituyen autenticación; un tercero podría agotar el presupuesto global. Sin conexión, cuota o configuración se mantienen los filtros locales.

V2-RF02/04/05 y CP02/04. La simplificación conserva el flujo aprobado y reduce estado, instrucciones y respuesta. V2 se cierra como MVP por decisión del usuario. La mejora y verificación de precisión se asignan a V3: hubo confusiones incluso con pistas claras. Simplificar el código no demuestra que el modelo conozca correctamente los 151. Las pruebas en móviles reales siguen pendientes de evidencia; el responsable aprueba el cierre del MVP con esa distinción. Véase [RELEASE-V2.md](RELEASE-V2.md).
