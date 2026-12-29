from typing import Literal
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.responses import JSONResponse
from starlette.responses import Response
from .detective import Budget, GuessRequest, GuessResponse, ask_mistral

app = FastAPI(title="Poke Lu")
ORIGINS = ["https://amilcarpg.github.io", "http://127.0.0.1:4181", "http://localhost:4181",
           "http://127.0.0.1:4173", "http://localhost:4173", "http://127.0.0.1:5173", "http://localhost:5173"]
app.add_middleware(CORSMiddleware, allow_origins=ORIGINS, allow_methods=["POST"], allow_headers=["Content-Type"])
budget = Budget()


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, error: RequestValidationError) -> JSONResponse:
    return JSONResponse({"detail": "Pistas o candidatos no válidos."}, status_code=422)


@app.middleware("http")
async def guard(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
    if request.url.path == "/detective/guess" and request.method == "POST":
        if request.headers.get("origin") not in ORIGINS:
            return JSONResponse({"detail": "Origen no permitido."}, status_code=403)
        # Bound streamed bodies too, not just the untrusted Content-Length header.
        size = 0
        chunks = []
        async for chunk in request.stream():
            size += len(chunk)
            if size > 16384:
                return JSONResponse({"detail": "Solicitud demasiado grande."}, status_code=413)
            chunks.append(chunk)
        request._body = b"".join(chunks)
    return await call_next(request)


@app.post("/detective/guess", response_model=GuessResponse)
async def guess(body: GuessRequest) -> GuessResponse:
    budget.take()
    budget.busy = True
    try:
        answer = await ask_mistral(body)
        if answer.pokemonId is not None and answer.pokemonId not in body.candidateIds:
            raise HTTPException(502, "Propuesta fuera de los candidatos.")
        return answer
    finally:
        budget.busy = False


@app.get("/health")
def health() -> dict[str, Literal["ok"]]:
    return {"status": "ok"}
