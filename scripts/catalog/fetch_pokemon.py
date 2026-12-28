"""Fetch tabular metadata only, without media or descriptions."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError
import json
import re

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache"
BASE = "https://raw.githubusercontent.com/PokeAPI/pokeapi"
TABLES = ("pokemon_species", "pokemon_species_names", "pokemon", "pokemon_types",
          "type_names", "pokemon_color_names", "pokemon_habitat_names", "pokemon_shape_prose")


def fetch(revision: str) -> None:
    if not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("Revisión no válida")
    directory = CACHE / revision
    directory.mkdir(parents=True, exist_ok=True)

    def download(table: str) -> None:
        target = directory / f"{table}.csv"
        if target.exists():
            return
        with urlopen(f"{BASE}/{revision}/data/v2/csv/{table}.csv", timeout=35) as response:
            content = response.read()
        if not content.startswith((b"id,", b"pokemon_", b"type_id,")):
            raise ValueError(table)
        target.write_bytes(content)

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(download, TABLES))
    (CACHE / "revision").write_text(revision, encoding="ascii")


if __name__ == "__main__":
    try:
        with urlopen("https://api.github.com/repos/PokeAPI/pokeapi/commits/master", timeout=20) as response:
            fetch(json.load(response)["sha"])
    except (URLError, OSError, ValueError, KeyError) as error:
        raise SystemExit(f"No se pudieron preparar las tablas: {error}") from error
