"""Build a reproducible, non-published factual dataset from cached PokéAPI CSV."""
import csv
import json
from pathlib import Path
from datetime import date

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CACHE = ROOT / ".cache"
SHAPES = ["esférica", "serpentina", "pez", "brazos", "masa", "erguida", "patas",
          "cuadrúpeda", "alas", "tentáculos", "varias cabezas", "humanoide", "alas de insecto", "armadura"]


def size(height: float) -> str:
    if height < 1:
        return "pequeño"
    if height < 2:
        return "mediano"
    return "grande" if height < 5 else "gigante"


def validate(rows: list[dict]) -> None:
    if [row.get("id") for row in rows] != list(range(1, 152)):
        raise ValueError("Se requieren exactamente los IDs 1 a 151 en orden")
    if len({row["name"] for row in rows}) != 151:
        raise ValueError("Nombres duplicados")
    for row in rows:
        for key in ("name", "evolutionStage", "special"):
            if not isinstance(row[key], str) or not row[key].strip():
                raise ValueError(key)
        for key in ("types", "colors", "animals", "traits"):
            values = row[key]
            if (not isinstance(values, list) or (key in ("types", "colors") and not values)
                    or any(not isinstance(v, str) or not v.strip() for v in values)
                    or len(set(values)) != len(values)):
                raise ValueError(key)
        height = row["heightMeters"]
        if type(height) not in (int, float) or not 0 < height < 100 or size(height) != row["size"]:
            raise ValueError("Altura incoherente")
        if row["special"] not in ("ninguno", "legendario", "mítico"):
            raise ValueError("Condición inválida")
        if row["evolutionStage"] not in ("sin evolución", "primera", "intermedia", "final"):
            raise ValueError("Etapa inválida")


def build(directory: Path) -> list[dict]:
    def table(name: str) -> list[dict[str, str]]:
        with (directory / f"{name}.csv").open(encoding="utf-8", newline="") as file:
            return list(csv.DictReader(file))

    def spanish(name: str) -> dict[str, str]:
        return {next(iter(r.values())): r["name"] for r in table(name + "_names")
                if r["local_language_id"] == "7"}

    names = spanish("pokemon_species")
    colors = spanish("pokemon_color")
    habitats = spanish("pokemon_habitat")
    habitats["9"] = "orilla del agua"
    types = spanish("type")
    species = {r["id"]: r for r in table("pokemon_species") if r["generation_id"] == "1"}
    base = {r["species_id"]: r for r in table("pokemon") if r["is_default"] == "1"}
    elements: dict[str, list[str]] = {}
    for r in sorted(table("pokemon_types"), key=lambda item: int(item["slot"])):
        if r["pokemon_id"] in species:
            elements.setdefault(r["pokemon_id"], []).append(types[r["type_id"]].lower())
    parents = {r["evolves_from_species_id"] for r in species.values()}
    result = []
    for key in sorted(species, key=int):
        row = species[key]
        if base[key]["id"] != key:
            raise ValueError("Forma base inesperada")
        height = int(base[key]["height"]) / 10
        if row["evolves_from_species_id"] in species:
            stage = "intermedia" if key in parents else "final"
        else:
            stage = "primera" if key in parents else "sin evolución"
        result.append(dict(id=int(key), name=names[key], types=elements[key],
                           colors=[colors[row["color_id"]].lower()],
                           shape=SHAPES[int(row["shape_id"]) - 1] if row["shape_id"] else None,
                           habitat=habitats.get(row["habitat_id"]), animals=[], traits=[],
                           heightMeters=height, size=size(height), evolutionStage=stage,
                           special="mítico" if row["is_mythical"] == "1" else
                           "legendario" if row["is_legendary"] == "1" else "ninguno"))
    validate(result)
    return result


if __name__ == "__main__":
    try:
        version = (CACHE / "revision").read_text(encoding="ascii").strip()
        rows = build(CACHE / version)
        DATA.mkdir(exist_ok=True)
        manifest = dict(schemaVersion=1, catalogVersion=version,
                        source=f"https://github.com/PokeAPI/pokeapi/tree/{version}/data/v2/csv",
                        prepared=date.today().isoformat(), status="technical-only", entries=rows)
        (DATA / "species.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                                           encoding="utf-8")
        print(f"{len(rows)} fichas técnicas validadas")
    except (ValueError, KeyError, IndexError, OSError) as exc:
        raise SystemExit(f"Error en las tablas: {exc}") from exc
