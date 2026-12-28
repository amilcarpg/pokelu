"""Prepare locally supplied, documented artwork for review. Never download media."""
from datetime import date
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def optimize(source: Path, target: Path) -> None:
    with Image.open(source, formats=["PNG", "WEBP"]) as original:
        if original.width * original.height > 20_000_000 or original.is_animated:
            raise ValueError("Se requiere una ilustración estática de hasta 20 megapíxeles")
        image = original.convert("RGBA")
        if image.getextrema()[3] != (0, 255):
            raise ValueError("Se requiere transparencia y contenido visible")
        image.thumbnail((640, 640), Image.Resampling.LANCZOS)
        image.save(target, format="WEBP", quality=86, method=6)
    with Image.open(target) as check:
        check.load()
        if check.format != "WEBP" or "A" not in check.getbands():
            raise ValueError("Error de conversión")


def prepare(folder: Path, out: Path) -> None:
    records = json.loads((folder / "permissions.json").read_text(encoding="utf-8"))
    if not isinstance(records, list) or len(records) != 151:
        raise ValueError("Se requieren 151 fichas documentadas")
    for i, record in enumerate(records, 1):
        if (not isinstance(record, dict) or record.get("id") != i or record.get("authorized") is not True
                or not all(isinstance(record.get(field), str) and record[field].strip()
                           for field in ("source", "date", "version", "permission", "attribution"))):
            raise ValueError(f"Falta evidencia de permisos para {i}")
        date.fromisoformat(record["date"])
        if not (folder / f"{i:03}.png").is_file():
            raise ValueError(f"Falta la imagen {i}")
    out.mkdir(parents=True, exist_ok=True)
    for i in range(1, 152):
        optimize(folder / f"{i:03}.png", out / f"{i:03}.webp")


if __name__ == "__main__":
    try:
        prepare(ROOT / "tmp/input", ROOT / "tmp/webp")
    except (ValueError, OSError, Image.DecompressionBombError) as exc:
        raise SystemExit(f"Importación detenida: {exc}") from exc
