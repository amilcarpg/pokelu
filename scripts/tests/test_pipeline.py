import json
from pathlib import Path

import pytest
from PIL import Image

from assets.optimize_images import optimize, prepare
from catalog.build_catalog import DATA, size, validate
from riddles.generate_riddles import validate as check_clues
from validate_catalog import read_demo


def test_metadata() -> None:
    dataset = json.loads((DATA / "species.json").read_text(encoding="utf-8"))
    rows = dataset["entries"]
    validate(rows)
    assert len(rows) == 151
    assert all("image" not in entry for entry in rows)
    assert {row["special"] for row in rows} == {"ninguno", "legendario", "mítico"}
    assert all(row["evolutionStage"] in {"primera","intermedia","final","sin evolución"} for row in rows)
    with pytest.raises(ValueError):
        validate(rows[:-1])


def test_boundaries() -> None:
    assert [size(n) for n in (0.9, 1, 2, 5)] == ["pequeño", "mediano", "grande", "gigante"]


def test_local_webp(tmp_path: Path) -> None:
    source = tmp_path / "fixture.png"
    output = tmp_path / "fixture.webp"
    image = Image.new("RGBA", (800, 800))
    image.paste("pink", (200, 200, 600, 600))
    image.save(source)
    optimize(source, output)
    with Image.open(output) as result:
        assert result.width == 640 and result.mode == "RGBA"
    (tmp_path / "permissions.json").write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError):
        prepare(tmp_path, tmp_path / "output")


def test_unreviewed_clues() -> None:
    entry = read_demo()["entries"][0]
    check_clues(entry["name"], entry["riddles"])
    entry["riddles"][1]["text"] = "Me llamo " + entry["name"]
    with pytest.raises(ValueError):
        check_clues(entry["name"], entry["riddles"])
