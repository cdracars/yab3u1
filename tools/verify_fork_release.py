"""Verify every packaged byte, exclude development files, then extract to a new folder."""
import argparse
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import zipfile


def verify(archive, destination):
    with zipfile.ZipFile(archive) as zipped:
        names = zipped.namelist()
        assert len(names) == len(set(names)), 'Duplicate archive member'
        roots = set()
        for name in names:
            path = PurePosixPath(name)
            assert not path.is_absolute() and '..' not in path.parts and '\\' not in name and ':' not in name
            assert len(path.parts) >= 2
            roots.add(path.parts[0])
            assert not set(path.parts) & {'.git', '.local', 'tests', 'analysis-previews', 'node_modules'}
            assert path.suffix.lower() not in {'.3mf', '.stl', '.env'}, f'Model/private file: {name}'
        assert len(roots) == 1
        prefix = next(iter(roots)) + '/'
        manifest = json.loads(zipped.read(prefix + 'release-manifest.json'))
        inventory = {row['path']: row for row in manifest['files']}
        assert len(inventory) == len(manifest['files'])
        assert set(names) == {prefix + name for name in inventory} | {prefix + 'release-manifest.json'}
        assert {'launch.py', 'Start Workbench.cmd', 'START-HERE.txt', 'site/LICENSE',
                'site/THIRD_PARTY_NOTICES.txt', 'site/fonts/OFL.txt', 'site/index.html',
                'site/quick-convert.html', 'site/full-spectrum.html'} <= inventory.keys()
        for name, row in inventory.items():
            data = zipped.read(prefix + name)
            assert len(data) == row['bytes'] and sha256(data).hexdigest() == row['sha256'], name
        assert b'Dracars 3MF' in zipped.read(prefix + 'site/quick-convert.html')
        assert b'storage.ko-fi.com' not in zipped.read(prefix + 'site/quick-convert.html')
        target = Path(destination).resolve()
        target.mkdir(parents=True, exist_ok=False)
        zipped.extractall(target)
    result = {'archive_sha256': sha256(Path(archive).read_bytes()).hexdigest(),
              'source_commit': manifest['source_commit'], 'dirty': manifest['dirty'],
              'version': manifest['version'], 'files_verified': len(inventory),
              'extracted': str(target / prefix.rstrip('/'))}
    print(json.dumps(result))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive')
    parser.add_argument('new_destination')
    args = parser.parse_args()
    verify(args.archive, args.new_destination)
