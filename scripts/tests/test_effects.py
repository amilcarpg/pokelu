import hashlib
import json
import struct
import wave
from pathlib import Path

import pytest

from assets.validate_effects import validate


def test_effect_integrity_and_silence(tmp_path: Path) -> None:
    rows = []
    for name in ('tap', 'reveal'):
        path = tmp_path / (name + '.wav')
        with wave.open(str(path), 'wb') as audio:
            audio.setparams((1, 2, 24000, 0, 'NONE', 'not compressed'))
            audio.writeframes(struct.pack('<2400h', *([1000, -1000] * 1200)))
        rows.append({'name': name, 'file': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
    manifest = {'schemaVersion': 1, 'mvpUseApproved': True, 'mvpUseReference': 'Test fixture only', 'entries': rows}
    (tmp_path / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
    assert validate(tmp_path)['files'] == 2
    (tmp_path / 'tap.wav').write_bytes(b'corrupt')
    with pytest.raises(ValueError, match='modificado'):
        validate(tmp_path)
    with wave.open(str(tmp_path / 'tap.wav'), 'wb') as audio:
        audio.setparams((1, 2, 24000, 0, 'NONE', 'not compressed'))
        audio.writeframes(bytes(4800))
    rows[0]['sha256'] = hashlib.sha256((tmp_path / 'tap.wav').read_bytes()).hexdigest()
    (tmp_path / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
    with pytest.raises(ValueError, match='silencioso'):
        validate(tmp_path)
