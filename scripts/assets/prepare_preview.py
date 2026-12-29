"""Prepare a loopback-only preview. Never write into the public build or Git sources."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json

from optimize_images import ROOT, optimize


def convert(folder: Path, target: Path) -> None:
    names = [f"{number:03}.png" for number in range(1, 152)]
    if sorted(p.name for p in folder.glob("*.png")) != names:
        raise ValueError("Se requieren los PNG 001 a 151")
    hashes = {sha256((folder / name).read_bytes()).hexdigest() for name in names}
    if len(hashes) != 151:
        raise ValueError("Hay archivos PNG repetidos")
    target.mkdir(parents=True, exist_ok=True)
    marker = target / "complete.json"
    marker.unlink(missing_ok=True)

    def single(name: str) -> tuple[str, str]:
        source = folder / name
        output = target / (source.stem + ".webp")
        optimize(source, output)
        return output.name, sha256(output.read_bytes()).hexdigest()

    with ThreadPoolExecutor(max_workers=4) as pool:
        files = dict(pool.map(single, names))
    if len(set(files.values())) != 151:
        raise ValueError("Se detectaron imágenes duplicadas después de la conversión")
    if sum((target / name).stat().st_size for name in files) > 30_000_000:
        raise ValueError("Las imágenes superan el presupuesto offline")
    marker.write_text(json.dumps(files, indent=2), encoding="utf-8")


if __name__ == "__main__":
    try:
        convert(ROOT / "tmp/input", ROOT / "tmp/local-art")
        print("151 WebP preparados para vista previa privada.")
    except (ValueError, OSError) as exc:
        raise SystemExit(f"Error al preparar imágenes: {exc}") from exc
