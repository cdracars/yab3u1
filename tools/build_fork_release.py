#!/usr/bin/env python3
"""Build a versioned browser ZIP from a clean checkout. Requires Node and Python."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.1.0-beta.1'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def write_zip(folder, archive, prefix):
    """Stable paths, order, timestamps and permissions for identical inputs."""
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for path in sorted(folder.rglob('*')):
            if path.is_file():
                info = zipfile.ZipInfo(f'{prefix}/{path.relative_to(folder).as_posix()}', (1980, 1, 1, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                out.writestr(info, path.read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path, help='New, empty artifact directory')
    parser.add_argument('--allow-dirty', action='store_true', help='Development packages only')
    args = parser.parse_args()
    dirty = bool(git('status', '--porcelain', '--untracked-files=normal'))
    if dirty and not args.allow_dirty:
        parser.error('Commit source first, or use --allow-dirty for a development package.')
    out = args.out.resolve()
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        parser.error('Output must be a new or empty directory; nothing is deleted.')
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run(['node', 'experiments/workbench/build.mjs'], cwd=ROOT, check=True,
                   stdout=subprocess.DEVNULL)
    name = f'dracars-3mf-workbench-{VERSION}'
    with tempfile.TemporaryDirectory(prefix='dracars-3mf-release-') as tmp:
        package = Path(tmp)
        shutil.copytree(ROOT / 'dist-workbench', package / 'site')
        # Keep the qualified converter reachable beside the Studio shell.
        shutil.copyfile(ROOT / 'dist/index.html', package / 'site/quick-convert.html')
        # Studio overrides recolour.html. Offer the standalone palette workflow too.
        shutil.copyfile(ROOT / 'dist/recolour.html', package / 'site/full-spectrum.html')
        for filename in ('launch.py', 'Start Workbench.cmd', 'START-HERE.txt'):
            shutil.copyfile(ROOT / 'release' / filename, package / filename)
        files = [{'path': p.relative_to(package).as_posix(), 'bytes': p.stat().st_size,
                  'sha256': sha256(p.read_bytes()).hexdigest()}
                 for p in sorted(package.rglob('*')) if p.is_file()]
        manifest = {'name': 'Dracars 3MF Workbench', 'version': VERSION,
                    'source_repository': 'https://github.com/cdracars/yab3u1',
                    'source_commit': git('rev-parse', 'HEAD'), 'dirty': dirty,
                    'upstream_base': '467bfeee10bc52754e248dfb74b6bf21a7c879c5',
                    'files': files}
        (package / 'release-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
        archive = out / f'{name}.zip'
        write_zip(package, archive, name)
        shutil.copyfile(package / 'release-manifest.json', out / 'release-manifest.json')
    (out / 'SHA256SUMS').write_text(
        ''.join(f'{sha256(p.read_bytes()).hexdigest()}  {p.name}\n'
                for p in sorted(out.iterdir()) if p.is_file()), encoding='utf-8')
    print(json.dumps({'archive': str(archive), 'source_commit': manifest['source_commit'],
                      'dirty': dirty, 'files': len(files), 'bytes': archive.stat().st_size}))


if __name__ == '__main__':
    main()
