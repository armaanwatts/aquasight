#!/usr/bin/env python3
"""Build a local demo handoff from an explicit allowlist; exclude credentials and runtime state."""
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FILES = ['README.md', 'requirements.txt', 'requirements-media.txt', 'requirements-dev.txt', 'app.py', 'vercel.json', '.vercelignore', '.python-version', '.github/workflows/qa.yml', 'assets/jury_narration.txt', 'run.py', 'start_mac.sh', 'Open AquaSight.command', '.env.example', '.gitignore']
DIRECTORIES = ['backend', 'web', 'tests', 'scripts', 'docs', 'legacy']
EXCLUDED = {'node_modules', '__pycache__', '.pytest_cache', '.venv', '.git', '.agents', '.codex'}


def build():
    output = ROOT / 'dist' / 'AquaSight-Stage2-Demo.zip'
    output.parent.mkdir(parents=True, exist_ok=True)
    selected = [ROOT / p for p in FILES]
    for directory in DIRECTORIES:
        selected.extend(p for p in (ROOT / directory).rglob('*') if p.is_file()
                        and not p.is_symlink() and not set(p.relative_to(ROOT).parts) & EXCLUDED
                        and p.suffix not in ('.pyc', '.webm', '.sqlite3', '.wav', '.mp3', '.m4a')
                        and not p.name.startswith('.env') and p.name not in ('.DS_Store', 'release-package-check.json'))
    selected = sorted(set(selected), key=lambda p: p.relative_to(ROOT).as_posix())
    for file in selected:
        if file.is_symlink():
            raise ValueError('Release allowlist contains a symlink')
    entries = [(p.relative_to(ROOT).as_posix(), p) for p in selected]
    manifest = ''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {name}\n' for name, p in entries)
    prefix = 'AquaSight-Stage2-Demo/'
    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, file in entries:
            archive.write(file, prefix + name)
        archive.writestr(prefix + 'MANIFEST.sha256', manifest)
        archive.writestr(prefix + 'runtime/.gitkeep', '')
    checksum = hashlib.sha256(output.read_bytes()).hexdigest()
    (output.parent / (output.name + '.sha256')).write_text(f'{checksum}  {output.name}\n')
    print(f'Built at {datetime.now(timezone.utc).isoformat()}')
    print(f'{output}\n{len(entries)} source/evidence files; {output.stat().st_size} bytes\nSHA256 {checksum}')


if __name__ == '__main__':
    build()
