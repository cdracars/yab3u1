"""Install a verified browser release side by side; atomically activate or roll back.

python tools/install_workbench.py release.zip --root <install-directory>
python tools/install_workbench.py --rollback --root <install-directory>
Run the installed start.py with Python to launch the active version.
"""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import tempfile
import os
import shutil

verify = runpy.run_path(str(Path(__file__).with_name('verify_fork_release.py')))['verify']
START = '''import json
from pathlib import Path
import runpy
import sys
root = Path(__file__).resolve().parent
current = json.loads((root / 'current.json').read_text(encoding='utf-8'))
app = root / current['active'] / 'launch.py'
args = sys.argv[1:]
if '--port' not in args:
    args += ['--port', str(current.get('port', 18765))]
sys.argv = [str(app), *args]
runpy.run_path(str(app), run_name='__main__')
'''


def activate(root, state):
    temporary = root / 'current.json.tmp'
    temporary.write_text(json.dumps(state, indent=2) + '\n', encoding='utf-8')
    os.replace(temporary, root / 'current.json')


def install(archive, root):
    root = Path(root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    pointer = root / 'current.json'
    previous = json.loads(pointer.read_text(encoding='utf-8')) if pointer.exists() else {}
    digest = hashlib.sha256(Path(archive).read_bytes()).hexdigest()
    with tempfile.TemporaryDirectory(prefix='workbench-install-', dir=root) as scratch:
        receipt = verify(archive, Path(scratch) / 'verified')
        if receipt['dirty']:
            raise ValueError('Refusing a development package with uncommitted source')
        package = Path(receipt['extracted'])
        name = digest
        versions = root / 'versions'
        versions.mkdir(exist_ok=True)
        destination = versions / name
        if destination.exists():
            # Verify retained files before reusing an existing install.
            for source in package.rglob('*'):
                if source.is_file() and (destination / source.relative_to(package)).read_bytes() != source.read_bytes():
                    raise ValueError('Existing installation was modified; refusing to activate it')
        else:
            package.rename(destination)
        active = destination.relative_to(root).as_posix()
        state = {'active': active, 'previous': previous.get('active') if previous.get('active') != active else previous.get('previous'),
                 'version': receipt['version'], 'source_commit': receipt['source_commit'], 'archive_sha256': digest,
                 'port': previous.get('port', 18765)}
        (root / 'start.py').write_text(START, encoding='utf-8')
        shutil.copyfile(Path(__file__).with_name('open_installed_workbench.py'), root / 'open.py')
        activate(root, state)
    return state


def rollback(root):
    root = Path(root).resolve()
    state = json.loads((root / 'current.json').read_text(encoding='utf-8'))
    previous = state.get('previous')
    if not previous:
        raise ValueError('No previous installation to restore')
    package = (root / previous).resolve()
    if root not in package.parents or not (package / 'launch.py').is_file():
        raise ValueError('Previous installation is missing or outside the installation root')
    manifest = json.loads((package / 'release-manifest.json').read_text(encoding='utf-8'))
    for row in manifest['files']:
        if hashlib.sha256((package / row['path']).read_bytes()).hexdigest() != row['sha256']:
            raise ValueError('Previous installation was modified')
    activate(root, {'active': previous, 'previous': state['active'], 'version': manifest['version'],
                    'source_commit': manifest['source_commit'], 'port': state.get('port', 18765)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', nargs='?')
    parser.add_argument('--root', required=True, type=Path)
    parser.add_argument('--rollback', action='store_true')
    args = parser.parse_args()
    if args.rollback:
        rollback(args.root)
    elif args.archive:
        print(json.dumps(install(args.archive, args.root)))
    else:
        parser.error('Supply an archive or --rollback')
