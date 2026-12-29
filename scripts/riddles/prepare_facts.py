"""Export factual fields for local review independently of all artwork."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {
    "types": "Tipos", "colors": "Colores", "habitat": "Hábitat",
    "shape": "Forma", "heightMeters": "Altura en metros",
    "evolutionStage": "Etapa en la primera generación", "special": "Condición especial",
}


def extract(row: dict) -> dict:
    if type(row.get("id")) is not int or not isinstance(row.get("name"), str) or not row["name"].strip():
        raise ValueError("Identificador o nombre inválido")
    facts = []
    for key, label in FIELDS.items():
        value = row.get(key)
        if isinstance(value, list):
            value = ", ".join(value)
        if value is not None and value != "":
            facts.append(f"{label}: {value}")
    if not facts:
        raise ValueError("Ficha sin atributos")
    return dict(id=row["id"], name=row["name"], facts=". ".join(facts), reviewed=False)


def prepare(source: Path, target: Path) -> None:
    data = json.loads(source.read_text(encoding="utf-8"))
    rows = [extract(row) for row in data["entries"]]
    if [r["id"] for r in rows] != list(range(1, 152)):
        raise ValueError("Se requieren 151 IDs únicos y ordenados")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("x", encoding="utf-8") as output:
        json.dump(rows, output, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    try:
        prepare(ROOT / "data/species.json", ROOT / "tmp/input/reviewed-facts.json")
    except FileExistsError:
        raise SystemExit("Ya existe una copia para revisión. Se conserva intacta.") from None
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"Error al preparar los datos: {error}") from error
