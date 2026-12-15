from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
ROOT = Path(__file__).resolve().parents[3]
FIXTURES = Path(__file__).resolve().parent
class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT / 'dist'), **kwargs)
    def do_GET(self):
        u = urlsplit(self.path)
        if u.path.startswith('/wp-json/'):
            if u.path.endswith('/catalog/products'):
                page = parse_qs(u.query).get('page', ['1'])[0]
                name = 'products-2.json' if page == '2' else 'products-1.json'
            elif u.path.endswith('/catalog/facets'):
                name = 'facets.json'
            elif u.path.endswith('/catalog/navigation'):
                name = 'navigation.json'
            else:
                self.send_error(404)
                return
            data = (FIXTURES / name).read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if not Path(self.translate_path(u.path)).is_file() and '.' not in u.path.rsplit('/', 1)[-1]:
            self.path = '/index.html'
        super().do_GET()
ThreadingHTTPServer(('127.0.0.1', 18765), Handler).serve_forever()
