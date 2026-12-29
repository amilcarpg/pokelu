"""Validate the two locally bundled, original MVP interface sound effects."""
from __future__ import annotations

import hashlib
import json
import struct
import wave
from pathlib import Path

from assets.validate_name_audio import release_approved


def validate(directory: Path) -> dict[str, int]:
    manifest = json.loads((directory / 'manifest.json').read_text(encoding='utf-8'))
    if not isinstance(manifest, dict) or manifest.get('schemaVersion') != 1 or not release_approved(manifest):
        raise ValueError('Registro de efectos sin aprobación')
    rows = manifest.get('entries')
    if not isinstance(rows, list) or len(rows) != 2 or not all(isinstance(row, dict) for row in rows):
        raise ValueError('Se requieren dos efectos')
    if {row.get('name') for row in rows} != {'tap', 'reveal'}:
        raise ValueError('Efectos incompletos o repetidos')
    total = 0
    for row in rows:
        if row.get('file') != row['name'] + '.wav':
            raise ValueError('Ruta de efecto incorrecta')
        path = directory / row['file']
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != row.get('sha256'):
            raise ValueError('Efecto modificado')
        with wave.open(str(path), 'rb') as audio:
            if (audio.getnchannels(), audio.getsampwidth(), audio.getframerate()) != (1, 2, 24000):
                raise ValueError('Formato de efecto incorrecto')
            duration = audio.getnframes() / audio.getframerate()
            frames = audio.readframes(audio.getnframes())
        if not 0.05 <= duration <= 2 or not frames or len(frames) % 2:
            raise ValueError('Duración de efecto incorrecta')
        samples = struct.unpack(f'<{len(frames) // 2}h', frames)
        if max(map(abs, samples)) < 50:
            raise ValueError('Efecto silencioso')
        total += len(content)
    if {path.name for path in directory.glob('*.wav')} != {'tap.wav', 'reveal.wav'}:
        raise ValueError('Archivos de efectos sin registro')
    return {'files': 2, 'bytes': total}
