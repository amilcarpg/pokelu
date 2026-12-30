"""Validate all distributed narration MP3 frames, source identities and hashes."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

try:
    from assets.riddle_audio import check_review, expected_plan, sha256
    from assets.validate_name_audio import release_approved
except ModuleNotFoundError:
    from riddle_audio import check_review, expected_plan, sha256
    from validate_name_audio import release_approved


def mp3_seconds(content: bytes) -> float:
    """Read a tag-free MPEG-2 Layer III 32 kbps / 22.05 kHz mono stream."""
    position = 0
    frames = 0
    while position + 4 <= len(content):
        header = int.from_bytes(content[position:position + 4], 'big')
        if (header & 0xFFE00000 != 0xFFE00000 or (header >> 19) & 3 != 2
                or (header >> 17) & 3 != 1 or (header >> 12) & 15 != 4
                or (header >> 10) & 3 != 0 or (header >> 6) & 3 != 3):
            raise ValueError('Formato MP3 incorrecto')
        length = 72000 * 32 // 22050 + ((header >> 9) & 1)
        if position + length > len(content):
            raise ValueError('MP3 truncado')
        position += length
        frames += 1
    seconds = frames * 576 / 22050
    if position != len(content) or not 0.3 <= seconds <= 60:
        raise ValueError('Duración o datos MP3 incorrectos')
    return seconds


def validate(directory: Path, *, distribution: bool = True) -> dict[str, int | float]:
    plan = expected_plan()
    manifest = json.loads((directory / 'manifest.json').read_text(encoding='utf-8'))
    if (not isinstance(manifest, dict) or manifest.get('schemaVersion') != 1
            or manifest.get('sourceSha256') != plan['sourceSha256']
            or manifest.get('catalogVersion') != plan['catalogVersion']
            or manifest.get('voice') != 'Microsoft Sabina Desktop'
            or manifest.get('rate') != -1 or manifest.get('playbackRate') != 1.25
            or manifest.get('culture') != 'es-MX' or manifest.get('format') != 'mp3'
            or manifest.get('sampleRate') != 22050 or manifest.get('bitRate') != 32000
            or manifest.get('channels') != 1 or manifest.get('strategy') != '50/50'):
        raise ValueError('Manifiesto de narración inválido o desactualizado')
    if distribution and not release_approved(manifest):
        raise ValueError('Falta aprobación provisional o autorización de narración')
    rows = manifest.get('entries')
    if not isinstance(rows, list) or len(rows) != 453:
        raise ValueError('Faltan las 453 narraciones')
    total = 0
    seconds = 0.0
    for row, original in zip(rows, plan['entries'], strict=True):
        if (not isinstance(row, dict)
                or type(row.get('id')) is not int
                or any(row.get(field) != original[field] for field in ('id', 'difficulty', 'key', 'textSha256', 'reviewer'))
                or row.get('file') != original['key'] + '.mp3'
                or not isinstance(row.get('sourceWavSha256'), str) or len(row['sourceWavSha256']) != 64
                or type(row.get('listeningReviewed')) is not bool
                or not isinstance(row.get('textReview'), dict)):
            raise ValueError('Identidad, texto, ruta o revisión incorrectos')
        try:
            check_review(row['textReview'], original)
        except ValueError:
            raise ValueError('Revisión editorial desactualizada') from None
        content = (directory / row['file']).read_bytes()
        if sha256(content) != row.get('sha256'):
            raise ValueError('Narración modificada')
        duration = mp3_seconds(content)
        if type(row.get('seconds')) not in (float, int) or abs(row['seconds'] - duration) > 0.002:
            raise ValueError('Duración de narración incorrecta')
        total += len(content)
        seconds += duration
    if {path.name for path in directory.glob('*.mp3')} != {row['file'] for row in rows}:
        raise ValueError('Narraciones sin registro')
    return {'files': 453, 'bytes': total, 'seconds': round(seconds, 2), 'playbackRate': 1.25}


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(validate(args.directory)))
    except (OSError, ValueError, TypeError, KeyError):
        raise SystemExit('Narración rechazada: revisar integridad, versión y aprobación.') from None
