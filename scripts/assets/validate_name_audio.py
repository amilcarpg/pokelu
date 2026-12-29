"""Validate exported names locally without approving pronunciation or distribution."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def release_approved(manifest: dict) -> bool:
    licensed = (manifest.get('distributionAuthorized') is True
                and isinstance(manifest.get('permissionReference'), str)
                and bool(manifest['permissionReference'].strip()))
    provisional = (manifest.get('mvpUseApproved') is True
                   and isinstance(manifest.get('mvpUseReference'), str)
                   and bool(manifest['mvpUseReference'].strip()))
    return licensed or provisional


def validate(directory: Path, *, complete: bool = False, distribution: bool = False) -> dict[str, int | float]:
    catalog = json.loads((ROOT / 'scripts/data/species.json').read_text(encoding='utf-8'))
    manifest = json.loads((directory / 'manifest.json').read_text(encoding='utf-8-sig'))
    if not isinstance(manifest, dict) or manifest.get('schemaVersion') != 1:
        raise ValueError('Manifiesto de audio inválido')
    if manifest.get('catalogVersion') != catalog['catalogVersion']:
        raise ValueError('Versión del catálogo incorrecta')
    if distribution and not release_approved(manifest):
        raise ValueError('Falta autorización documentada o aprobación provisional del MVP')
    rows = manifest.get('entries')
    if not isinstance(rows, list) or not rows or (complete and len(rows) != 151):
        raise ValueError('Colección de audio incompleta')
    names = {row['id']: row['name'] for row in catalog['entries']}
    seen: set[int] = set()
    total_bytes = 0
    seconds = 0.0
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError('Registro incorrecto')
        identifier = row.get('id')
        if type(identifier) is not int or identifier not in names or identifier in seen:
            raise ValueError('ID de audio incorrecto o duplicado')
        seen.add(identifier)
        if row.get('name') != names[identifier] or row.get('file') != f'{identifier:03}.wav':
            raise ValueError(f'Nombre o ruta de audio incorrectos: {identifier}')
        path = directory / row['file']
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != row.get('sha256'):
            raise ValueError(f'Audio modificado: {identifier}')
        with wave.open(str(path), 'rb') as audio:
            if (audio.getnchannels(), audio.getsampwidth(), audio.getframerate()) != (1, 2, 22050):
                raise ValueError(f'Formato incorrecto: {identifier}')
            duration = audio.getnframes() / audio.getframerate()
            samples = audio.readframes(audio.getnframes())
        if not 0.1 <= duration <= 15 or not samples or len(samples) % 2:
            raise ValueError(f'Duración o datos incorrectos: {identifier}')
        values = struct.unpack(f'<{len(samples) // 2}h', samples)
        rms = math.sqrt(sum(value * value for value in values) / len(values))
        if rms < 20:
            raise ValueError(f'Audio vacío o demasiado bajo: {identifier}')
        total_bytes += len(content)
        seconds += duration
    actual_files = {path.name for path in directory.glob('*.wav')}
    if actual_files != {f'{identifier:03}.wav' for identifier in seen}:
        raise ValueError('Hay archivos de audio sin registro')
    return {'files': len(seen), 'bytes': total_bytes, 'seconds': round(seconds, 2)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--complete', action='store_true')
    parser.add_argument('--distribution', action='store_true', help='Exige autorización o aprobación provisional del MVP para publicar')
    args = parser.parse_args()
    try:
        print(json.dumps(validate(args.directory, complete=args.complete, distribution=args.distribution), ensure_ascii=False))
    except (OSError, ValueError, TypeError, KeyError, wave.Error) as error:
        raise SystemExit(f'Audio rechazado: {error}') from error
