import copy
from pathlib import Path

import pytest

from assets import riddle_audio as audio
from assets.validate_riddle_audio import mp3_seconds, validate
from assets.review_riddle_batch import records_for


def mp3() -> bytes:
    # Structural fixture only; not an audible recording or a voice permission.
    header = ((0x7FF << 21) | (2 << 19) | (1 << 17) | (1 << 16) | (4 << 12) | (3 << 6)).to_bytes(4, 'big')
    frame = header + b'\x01' * (72000 * 32 // 22050 - 4)
    return frame * 20


def collection(directory: Path) -> dict:
    plan = audio.expected_plan()
    content = mp3()
    rows = []
    for row in plan['entries']:
        file = row['key'] + '.mp3'
        (directory / file).write_bytes(content)
        record = {field: row[field] for field in ('id', 'difficulty', 'key', 'textSha256', 'reviewer')}
        record.update(file=file, sha256=audio.sha256(content), sourceWavSha256='0' * 64,
                      seconds=round(mp3_seconds(content), 3), listeningReviewed=False,
                      textReview={'key': row['key'], 'reviewer': row['reviewer'], 'textSha256': row['textSha256'], 'issues': [], 'humanApproved': False})
        rows.append(record)
    manifest = {
        'schemaVersion': 1, 'sourceSha256': plan['sourceSha256'], 'catalogVersion': plan['catalogVersion'],
        'voice': 'Microsoft Sabina Desktop', 'culture': 'es-MX', 'rate': -1, 'playbackRate': 1.25,
        'format': 'mp3', 'sampleRate': 22050, 'bitRate': 32000, 'channels': 1, 'strategy': '50/50',
        'mvpUseApproved': True, 'mvpUseReference': 'Synthetic structural test fixture only', 'entries': rows,
    }
    audio.save(directory / 'manifest.json', manifest)
    return manifest


def test_mp3_frames_truncation_wrong_format_and_empty() -> None:
    content = mp3()
    assert mp3_seconds(content) == pytest.approx(20 * 576 / 22050)
    for broken in (b'', content[:-1], b'ID3' + content, b'\x00' + content[1:]):
        with pytest.raises(ValueError):
            mp3_seconds(broken)


def test_complete_collection_and_integrity(tmp_path: Path) -> None:
    manifest = collection(tmp_path)
    assert validate(tmp_path)['files'] == 453
    file = tmp_path / manifest['entries'][0]['file']
    file.write_bytes(file.read_bytes()[:-1])
    with pytest.raises(ValueError, match='modificada'):
        validate(tmp_path)


@pytest.mark.parametrize('field,value', [('playbackRate', 25), ('bitRate', 48000), ('sourceSha256', 'changed')])
def test_wrong_speed_format_and_source_rejected(tmp_path: Path, field: str, value) -> None:
    manifest = collection(tmp_path)
    manifest[field] = value
    audio.save(tmp_path / 'manifest.json', manifest)
    with pytest.raises(ValueError, match='Manifiesto'):
        validate(tmp_path)


def test_permission_path_missing_files_and_stale_review(tmp_path: Path) -> None:
    manifest = collection(tmp_path)
    original = copy.deepcopy(manifest)
    manifest['mvpUseApproved'] = False
    audio.save(tmp_path / 'manifest.json', manifest)
    with pytest.raises(ValueError, match='aprobación'):
        validate(tmp_path)
    manifest = copy.deepcopy(original)
    manifest['entries'][0]['file'] = '../bad.mp3'
    audio.save(tmp_path / 'manifest.json', manifest)
    with pytest.raises(ValueError, match='ruta'):
        validate(tmp_path)
    manifest = copy.deepcopy(original)
    manifest['entries'][0]['textReview']['textSha256'] = 'changed'
    audio.save(tmp_path / 'manifest.json', manifest)
    with pytest.raises(ValueError, match='editorial'):
        validate(tmp_path)
    manifest = copy.deepcopy(original)
    manifest['entries'].pop()
    audio.save(tmp_path / 'manifest.json', manifest)
    with pytest.raises(ValueError, match='453'):
        validate(tmp_path)


def test_batch_review_exact_keys_and_no_rewrites() -> None:
    rows = [row for row in audio.expected_plan()['entries'] if row['reviewer'] == 'Mistral'][:2]
    answer = {'reviews': [{'key': row['key'], 'issues': []} for row in rows]}
    records = records_for(answer, rows, 'test-request', 'test-model')
    assert len(records) == 2
    assert all(record['humanApproved'] is False and 'text' not in record for record in records)
    with pytest.raises(ValueError, match='incompleta'):
        records_for({'reviews': answer['reviews'][:1]}, rows, 'test-request', 'test-model')
    with pytest.raises(ValueError, match='duplicada'):
        records_for({'reviews': [answer['reviews'][0]] * 2}, rows, 'test-request', 'test-model')
    with pytest.raises(ValueError, match='inválida'):
        records_for({'reviews': [{'key': rows[0]['key'], 'issues': [], 'text': 'rewritten'}]}, rows, 'test-request', 'test-model')
