#!/usr/bin/env python3
"""Run the bundled browser app on a stable, loopback-only origin."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
import webbrowser


class Handler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map,
                      '.js': 'text/javascript', '.wasm': 'application/wasm'}

    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')
        self.send_header('X-Content-Type-Options', 'nosniff')
        super().end_headers()

    def list_directory(self, path):
        self.send_error(404)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args()
    site = Path(__file__).resolve().parent / 'site'
    if not (site / 'quick-convert.html').is_file():
        parser.error('Missing site files. Extract the entire release ZIP first.')
    try:
        server = ThreadingHTTPServer(('127.0.0.1', args.port), partial(Handler, directory=str(site)))
    except OSError as exc:
        print(f'Cannot start the local app: {exc}. Close the previous launcher or use --port.', file=sys.stderr)
        return 1
    url = f'http://127.0.0.1:{server.server_port}/quick-convert.html'
    print(f'Dracars 3MF Workbench: {url}', flush=True)
    print('Keep this window open. Press Ctrl+C to stop. Models stay in your browser.', flush=True)
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
