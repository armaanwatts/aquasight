#!/usr/bin/env python3
"""Verify an allowlisted demo ZIP, its manifest and extracted-source regressions."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / 'dist/AquaSight-Stage2-Demo.zip'


def main():
    with zipfile.ZipFile(ARCHIVE) as archive:
        names = archive.namelist()
        assert not any('..' in Path(name).parts or name.startswith('/') for name in names)
        for name in names:
            parts = Path(name).parts
            assert not set(parts) & {'node_modules', '__pycache__', '.venv', '.git', '.aws', '.codex', '.agents'}
            assert not name.endswith(('.sqlite3', '.webm', '.pyc'))
            assert Path(name).name not in {'.env', '.sandbox_signing_key'}
            if '/runtime/' in name:
                assert name.endswith('/runtime/.gitkeep')
        placeholders = archive.read('AquaSight-Stage2-Demo/.env.example').decode()
        assert all(not line.split('=', 1)[1] for line in placeholders.splitlines() if line and not line.startswith('#'))
        manifest = archive.read('AquaSight-Stage2-Demo/MANIFEST.sha256').decode()
        for line in manifest.splitlines():
            digest, name = line.split('  ', 1)
            assert hashlib.sha256(archive.read('AquaSight-Stage2-Demo/' + name)).hexdigest() == digest
        for launcher in ['start_mac.sh', 'Open AquaSight.command']:
            assert archive.getinfo('AquaSight-Stage2-Demo/' + launcher).external_attr >> 16 & 0o111
        with tempfile.TemporaryDirectory(prefix='aquasight-release-') as directory:
            archive.extractall(directory)
            project = Path(directory) / 'AquaSight-Stage2-Demo'
            commands = [[sys.executable, '-m', 'pytest', '-q', 'tests'], ['node', '--check', 'web/assets/app.js'],
                        ['node', 'tests/frontend_smoke.cjs'], ['/bin/zsh', '-f', '-n', 'start_mac.sh'],
                        ['/bin/zsh', '-f', '-n', 'Open AquaSight.command']]
            checks = []
            for cmd in commands:
                result = subprocess.run(cmd, cwd=project, capture_output=True, text=True, timeout=90)
                checks.append({'command': cmd[1:] if cmd[0] == sys.executable else cmd,
                               'exit_code': result.returncode, 'stdout': result.stdout.strip(), 'stderr': result.stderr.strip()})
                assert result.returncode == 0, json.dumps(checks[-1])
    report = {'checked_at': datetime.now(timezone.utc).isoformat(), 'archive': str(ARCHIVE.relative_to(ROOT)),
              'sha256': hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(), 'file_count': len(names),
              'manifest_verified': True, 'runtime_and_credentials_excluded': True,
              'launcher_execute_bits_preserved': True, 'extracted_source_checks': checks}
    (ROOT / 'docs/evidence/release-package-check.json').write_text(json.dumps(report, indent=2))
    ARCHIVE.with_suffix('.check.json').write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
