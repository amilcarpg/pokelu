import hashlib
import json
import struct
import wave
from pathlib import Path

import pytest

from assets.validate_name_audio import ROOT, validate


def sample(directory: Path) -> Path:
    target = directory / '001.wav'
    with wave.open(str(target), 'wb') as audio:
        audio.setparams((1, 2, 22050, 0, 'NONE', 'not compressed'))
        audio.writeframes(struct.pack('<22050h', *([1000, -1000] * 11025)))
    catalog = json.loads((ROOT / 'scripts/data/species.json').read_text(encoding='utf-8'))
    manifest = {
        'schemaVersion': 1, 'catalogVersion': catalog['catalogVersion'],
        'entries': [{'id': 1, 'name': catalog['entries'][0]['name'], 'file': '001.wav',
                     'sha256': hashlib.sha256(target.read_bytes()).hexdigest()}],
    }
    (directory / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
    return target


def test_complete_and_corruption(tmp_path: Path) -> None:
    target = sample(tmp_path)
    assert validate(tmp_path)['files'] == 1
    with pytest.raises(ValueError, match='incompleta'):
        validate(tmp_path, complete=True)
    target.write_bytes(b'corrupted')
    with pytest.raises(ValueError, match='modificado'):
        validate(tmp_path)


def test_path_and_identity(tmp_path: Path) -> None:
    sample(tmp_path)
    path = tmp_path / 'manifest.json'
    manifest = json.loads(path.read_text())
    manifest['entries'][0]['file'] = '../001.wav'
    path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='ruta'):
        validate(tmp_path)
