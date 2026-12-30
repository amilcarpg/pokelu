"""Check public files without loading private credentials."""
from pathlib import Path

DIST = Path(__file__).resolve().parents[1] / "frontend/dist"


def check(directory: Path, *, allow_private_audio: bool = False) -> int:
    riddles = directory / 'art/riddles'
    if riddles.exists():
        from assets.validate_riddle_audio import validate as validate_riddle_audio
        validate_riddle_audio(riddles)
    effects = directory / 'art/effects'
    if effects.exists():
        from assets.validate_effects import validate as validate_effects
        validate_effects(effects)
    names = directory / 'art/names'
    if names.exists():
        from assets.validate_name_audio import validate as validate_names
        validate_names(names, complete=True, distribution=not allow_private_audio)
    images = directory / "art/pokemon"
    if sorted(p.name for p in images.glob("*.webp")) != [f"{i:03}.webp" for i in range(1, 152)]:
        raise ValueError("Faltan imágenes del catálogo")
    for name in ("index.html", "manifest.webmanifest", "sw.js", "icon-192.png", "icon-512.png"):
        if not (directory / name).is_file():
            raise ValueError(f"Falta {name}")
    size = 0
    for file in directory.rglob("*"):
        if not file.is_file():
            continue
        size += file.stat().st_size
        if file.name.startswith(".env") or file.suffix in (".key", ".pem", ".py"):
            raise ValueError("Archivo privado en la distribución")
        if file.suffix in (".html", ".js", ".css", ".json"):
            content = file.read_bytes().lower()
            if any(tag in content for tag in (b"mistral_api_key", b"api.mistral.ai", b"pokeapi.co",
                                               b"authorization: bearer", b"private key-----")):
                raise ValueError(f"Referencia prohibida en {file.name}")
    if size > 30_000_000:
        raise ValueError("Distribución mayor de 30 MB")
    return size


if __name__ == "__main__":
    print(f"{check(DIST)} bytes")
