"""Create an allowlisted Vercel upload directory; never copy local env/media/runtime."""
from pathlib import Path
import argparse
import shutil

ROOT = Path(__file__).resolve().parents[1]


def prepare(target):
    target = Path(target).resolve()
    target.mkdir(parents=True, exist_ok=True)
    for name in ('app.py', 'requirements.txt', '.python-version', 'vercel.json'):
        shutil.copy2(ROOT / name, target / name)
    for folder in ('backend', 'web', 'legacy/data', 'legacy/model', 'legacy/reports'):
        shutil.copytree(ROOT / folder, target / folder, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '*.sqlite3', '.env*'))
    return target


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('target', help='Empty/new directory outside the source tree')
    args = parser.parse_args()
    path = Path(args.target).resolve()
    if path == ROOT or ROOT in path.parents or (path.exists() and any(path.iterdir())):
        parser.error('Use a new empty directory outside the source tree')
    print(prepare(path))
