import hashlib
import json
import struct
import wave
from pathlib import Path
from urllib.error import HTTPError

import pytest

from assets import riddle_audio as audio


def fixture(directory: Path) -> tuple[dict, dict]:
    plan = audio.expected_plan()
    row = next(row for row in plan['entries'] if row['pilot'])
    audio.save(directory / 'plan.json', plan)
    path = directory / row['file']
    with wave.open(str(path), 'wb') as output:
        output.setparams((1, 2, 22050, 0, 'NONE', 'not compressed'))
        output.writeframes(struct.pack('<22050h', *([1000, -1000] * 11025)))
    manifest = {
        'schemaVersion': 1, 'catalogVersion': plan['catalogVersion'],
        'sourceSha256': plan['sourceSha256'], 'strategy': '50/50',
        'voice': 'Microsoft Sabina Desktop', 'culture': 'es-MX', 'rate': -1,
        'sampleRate': 22050, 'channels': 1, 'sampleWidth': 2,
        'entries': [{**row, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'listeningReviewed': False}],
    }
    audio.save(directory / 'manifest.json', manifest)
    return plan, manifest


def test_plan_balanced_unique_and_source_unchanged() -> None:
    before = audio.SOURCE.read_bytes()
    plan = audio.expected_plan()
    rows = plan['entries']
    assert len(rows) == len({row['key'] for row in rows}) == 453
    assert sum(row['reviewer'] == 'Codex' for row in rows) == 227
    assert sum(row['reviewer'] == 'Mistral' for row in rows) == 226
    assert {row['key'] for row in rows if row['pilot']} == {'001-easy', '007-medium', '025-hard'}
    assert audio.SOURCE.read_bytes() == before
    for row in rows:
        assert row['textSha256'] == audio.sha256(row['text'].encode('utf-8'))


def test_plan_rejects_missing_ids_and_levels(tmp_path: Path) -> None:
    source = json.loads(audio.SOURCE.read_text(encoding='utf-8'))
    path = tmp_path / 'source.json'
    source['entries'][1]['id'] = 1
    audio.save(path, source)
    with pytest.raises(ValueError, match='IDs'):
        audio.expected_plan(path)
    source['entries'][1]['id'] = 2
    source['entries'][0]['riddles'].pop()
    audio.save(path, source)
    with pytest.raises(ValueError, match='Niveles'):
        audio.expected_plan(path)


def test_source_fingerprint_is_portable_between_windows_and_linux(tmp_path: Path) -> None:
    content = audio.SOURCE.read_bytes().replace(b'\r\n', b'\n')
    unix = tmp_path / 'unix.json'
    windows = tmp_path / 'windows.json'
    unix.write_bytes(content)
    windows.write_bytes(content.replace(b'\n', b'\r\n'))
    assert audio.expected_plan(unix) == audio.expected_plan(windows)


def test_integrity_incomplete_and_corrupted_audio(tmp_path: Path) -> None:
    _, manifest = fixture(tmp_path)
    assert audio.validate(tmp_path) == {'files': 1, 'bytes': 44144, 'seconds': 1.0}
    with pytest.raises(ValueError, match='incompleta'):
        audio.validate(tmp_path, complete=True)
    (tmp_path / manifest['entries'][0]['file']).write_bytes(b'corrupted')
    with pytest.raises(ValueError, match='modificado'):
        audio.validate(tmp_path)


@pytest.mark.parametrize('field,value', [
    ('file', '../001-easy.wav'), ('difficulty', 'otro'),
    ('text', 'Texto cambiado'), ('reviewer', 'Mistral'),
])
def test_rejects_changed_text_identity_path_or_assignment(tmp_path: Path, field: str, value: str) -> None:
    _, manifest = fixture(tmp_path)
    manifest['entries'][0][field] = value
    audio.save(tmp_path / 'manifest.json', manifest)
    with pytest.raises(ValueError, match='desactualizados'):
        audio.validate(tmp_path)


def test_duplicate_unregistered_and_silent_audio(tmp_path: Path) -> None:
    _, manifest = fixture(tmp_path)
    manifest['entries'].append(manifest['entries'][0])
    audio.save(tmp_path / 'manifest.json', manifest)
    with pytest.raises(ValueError, match='duplicada'):
        audio.validate(tmp_path)
    manifest['entries'].pop()
    audio.save(tmp_path / 'manifest.json', manifest)
    unknown = tmp_path / 'unknown.wav'
    unknown.write_bytes(b'unknown')
    with pytest.raises(ValueError, match='sin registro'):
        audio.validate(tmp_path)
    unknown.unlink()
    path = tmp_path / manifest['entries'][0]['file']
    with wave.open(str(path), 'wb') as output:
        output.setparams((1, 2, 22050, 0, 'NONE', 'not compressed'))
        output.writeframes(b'\0' * 44100)
    manifest['entries'][0]['sha256'] = audio.sha256(path.read_bytes())
    audio.save(tmp_path / 'manifest.json', manifest)
    with pytest.raises(ValueError, match='demasiado bajo'):
        audio.validate(tmp_path)


def test_changed_plan_and_voice_rejected(tmp_path: Path) -> None:
    plan, manifest = fixture(tmp_path)
    manifest['rate'] = 0
    audio.save(tmp_path / 'manifest.json', manifest)
    with pytest.raises(ValueError, match='voz'):
        audio.validate(tmp_path)
    plan['entries'][0]['text'] = 'Changed'
    audio.save(tmp_path / 'plan.json', plan)
    with pytest.raises(ValueError, match='Plan desactualizado'):
        audio.load_plan(tmp_path)


def test_private_output_and_idempotent_prepare(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(audio, 'ROOT', tmp_path)
    directory = tmp_path / 'scripts/tmp/riddles'
    assert audio.prepare(directory) == audio.prepare(directory)
    before = (directory / 'plan.json').read_bytes()
    plan = audio.load_plan(directory)
    plan['strategy'] = 'changed'
    audio.save(directory / 'plan.json', plan)
    with pytest.raises(ValueError, match='ha cambiado'):
        audio.prepare(directory)
    assert (directory / 'plan.json').read_bytes() != before
    with pytest.raises(ValueError, match='scripts/tmp'):
        audio.prepare(tmp_path / 'public')


def test_review_strict_schema_and_resumption(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(audio, 'ROOT', tmp_path)
    directory = tmp_path / 'scripts/tmp/riddles'
    audio.prepare(directory)
    row = next(row for row in audio.load_plan(directory)['entries'] if row['pilot'] and row['reviewer'] == 'Mistral')
    review = {field: row[field] for field in ('key', 'textSha256', 'reviewer')}
    review.update(issues=[], humanApproved=False)
    audio.check_review(review, row)
    audio.save(directory / 'reviews' / (row['key'] + '.json'), review)
    monkeypatch.setattr(audio, 'urlopen', lambda *_args, **_kwargs: pytest.fail('No repetir consultas revisadas'))
    assert audio.review_mistral(directory) == {'newReviews': 0, 'promptTokens': 0, 'completionTokens': 0}
    review['textSha256'] = 'changed'
    with pytest.raises(ValueError, match='desactualizada'):
        audio.check_review(review, row)


def test_provider_response_saved_without_rewriting_text(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(audio, 'ROOT', tmp_path)
    monkeypatch.setenv('MISTRAL_API_KEY', 'test-only')
    directory = tmp_path / 'scripts/tmp/riddles'
    audio.prepare(directory)
    before = audio.SOURCE.read_bytes()
    calls = []

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def read(self):
            return json.dumps({
                'model': audio.MODEL,
                'choices': [{'message': {'content': '{"issues": []}'}}],
                'usage': {'prompt_tokens': 10, 'completion_tokens': 5},
            }).encode()

    def provider(request, timeout):
        calls.append(json.loads(request.data))
        assert timeout == 30
        return Response()

    monkeypatch.setattr(audio, 'urlopen', provider)
    assert audio.review_mistral(directory) == {'newReviews': 1, 'promptTokens': 10, 'completionTokens': 5}
    assert len(calls) == 1
    assert audio.SOURCE.read_bytes() == before
    assert audio.review_mistral(directory)['newReviews'] == 0


def test_provider_failure_preserves_pending_work(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(audio, 'ROOT', tmp_path)
    monkeypatch.setenv('MISTRAL_API_KEY', 'test-only')
    directory = tmp_path / 'scripts/tmp/riddles'
    audio.prepare(directory)

    def provider(*_args, **_kwargs):
        raise HTTPError('https://example.test', 429, 'quota', {}, None)

    monkeypatch.setattr(audio, 'urlopen', provider)
    with pytest.raises(HTTPError):
        audio.review_mistral(directory)
    assert not (directory / 'reviews').exists()
