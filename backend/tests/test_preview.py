import asyncio
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient

from app.preview import create_preview


def test_preview(tmp_path: Path) -> None:
    dist = tmp_path / "dist"
    with pytest.raises(RuntimeError):
        create_preview(dist)
    dist.mkdir()
    (dist / "index.html").write_text("Poke Lu", encoding="utf-8")
    (dist / "sw.js").write_text("// public", encoding="utf-8")
    (tmp_path / ".env").write_text("mock", encoding="utf-8")

    async def check() -> None:
        transport = ASGITransport(app=create_preview(dist))
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            assert (await client.get("/")).headers["location"] == "/pokelu/"
            assert (await client.get("/pokelu/")).text == "Poke Lu"
            assert (await client.get("/health")).json() == {"status": "ok"}
            for url in ("/docs", "/openapi.json", "/.env", "/pokelu/%2e%2e/.env", "/app/main.py"):
                assert (await client.get(url)).status_code == 404
            assert (await client.post("/health")).status_code == 405

    asyncio.run(check())
