from pathlib import Path

import pytest

from assets.create_squares import create, TEMPLATE
from assets.import_art import replace_set
from validate_catalog import validate_release


def test_release() -> None:
    validate_release()


def test_no_partial_replacement(tmp_path: Path) -> None:
    active = tmp_path / "current"
    create(active)
    (active / "metadata.json").write_text("{}", encoding="utf-8")
    (active / "001.webp").write_bytes(b"previous")
    source = tmp_path / "input"
    source.mkdir()
    (source / "permissions.json").write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError):
        replace_set(active, source, tmp_path / "backups")
    assert (active / "001.webp").read_bytes() == b"previous"
    backup = replace_set(active, source, tmp_path / "backups", squares=True)
    assert (backup / "001.webp").read_bytes() == b"previous"
    assert (active / "001.webp").read_bytes() == TEMPLATE.read_bytes()
