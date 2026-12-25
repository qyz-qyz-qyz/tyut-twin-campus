from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
from urllib.request import Request, urlopen
from urllib.parse import quote

root = Path(__file__).resolve().parents[1] / 'public-cloudflare'
class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(root), **kwargs)
    def log_message(self, *args):
        pass

server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
Thread(target=server.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{server.server_port}'
checks = ['/', '/web/', '/web/index.html', '/generated/mx.json', '/web/field/manifest.json', '/渲染/明向·湖畔总览.png']
for path in checks:
    with urlopen(Request(base + quote(path), method='GET'), timeout=15) as response:
        print(path, response.status, response.headers.get('Content-Type'), response.headers.get('Content-Length'))
server.shutdown()
files = [path for path in root.rglob('*') if path.is_file()]
print('files', len(files), 'MB', round(sum(path.stat().st_size for path in files) / 1024 / 1024, 1), 'maxMB', round(max(path.stat().st_size for path in files) / 1024 / 1024, 2))
assert len(files) <= 20000 and max(path.stat().st_size for path in files) < 25 * 1024 * 1024
