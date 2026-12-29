"""Import existing name recordings approved for release or provisional MVP use."""
from __future__ import annotations

import argparse
import json
import shutil
import tempfile
import wave
from pathlib import Path

try:
    from assets.validate_name_audio import ROOT, validate
except ModuleNotFoundError:
    from validate_name_audio import ROOT, validate

TARGET = ROOT / 'frontend/src/assets/names'


def prepare(source: Path, target: Path = TARGET) -> dict[str, int | float]:
    result = validate(source, complete=True, distribution=True)
    if target.exists():
        validate(target, complete=True, distribution=True)
        expected = ['manifest.json', *(f'{identifier:03}.wav' for identifier in range(1, 152))]
        if all((source / file).read_bytes() == (target / file).read_bytes() for file in expected):
            return result
        raise ValueError('Ya existe otra colección de audio; conservarla y revisar antes de reemplazar')
    target.parent.mkdir(parents=True, exist_ok=True)
    # Build a complete sibling before moving it into place. Existing assets remain intact.
    with tempfile.TemporaryDirectory(prefix='name-audio-', dir=target.parent) as staging:
        staged = Path(staging) / 'names'
        staged.mkdir()
        for file in ['manifest.json', *(f'{identifier:03}.wav' for identifier in range(1, 152))]:
            shutil.copyfile(source / file, staged / file)
        validate(staged, complete=True, distribution=True)
        staged.rename(target)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.source), ensure_ascii=False))
    except (OSError, ValueError, KeyError, TypeError, wave.Error) as error:
        raise SystemExit(f'Importación rechazada: {error}') from error
