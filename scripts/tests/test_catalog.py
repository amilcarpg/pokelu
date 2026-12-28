from pathlib import Path

import pytest

from validate_catalog import FRONTEND, read_demo, validate


def test_demo() -> None:
    validate(read_demo(), FRONTEND / "public")


@pytest.mark.parametrize("field, value", [("id", 2), ("image", "../bad"), ("riddles", []),
                                         ("heightMeters", -1), ("colors", None)])
def test_invalid(field: str, value: object) -> None:
    demo = read_demo()
    demo["entries"][0][field] = value
    with pytest.raises(ValueError):
        validate(demo, FRONTEND / "public")


def test_missing(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        validate(read_demo(), tmp_path)
