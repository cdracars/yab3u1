"""Open the managed Workbench, starting its local server when necessary."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.request
import urllib.error
import webbrowser


def running(url):
    try:
        with urllib.request.urlopen(url, timeout=2) as response:
            text = response.read(65536).decode('utf-8')
        if 'Dracars 3MF' not in text or 'fork-notice' not in text:
            raise RuntimeError('Another application is using the configured Workbench port')
        return True
    except urllib.error.URLError:
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--check-only', action='store_true')
    args = parser.parse_args()
    root = args.root.resolve()
    state = json.loads((root / 'current.json').read_text(encoding='utf-8'))
    url = f'http://127.0.0.1:{int(state.get("port", 18765))}/quick-convert.html'
    if not running(url):
        with (root / 'server.log').open('ab') as log:
            subprocess.Popen([sys.executable, str(root / 'start.py'), '--no-browser'],
                             cwd=root, stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                             creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        deadline = time.monotonic() + 15
        while not running(url):
            if time.monotonic() >= deadline:
                raise RuntimeError(f'Workbench did not start. See {root / "server.log"}')
            time.sleep(.25)
    if not args.check_only:
        webbrowser.open(url)
    return url


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        if os.name == 'nt':
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, str(error), 'Dracars 3MF Workbench', 0x10)
        raise
