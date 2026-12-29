from pathlib import Path

from PIL import Image

from assets.create_squares import ART, TEMPLATE, create


def test_square_art() -> None:
    files = sorted(ART.glob("*.webp"))
    assert [f.name for f in files] == [f"{i:03}.webp" for i in range(1, 152)]
    for path in files:
        with Image.open(path) as image:
            assert image.format == "WEBP" and image.mode == "RGBA"
            assert image.getextrema()[3] == (0, 255)


def test_copies_identical_template(tmp_path: Path) -> None:
    assert create(tmp_path) == 151
    assert {path.read_bytes() for path in tmp_path.glob("*.webp")} == {TEMPLATE.read_bytes()}


def test_preserves_replacements(tmp_path: Path) -> None:
    (tmp_path / "001.webp").write_bytes(b"existing")
    assert create(tmp_path) == 150
    assert create(tmp_path) == 0
    assert (tmp_path / "001.webp").read_bytes() == b"existing"
