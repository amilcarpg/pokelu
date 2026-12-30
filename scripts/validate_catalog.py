"""Validate the local catalog before bundling. Demo helpers remain test fixtures."""
import json
import unicodedata
import wave
from pathlib import Path
from xml.etree import ElementTree
from catalog.build_catalog import DATA, validate as validate_species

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


def validate_release() -> None:
    riddles = FRONTEND / 'src/assets/riddles'
    if riddles.exists():
        from assets.validate_riddle_audio import validate as validate_riddle_audio
        validate_riddle_audio(riddles)
    from assets.validate_effects import validate as validate_effects
    validate_effects(FRONTEND / 'public/art/effects')
    names = FRONTEND / 'src/assets/names'
    if names.exists():
        from assets.validate_name_audio import validate as validate_names
        validate_names(names, complete=True, distribution=True)
    def normalized(text: str) -> str:
        return "".join(c for c in unicodedata.normalize("NFKD", text.casefold()) if c.isalnum())

    catalog = json.loads((DATA / "species.json").read_text(encoding="utf-8"))
    clues = json.loads((DATA / "riddles.json").read_text(encoding="utf-8"))
    labels = json.loads((FRONTEND / "src/labels.json").read_text(encoding="utf-8"))
    art = FRONTEND / "src/assets/pokemon"
    meta = json.loads((art / "metadata.json").read_text(encoding="utf-8"))
    square = (DATA.parent / "assets/square.webp").read_bytes()
    require(catalog["schemaVersion"] == clues["schemaVersion"] == 1
            and catalog["catalogVersion"] == clues["catalogVersion"], "Versiones incompatibles")
    validate_species(catalog["entries"])
    groups = {r["id"]: r["riddles"] for r in clues["entries"]}
    require(len(groups) == len(clues["entries"]) == len(labels) == 151, "Colección incompleta")
    texts = set()
    for row, label in zip(catalog["entries"], labels, strict=True):
        i = row["id"]
        require(i == label["id"] and row["name"] == label["name"], f"ID o nombre incorrecto {i}")
        for field in ("animals", "traits"):
            require(isinstance(label[field], list) and all(isinstance(v, str) and v for v in label[field]), field)
        image = (art / f"{i:03}.webp").read_bytes()
        require(image[:4] == b"RIFF" and image[8:12] == b"WEBP"
                and int.from_bytes(image[4:8], "little") + 8 == len(image), f"WebP inválido {i}")
        if meta["provisional"]:
            require(image == square, f"Imagen {i} sin registro de autorización")
        else:
            from hashlib import sha256
            require(meta["files"][str(i)] == sha256(image).hexdigest(), f"Imagen sin verificar {i}")
        require(len(groups[i]) == 3 and {c["difficulty"] for c in groups[i]} ==
                {"Fácil", "Intermedia", "Difícil"}, f"Niveles incompletos {i}")
        for clue in groups[i]:
            key = normalized(clue["text"])
            require(bool(key) and normalized(row["name"]) not in key and key not in texts,
                    f"Pista incorrecta {i}")
            texts.add(key)


if __name__ == "__main__":
    try:
        validate_release()
    except (KeyError, TypeError, ValueError, OSError, wave.Error, ElementTree.ParseError) as error:
        raise SystemExit(f"Catálogo rechazado: {error}") from error
    print("Catálogo validado: 151 especies, 151 WebP y 453 adivinanzas.")
