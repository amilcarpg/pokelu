"""Compress reviewed local Sabina recordings and import a complete MVP collection."""
from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

try:
    from assets.riddle_audio import DEFAULT, ROOT, check_review, load_plan, save, sha256, validate as validate_wav
    from assets.validate_riddle_audio import mp3_seconds, validate
except ModuleNotFoundError:
    from riddle_audio import DEFAULT, ROOT, check_review, load_plan, save, sha256, validate as validate_wav
    from validate_riddle_audio import mp3_seconds, validate

ENCODED = ROOT / 'scripts/tmp/voices/riddles-mp3'
TARGET = ROOT / 'frontend/src/assets/riddles'


def prepare() -> dict[str, int | float]:
    validate_wav(DEFAULT, complete=True)
    plan = load_plan(DEFAULT)
    wav_manifest = json.loads((DEFAULT / 'manifest.json').read_text(encoding='utf-8-sig'))
    wave_rows = {row['key']: row for row in wav_manifest['entries']}
    reviews = {}
    for row in plan['entries']:
        review = json.loads((DEFAULT / 'reviews' / (row['key'] + '.json')).read_text(encoding='utf-8'))
        check_review(review, row)
        reviews[row['key']] = review
    encoder = shutil.which('ffmpeg')
    if encoder is None:
        raise ValueError('Falta ffmpeg local; no es una dependencia del juego')
    ENCODED.mkdir(parents=True, exist_ok=True)
    manifest = {
        'schemaVersion': 1, 'catalogVersion': plan['catalogVersion'], 'sourceSha256': plan['sourceSha256'],
        'sourceHashNormalization': 'LF',
        'originalSourceFileSha256': wav_manifest.get('originalSourceFileSha256', sha256((ROOT / 'scripts/data/riddles.json').read_bytes())),
        'source': 'Windows System.Speech; Sabina WAV compressed locally with FFmpeg/libmp3lame',
        'voice': 'Microsoft Sabina Desktop', 'culture': 'es-MX', 'rate': -1, 'playbackRate': 1.25,
        'format': 'mp3', 'sampleRate': 22050, 'bitRate': 32000, 'channels': 1, 'strategy': '50/50',
        'distributionAuthorized': False, 'permissionReference': '',
        'mvpUseApproved': True, 'mvpUseReference': 'docs/specs/SPEC-V3.md: Sabina selected and pilot approved by owner; provisional MVP resources under AGENTS.md',
        'pilotListeningApproved': True, 'individualListeningReviewComplete': False,
        'entries': [],
    }
    manifest_path = ENCODED / 'manifest.json'
    previous = {}
    if manifest_path.exists():
        old = json.loads(manifest_path.read_text(encoding='utf-8'))
        if any(old.get(field) != value for field, value in manifest.items() if field != 'entries'):
            raise ValueError('La configuración de compresión ha cambiado; conservar colección anterior')
        previous = {row['key']: row for row in old['entries']}
    generated = 0
    for original in plan['entries']:
        key = original['key']
        file = key + '.mp3'
        path = ENCODED / file
        source = wave_rows[key]
        review = reviews[key]
        if key in previous:
            record = previous[key]
            if (record.get('sourceWavSha256') != source['sha256']
                    or record.get('textSha256') != original['textSha256']
                    or record.get('textReview') != review or sha256(path.read_bytes()) != record.get('sha256')):
                raise ValueError('Narración o revisión modificada; no se sobrescribirá')
        else:
            if path.exists():
                raise ValueError('MP3 sin registro; conservar antes de reintentar')
            pending = path.with_suffix('.mp3.pending')
            subprocess.run([
                encoder, '-hide_banner', '-loglevel', 'error', '-nostdin', '-n',
                '-i', str(DEFAULT / original['file']), '-map_metadata', '-1',
                '-codec:a', 'libmp3lame', '-b:a', '32k', '-ac', '1', '-ar', '22050',
                '-write_xing', '0', '-id3v2_version', '0', '-f', 'mp3', str(pending),
            ], check=True, capture_output=True)
            content = pending.read_bytes()
            seconds = mp3_seconds(content)
            pending.rename(path)
            record = {field: original[field] for field in ('id', 'difficulty', 'key', 'textSha256', 'reviewer')}
            record.update(file=file, sha256=sha256(content), sourceWavSha256=source['sha256'],
                          seconds=round(seconds, 3), listeningReviewed=False, textReview=review)
            generated += 1
        manifest['entries'].append(record)
        save(manifest_path, manifest)
        if len(manifest['entries']) % 75 == 0:
            print(f"Narraciones comprimidas: {len(manifest['entries'])}/453", flush=True)
    result = validate(ENCODED)
    print(f'Archivos MP3 nuevos: {generated}', flush=True)
    if TARGET.exists():
        validate(TARGET)
        target_manifest = json.loads((TARGET / 'manifest.json').read_text(encoding='utf-8'))
        if target_manifest != manifest or any(
                (TARGET / row['file']).read_bytes() != (ENCODED / row['file']).read_bytes()
                for row in manifest['entries']):
            raise ValueError('Existe otra colección pública; no se reemplazará')
        return result
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='riddles-', dir=TARGET.parent) as temporary:
        staged = Path(temporary) / 'riddles'
        shutil.copytree(ENCODED, staged)
        validate(staged)
        staged.rename(TARGET)
    return result


if __name__ == '__main__':
    try:
        print(json.dumps(prepare()))
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError):
        raise SystemExit('Preparación de MP3 detenida; progreso conservado. Revisar WAV, revisiones y codificador local.') from None
