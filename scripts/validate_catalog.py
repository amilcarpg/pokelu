"""Validate the original demo fixtures before bundling them."""
import json
from pathlib import Path
from xml.etree import ElementTree

FRONTEND = Path(__file__).resolve().parents[1] / "frontend"


def require(valid: bool, message: str) -> None:
    if not valid:
        raise ValueError(message)


def validate(data: dict, public: Path) -> None:
    require(isinstance(data, dict) and data.get("schemaVersion") == 1
            and data.get("catalogVersion") == "demo-1" and bool(data.get("source")),
            "Manifiesto de prueba inválido")
    rows = data.get("entries")
    require(isinstance(rows, list) and len(rows) == 3, "Demo incompleta")
    for index, row in enumerate(rows, 1):
        require(isinstance(row, dict) and type(row.get("id")) is int and row["id"] == index,
                "ID incorrecto o repetido")
        for key in ("name", "shape", "habitat", "evolutionStage", "special"):
            require(isinstance(row.get(key), str) and bool(row[key].strip()), key)
        for key in ("types", "animals", "traits", "colors"):
            values = row.get(key)
            require(isinstance(values, list) and bool(values)
                    and all(isinstance(v, str) and v.strip() for v in values), key)
        height = row.get("heightMeters")
        require(type(height) in (int, float) and height > 0, "Altura inválida")
        size = "pequeño" if height < 1 else "mediano" if height < 2 else "grande" if height < 5 else "gigante"
        require(row.get("size") == size, "Tamaño incoherente")
        require(row.get("image") == f"art/{index}.svg", "Ruta inválida")
        root = ElementTree.parse(public / row["image"]).getroot()
        require(root.tag == "{http://www.w3.org/2000/svg}svg", "SVG inválido")
        clues = row.get("riddles")
        require(isinstance(clues, list) and len(clues) == 3, "Faltan pistas")
        for clue, level in zip(clues, ("Fácil", "Intermedia", "Difícil")):
            require(isinstance(clue, dict) and clue.get("difficulty") == level, "Nivel inválido")
            text = clue.get("text")
            require(isinstance(text, str) and bool(text.strip())
                    and row["name"].casefold() not in text.casefold(), "Pista inválida")


def read_demo() -> dict:
    demo = json.loads((FRONTEND / "src/demo.json").read_text(encoding="utf-8"))
    clues = json.loads((FRONTEND / "src/demo-riddles.json").read_text(encoding="utf-8"))
    require(clues["schemaVersion"] == demo["schemaVersion"]
            and clues["catalogVersion"] == demo["catalogVersion"], "Versiones incompatibles")
    groups = {group["id"]: group["riddles"] for group in clues["entries"]}
    require(len(groups) == len(clues["entries"]) == len(demo["entries"]), "IDs de pistas inválidos")
    for row in demo["entries"]:
        row["riddles"] = groups.pop(row["id"], None)
    return demo


if __name__ == "__main__":
    try:
        validate(read_demo(), FRONTEND / "public")
    except (KeyError, TypeError, ValueError, OSError, ElementTree.ParseError) as error:
        raise SystemExit(f"Catálogo rechazado: {error}") from error
    print("Demo validada: 3 criaturas originales, 9 pistas.")
