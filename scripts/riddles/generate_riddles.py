"""Generate resumable drafts from reviewed, user-supplied facts. No runtime API."""
import argparse
import json
import os
import unicodedata
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
LEVELS = ("Fácil", "Intermedia", "Difícil")
MODEL = os.getenv("MISTRAL_MODEL", "ministral-8b-latest")


def normalize(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", text.casefold()) if c.isalnum())


def validate(name: str, clues: list[dict]) -> None:
    if not isinstance(clues, list) or len(clues) != 3:
        raise ValueError("Se requieren tres niveles")
    seen = set()
    for level, item in zip(LEVELS, clues):
        if not isinstance(item, dict) or set(item) != {"difficulty", "text"} or item["difficulty"] != level:
            raise ValueError("Nivel inválido")
        text = item.get("text")
        if (not isinstance(text, str) or not 12 <= len(text.strip()) <= 220
                or not normalize(text) or normalize(name) in normalize(text) or normalize(text) in seen):
            raise ValueError("Pista repetida, inválida o con respuesta explícita")
        seen.add(normalize(text))


def generate(facts: dict, key: str) -> dict:
    prompt = ("Escribe tres adivinanzas infantiles originales en español solo con estos datos. "
              "No incluyas el nombre ni el número. No inventes rasgos. Aumenta la dificultad. "
              "Responde un objeto JSON con riddles, una lista de objetos con difficulty y text. "
              "En orden Fácil, Intermedia, Difícil. Máximo 220 caracteres por pista. Datos: "
              + json.dumps(facts, ensure_ascii=False))
    body = dict(model=MODEL, messages=[dict(role="user", content=prompt)],
                response_format=dict(type="json_object"), max_tokens=600)
    request = Request("https://api.mistral.ai/v1/chat/completions", data=json.dumps(body).encode(),
                      headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    with urlopen(request, timeout=60) as response:
        payload = json.load(response)
    clues = json.loads(payload["choices"][0]["message"]["content"])["riddles"]
    if isinstance(clues, list):
        for clue, level in zip(clues, LEVELS):
            if isinstance(clue, dict) and isinstance(clue.get("difficulty"), str):
                if normalize(clue["difficulty"]) == normalize(level):
                    clue["difficulty"] = level
    validate(facts["name"], clues)
    return dict(id=facts["id"], model=payload["model"], date=date.today().isoformat(),
                reviewed=False, riddles=clues)


def load_rows(source: Path) -> list[dict]:
    rows = json.loads(source.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or len(rows) != 151:
        raise ValueError("Se requieren 151 fichas")
    for i, row in enumerate(rows, 1):
        if (not isinstance(row, dict) or type(row.get("id")) is not int or row["id"] != i
                or not isinstance(row.get("reviewed"), bool)
                or not all(isinstance(row.get(k), str) and row[k].strip() for k in ("name", "facts"))):
            raise ValueError(f"Ficha {i} inválida")
    return rows


def local_key() -> str:
    env = dotenv_values(ROOT.parent / ".env", encoding="utf-8-sig", interpolate=False)
    key = os.getenv("MISTRAL_API_KEY") or env.get("MISTRAL_API_KEY") or env.get("mistral")
    if not key:
        raise ValueError("Falta la clave local")
    return key


def check_draft(draft: dict, facts: dict) -> None:
    if (not isinstance(draft, dict) or draft.get("facts") != facts or draft.get("id") != facts["id"]
            or not isinstance(draft.get("reviewed"), bool)
            or not isinstance(draft.get("model"), str) or not draft["model"].strip()):
        raise ValueError(f"Borrador inválido o desactualizado para ID {facts['id']}")
    date.fromisoformat(draft["date"])
    validate(facts["name"], draft["riddles"])


def save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".part")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def run(action: str, root: Path, limit: int = 151) -> None:
    rows = load_rows(root / "tmp/input/reviewed-facts.json")
    out = root / "tmp/drafts"
    pending = []
    approved = []
    reviewed = sum(row["reviewed"] for row in rows)
    for row in rows:
        facts = {k: row[k] for k in ("id", "name", "facts")}
        path = out / f"{row['id']:03}.json"
        if not path.exists():
            if row["reviewed"]:
                pending.append((path, facts))
            continue
        draft = json.loads(path.read_text(encoding="utf-8"))
        check_draft(draft, facts)
        if row["reviewed"] and draft["reviewed"]:
            approved.append({k: draft[k] for k in ("id", "model", "date", "riddles")})

    print(f"Fichas revisadas {reviewed}/151 | Fichas listas para generar {len(pending)} "
          f"| Pistas revisadas {3 * len(approved)}/453")
    if action == "estado":
        return
    if action == "exportar":
        if len(approved) != 151:
            raise ValueError("Faltan revisiones de fichas o borradores")
        texts = {normalize(c["text"]) for entry in approved for c in entry["riddles"]}
        if len(texts) != 453:
            raise ValueError("Hay pistas repetidas entre fichas")
        target = root / "data/riddles.json"
        if target.exists():
            previous = json.loads(target.read_text(encoding="utf-8"))
            if previous["entries"] == approved:
                print("El conjunto exportado está actualizado.")
                return
            raise ValueError("El conjunto cambió. Conserva la versión anterior antes de exportar otra.")
        save(target, {"schemaVersion": 1, "entries": approved})
        print("Exportadas 453 pistas revisadas en scripts/data/riddles.json")
        return
    if action != "generar" or not 1 <= limit <= 151:
        raise ValueError("Acción o límite inválido")
    if not pending:
        print("No hay fichas revisadas sin borrador. No se llamó a Mistral.")
        return
    key = local_key()
    for path, facts in pending[:limit]:
        print(f"Generando {path.name}", flush=True)
        draft = dict(**generate(facts, key), facts=facts)
        check_draft(draft, facts)
        save(path, draft)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gestiona las adivinanzas de Poke Lu V1.")
    parser.add_argument("accion", choices=["estado", "generar", "exportar"], nargs="?", default="estado")
    parser.add_argument("--limite", type=int, help="Máximo de fichas nuevas por lote (1 a 151)")
    args = parser.parse_args()
    if args.limite is not None and (args.accion != "generar" or not 1 <= args.limite <= 151):
        parser.error("Usa --limite de 1 a 151 solo con generar")
    try:
        run(args.accion, ROOT, args.limite or 151)
    except HTTPError as exc:
        raise SystemExit(f"Mistral devolvió HTTP {exc.code}. Reanuda después de revisar el acceso.") from None
    except FileNotFoundError:
        raise SystemExit("Faltan las fichas locales. Ejecuta primero prepare_facts.py.") from None
    except ValueError as exc:
        raise SystemExit(str(exc) if type(exc) is ValueError else "Formato de datos inválido") from None
    except (OSError, KeyError, TypeError, IndexError) as exc:
        raise SystemExit(f"Generación detenida ({type(exc).__name__}). Revisa las fichas, el acceso y los borradores.") from None
