import json
from pathlib import Path
from unittest.mock import Mock

import pytest

from riddles import generate_riddles as tool


def mock_generation(facts: dict, key: str) -> dict:
    return dict(id=facts["id"], model="prueba", date="2026-12-28", reviewed=False,
                riddles=[dict(difficulty=level, text=f"Pista ficticia {level} del registro {facts['id']}")
                         for level in tool.LEVELS])


def test_local_workflow(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    source = tmp_path / "tmp/input/reviewed-facts.json"
    source.parent.mkdir(parents=True)
    rows = [dict(id=i, name=f"Objeto {i}", facts="Forma cuadrada", reviewed=False)
            for i in range(1, 152)]
    source.write_text(json.dumps(rows), encoding="utf-8")
    key = Mock(return_value="test")
    monkeypatch.setattr(tool, "local_key", key)
    generate = Mock(side_effect=mock_generation)
    monkeypatch.setattr(tool, "generate", generate)
    tool.run("estado", tmp_path)
    tool.run("generar", tmp_path)
    key.assert_not_called()
    for row in rows:
        row["reviewed"] = True
    source.write_text(json.dumps(rows), encoding="utf-8")
    tool.run("generar", tmp_path, 2)
    assert generate.call_count == 2
    generate.side_effect = TimeoutError
    with pytest.raises(TimeoutError):
        tool.run("generar", tmp_path)
    generate.side_effect = mock_generation
    tool.run("generar", tmp_path)
    assert [c.args[0]["id"] for c in generate.call_args_list] == [1, 2, 3, *range(3, 152)]
    tool.run("generar", tmp_path)
    assert generate.call_count == 152
    target = tmp_path / "data/riddles.json"
    with pytest.raises(ValueError, match="Faltan revisiones"):
        tool.run("exportar", tmp_path)
    assert not target.exists()
    for file in (tmp_path / "tmp/drafts").glob("*.json"):
        draft = json.loads(file.read_text(encoding="utf-8"))
        draft["reviewed"] = True
        tool.save(file, draft)
    tool.run("exportar", tmp_path)
    data = json.loads(target.read_text(encoding="utf-8"))
    assert sum(len(row["riddles"]) for row in data["entries"]) == 453
    assert all(set(row) == {"id", "model", "date", "riddles"} for row in data["entries"])
    data["version"] = "1.0"
    tool.save(target, data)
    tool.run("exportar", tmp_path)
    assert json.loads(target.read_text(encoding="utf-8")) == data
    rows[0]["facts"] = "Ficha corregida"
    source.write_text(json.dumps(rows), encoding="utf-8")
    with pytest.raises(ValueError, match="desactualizado"):
        tool.run("exportar", tmp_path)


def test_cp04_text_collection() -> None:
    data = json.loads((tool.ROOT / "data/riddles.json").read_text(encoding="utf-8"))
    catalog = json.loads((tool.ROOT / "data/species.json").read_text(encoding="utf-8"))
    assert data["catalogVersion"] == catalog["catalogVersion"]
    assert len(data["entries"]) == 151
    texts = set()
    for row, source in zip(data["entries"], catalog["entries"], strict=True):
        assert row["id"] == source["id"]
        assert row["model"] and tool.date.fromisoformat(row["date"])
        tool.validate(source["name"], row["riddles"])
        texts.update(tool.normalize(clue["text"]) for clue in row["riddles"])
    assert len(texts) == 453
