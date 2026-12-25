"""Offline project viewer. Only selected display assets are exposed on loopback."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit,unquote
from urllib.request import urlopen
import argparse,webbrowser,sys,os

PROJECT=Path(__file__).resolve().parents[1]
ROOT=PROJECT/'site'
ID='TYUT-Campus-Viewer-v4'
HOST='127.0.0.1'
class Assets(SimpleHTTPRequestHandler):
    extensions_map={**SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript; charset=utf-8','.json':'application/json; charset=utf-8','.webp':'image/webp','.gz':'application/octet-stream','.ttf':'font/ttf'}
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=str(ROOT),**kwargs)
    def log_message(self,fmt,*args):
        if sys.stderr and getattr(self.server,'verbose',False):super().log_message(fmt,*args)
    def end_headers(self):
        self.send_header('Cache-Control','no-cache')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('X-TYUT-Site',ID)
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; worker-src 'self' blob:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        super().end_headers()
    def send_head(self):
        if self.headers.get('Host','').split(':')[0] not in (HOST,'localhost'):
            self.send_error(403);return
        path=unquote(urlsplit(self.path).path)
        if path in ('/','/web'):
            self.send_response(302);self.send_header('Location','/web/');self.end_headers();return
        if path=='/web/':path='/web/index.html'
        key=path.lstrip('/')
        if any(k in key for k in ('..','\\',':','\0')):self.send_error(404);return
        file=(ROOT/key).resolve()
        if not file.is_relative_to(ROOT) or not file.is_file():self.send_error(404);return
        rel=file.relative_to(ROOT).as_posix()
        allowed=(
            (rel.startswith('web/') and file.suffix.lower() in ('.js','.css','.html','.jpg','.png','.json','.webp','.woff2')) or
            (rel.startswith('generated/') and file.suffix.lower() in ('.json','.gz','.webp')) or
            (rel.startswith('渲染/') and file.suffix.lower()=='.png') or
            (rel.startswith('assets/type/') and file.suffix.lower()=='.ttf')
        )
        if not allowed:self.send_error(404);return
        return super().send_head()
    def list_directory(self,path):
        self.send_error(404)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--open',action='store_true')
    p.add_argument('--port',type=int,default=8765)
    p.add_argument('--verbose',action='store_true')
    args=p.parse_args()
    for port in range(args.port,args.port+20):
        addr=f'http://{HOST}:{port}/web/'
        try:
            server=ThreadingHTTPServer((HOST,port),Assets)
        except OSError:
            try:
                with urlopen(addr,timeout=.6) as r:
                    if r.headers.get('X-TYUT-Site')==ID:
                        if args.open:webbrowser.open(addr)
                        if sys.stdout:print(addr,flush=True)
                        return
            except OSError:pass
            continue
        server.verbose=args.verbose
        if sys.stdout:print(addr,flush=True)
        if args.open:webbrowser.open(addr)
        with server:server.serve_forever()
        return
    raise RuntimeError('No local port available')
if __name__=='__main__':main()
