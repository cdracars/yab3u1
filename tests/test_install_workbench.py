import contextlib
import io
import json
from pathlib import Path
import runpy
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
installer = runpy.run_path(str(ROOT / 'tools/install_workbench.py'))


class Installation(unittest.TestCase):
    def test_install_repeat_reject_corruption_update_and_rollback(self):
        # Real release bytes, not a fake verifier or mocked filesystem.
        archive = ROOT / 'analysis-previews/install-baseline-20270101/dracars-3mf-workbench-0.1.0-beta.1.zip'
        if not archive.exists():
            self.skipTest('Download the published beta into the documented baseline directory first')
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            root = Path(tmp) / 'installed app'
            first = installer['install'](archive, root)
            self.assertEqual(installer['install'](archive, root), first)
            pointer = (root / 'current.json').read_bytes()
            bad = Path(tmp) / 'broken.zip'
            bad.write_bytes(b'not a ZIP')
            with self.assertRaises(zipfile.BadZipFile):
                installer['install'](bad, root)
            self.assertEqual((root / 'current.json').read_bytes(), pointer)
            updated = Path(tmp) / 'updated.zip'
            with zipfile.ZipFile(archive) as source, zipfile.ZipFile(updated, 'w') as target:
                for name in source.namelist():
                    data = source.read(name)
                    if name.endswith('/release-manifest.json'):
                        manifest = json.loads(data)
                        manifest['source_commit'] = 'test-new-source'
                        data = json.dumps(manifest).encode()
                    target.writestr(name, data)
            second = installer['install'](updated, root)
            self.assertNotEqual(first['active'], second['active'])
            self.assertEqual(second['previous'], first['active'])
            self.assertEqual(second['port'], first['port'])
            installer['rollback'](root)
            self.assertEqual(json.loads((root / 'current.json').read_text())['active'], first['active'])
            (root / first['active'] / 'launch.py').write_text('modified')
            with self.assertRaises(ValueError):
                installer['install'](archive, root)
