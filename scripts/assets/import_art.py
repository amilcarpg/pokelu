"""Replace public artwork after checking a complete, locally documented set."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

if __package__:
    from .create_squares import ART, create
    from .optimize_images import ROOT, prepare
else:
    from create_squares import ART, create
    from optimize_images import ROOT, prepare


def replace_set(active: Path, folder: Path, backups: Path, squares: bool = False) -> Path:
    expected = {f"{i:03}.webp" for i in range(1, 152)}
    if {p.name for p in active.iterdir()} != expected | {"metadata.json"}:
        raise ValueError("La carpeta activa contiene archivos inesperados o incompletos")
    backups.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    backup = backups / f"art-{stamp}"
    with TemporaryDirectory(dir=backups) as scratch:
        stage = Path(scratch) / "images"
        if squares:
            create(stage)
            meta = dict(provisional=True, source="Poke Lu", version="2", date="2026-12-28")
        else:
            prepare(folder, stage)
            metadata = (folder / "permissions.json").read_bytes()
            files = {str(i): sha256((stage / f"{i:03}.webp").read_bytes()).hexdigest()
                     for i in range(1, 152)}
            if len(set(files.values())) != 151:
                raise ValueError("Se detectaron imágenes repetidas")
            meta = dict(provisional=False, version=stamp,
                        permissionsDigest=sha256(metadata).hexdigest(), files=files)
        if sum(p.stat().st_size for p in stage.glob("*.webp")) > 30_000_000:
            raise ValueError("El conjunto supera el presupuesto de 30 MB")
        (stage / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        active.rename(backup)
        try:
            stage.rename(active)
        except BaseException:
            backup.rename(active)
            raise
    return backup


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Importar 151 imágenes con permisos documentados")
    cli.add_argument("--cuadrados", action="store_true", help="Restaurar las imágenes provisionales")
    args = cli.parse_args()
    try:
        saved = replace_set(ART, ROOT / "tmp/input", ROOT / "tmp/backups", args.cuadrados)
        print(f"Copia anterior en {saved}. Ejecuta npm run build en frontend.")
    except (ValueError, OSError) as exc:
        raise SystemExit(f"Importación detenida: {exc}") from exc
