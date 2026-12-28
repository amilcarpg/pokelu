"""Generate resumable drafts from reviewed, user-supplied facts. No runtime API."""
import json
import os
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
LEVELS = ("Fácil", "Intermedia", "Difícil")
MODEL = "mistral-small-latest"


def validate(name: str, clues: list[dict]) -> None:
    if not isinstance(clues, list) or len(clues) != 3:
        raise ValueError("Se requieren tres niveles")
    seen = set()
    for level, item in zip(LEVELS, clues):
        if not isinstance(item, dict) or item.get("difficulty") != level:
            raise ValueError("Nivel inválido")
        text = item.get("text")
        if (not isinstance(text, str) or not 12 <= len(text.strip()) <= 220
                or name.casefold() in text.casefold() or text.strip().casefold() in seen):
            raise ValueError("Pista repetida, inválida o con respuesta explícita")
        seen.add(text.strip().casefold())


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
    validate(facts["name"], clues)
    return dict(id=facts["id"], model=payload["model"], date=date.today().isoformat(),
                reviewed=False, riddles=clues)


def run() -> None:
    source = ROOT / "tmp/input/reviewed-facts.json"
    rows = json.loads(source.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or len(rows) != 151:
        raise ValueError("Se requieren 151 fichas revisadas")
    for i, row in enumerate(rows, 1):
        if (not isinstance(row, dict) or row.get("id") != i or row.get("reviewed") is not True
                or not all(isinstance(row.get(k), str) and row[k].strip() for k in ("name", "facts"))):
            raise ValueError(f"Ficha {i} pendiente de revisión")
    env = dotenv_values(ROOT.parent / ".env", encoding="utf-8-sig", interpolate=False)
    key = os.getenv("MISTRAL_API_KEY") or env.get("MISTRAL_API_KEY") or env.get("mistral")
    if not key:
        raise ValueError("Falta la clave local")
    out = ROOT / "tmp/drafts"
    out.mkdir(parents=True, exist_ok=True)
    for row in rows:
        facts = {k: row[k] for k in ("id", "name", "facts")}
        path = out / f"{row['id']:03}.json"
        if path.exists():
            draft = json.loads(path.read_text(encoding="utf-8"))
            if draft["facts"] != facts:
                raise ValueError(f"Revisar borrador desactualizado {path.name}")
            validate(row["name"], draft["riddles"])
            continue
        result = generate(facts, key)
        temporary = path.with_suffix(".part")
        temporary.write_text(json.dumps(dict(**result, facts=facts), ensure_ascii=False, indent=2),
                             encoding="utf-8")
        temporary.replace(path)


if __name__ == "__main__":
    try:
        run()
    except HTTPError as exc:
        raise SystemExit(f"Mistral devolvió HTTP {exc.code}. Reanuda después de revisar el acceso.") from None
    except (OSError, KeyError, TypeError, ValueError, IndexError) as exc:
        raise SystemExit(f"Generación detenida ({type(exc).__name__}). Revisa las fichas, el acceso y los borradores.") from None
