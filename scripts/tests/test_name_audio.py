import hashlib
import json
import struct
import wave
from pathlib import Path

import pytest

from assets.validate_name_audio import ROOT, validate
from assets.import_name_audio import prepare
from check_build import check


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


def test_distribution_permission_and_no_import_side_effects(tmp_path: Path) -> None:
    source = tmp_path / 'source'
    source.mkdir()
    sample(source)
    target = tmp_path / 'target'
    with pytest.raises(ValueError, match='autorización'):
        prepare(source, target)
    assert not target.exists()
    with pytest.raises(ValueError, match='autorización'):
        validate(source, distribution=True)
    packaged = tmp_path / 'package/art/names'
    packaged.mkdir(parents=True)
    (packaged / 'manifest.json').write_bytes((source / 'manifest.json').read_bytes())
    with pytest.raises(ValueError, match='autorización'):
        check(tmp_path / 'package')
    path = source / 'manifest.json'
    manifest = json.loads(path.read_text())
    manifest['distributionAuthorized'] = True
    manifest['permissionReference'] = ' '
    path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='autorización'):
        validate(source, distribution=True)
    manifest['permissionReference'] = 'Test fixture only; not a license for real voices'
    path.write_text(json.dumps(manifest))
    assert validate(source, distribution=True)['files'] == 1


def test_import_preserves_all_bytes_and_refuses_overwrite(tmp_path: Path) -> None:
    source = tmp_path / 'source'
    source.mkdir()
    first = sample(source)
    content = first.read_bytes()
    catalog = json.loads((ROOT / 'scripts/data/species.json').read_text(encoding='utf-8'))
    manifest = {
        'schemaVersion': 1, 'catalogVersion': catalog['catalogVersion'],
        'distributionAuthorized': True,
        'permissionReference': 'Synthetic test fixture only',
        'entries': [],
    }
    for row in catalog['entries']:
        filename = f"{row['id']:03}.wav"
        (source / filename).write_bytes(content)
        manifest['entries'].append({
            'id': row['id'], 'name': row['name'], 'file': filename,
            'sha256': hashlib.sha256(content).hexdigest(),
        })
    (source / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
    target = tmp_path / 'target'
    assert prepare(source, target)['files'] == 151
    assert (source / '151.wav').read_bytes() == (target / '151.wav').read_bytes()
    assert prepare(source, target)['files'] == 151
    manifest['permissionReference'] = 'Different test reference'
    (source / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
    with pytest.raises(ValueError, match='otra colección'):
        prepare(source, target)


def test_provisional_mvp_approval_does_not_claim_license(tmp_path: Path) -> None:
    sample(tmp_path)
    path = tmp_path / 'manifest.json'
    manifest = json.loads(path.read_text())
    manifest['distributionAuthorized'] = False
    manifest['permissionReference'] = ''
    manifest['mvpUseApproved'] = True
    manifest['mvpUseReference'] = ''
    path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='aprobación'):
        validate(tmp_path, distribution=True)
    manifest['mvpUseReference'] = 'Test fixture: explicit owner approval for MVP'
    path.write_text(json.dumps(manifest))
    assert validate(tmp_path, distribution=True)['files'] == 1
    assert json.loads(path.read_text())['distributionAuthorized'] is False
