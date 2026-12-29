import json
from pathlib import Path

import pytest

from riddles.prepare_facts import ROOT, extract, prepare


def test_facts_ignore_artwork() -> None:
    row = dict(id=1, name="Ficha", colors=["azul"], habitat=None)
    assert extract(row) == extract(dict(row, image="art/001.webp", alt="cuadrado rosa"))
    assert extract(row)["facts"] == "Colores: azul"


def test_review_is_preserved(tmp_path: Path) -> None:
    source = ROOT / "data/species.json"
    target = tmp_path / "review.json"
    prepare(source, target)
    rows = json.loads(target.read_text(encoding="utf-8"))
    assert len(rows) == 151 and all(not item["reviewed"] for item in rows)
    with pytest.raises(FileExistsError):
        prepare(source, target)
