"""Release boundaries: repeatable bytes, portable launcher and site isolation."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('fork_release', ROOT / 'tools/build_fork_release.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class ReleaseTests(unittest.TestCase):
    def test_archive_bytes_ignore_filesystem_order_timestamps_and_parent_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archives = []
            for index, names in enumerate((['z.js', 'nested/a.js'], ['nested/a.js', 'z.js'])):
                folder = root / f'package {index}'
                for name in names:
                    path = folder / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(name.encode())
                    os.utime(path, (1000000000 + index, 1000000000 + index))
                archive = root / f'{index}.zip'
                builder.write_zip(folder, archive, 'app')
                archives.append(archive.read_bytes())
            self.assertEqual(archives[0], archives[1])

    def test_launcher_serves_only_site_from_an_unrelated_working_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = Path(tmp) / 'extracted folder with spaces'
            site = package / 'site'
            site.mkdir(parents=True)
            (site / 'quick-convert.html').write_text('actual app entry', encoding='utf-8')
            (site / 'worker.js').write_text('self.onmessage = () => {};', encoding='utf-8')
            (package / 'private-source.txt').write_text('must not be served', encoding='utf-8')
            shutil.copyfile(ROOT / 'release/launch.py', package / 'launch.py')
            process = subprocess.Popen([sys.executable, str(package / 'launch.py'), '--no-browser', '--port', '0'],
                                       cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            try:
                line = process.stdout.readline().strip()
                self.assertTrue(line.startswith('Dracars 3MF Workbench: http://127.0.0.1:'), line)
                url = line.split(': ', 1)[1]
                with urllib.request.urlopen(url, timeout=5) as response:
                    self.assertEqual(response.read(), b'actual app entry')
                with urllib.request.urlopen(url.replace('quick-convert.html', 'worker.js'), timeout=5) as response:
                    self.assertIn('javascript', response.headers['Content-Type'])
                    self.assertEqual(response.headers['X-Content-Type-Options'], 'nosniff')
                for route in ('../private-source.txt', 'private-source.txt', 'missing.js'):
                    with self.assertRaises(urllib.error.HTTPError) as failure:
                        urllib.request.urlopen(url.replace('quick-convert.html', route), timeout=5)
                    self.assertEqual(failure.exception.code, 404)
                    failure.exception.close()
            finally:
                process.terminate()
                process.communicate(timeout=10)


if __name__ == '__main__':
    unittest.main()
