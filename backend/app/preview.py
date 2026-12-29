"""Local preview only. Serve the public build and the same health check as the API."""
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.main import health


def create_preview(dist: Path) -> FastAPI:
    if not (dist / "index.html").is_file() or not (dist / "sw.js").is_file():
        raise RuntimeError("Compila frontend con npm run build antes de iniciar la vista previa.")
    preview = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    preview.get("/health")(health)

    @preview.get("/")
    def home() -> RedirectResponse:
        return RedirectResponse("/pokelu/", status_code=302)

    preview.mount("/pokelu", StaticFiles(directory=dist, html=True), name="web")
    return preview


def app() -> FastAPI:
    return create_preview(Path(__file__).resolve().parents[2] / "frontend/dist")
