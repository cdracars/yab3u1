from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import runpy
import threading
import unittest

running = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'tools/open_installed_workbench.py'))['running']


class OpenInstalled(unittest.TestCase):
    def test_only_workbench_pages_are_reused(self):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(self.server.page)
            def log_message(self, *args):
                pass
        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            url = f'http://127.0.0.1:{server.server_port}/'
            server.page = b'Dracars 3MF <aside class="fork-notice">'
            self.assertTrue(running(url))
            server.page = b'An unrelated local application'
            with self.assertRaises(RuntimeError):
                running(url)
        finally:
            server.shutdown()
            server.server_close()
            worker.join()
