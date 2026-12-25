"""Regenerate the verified manifest before packing the same files."""
from pathlib import Path
import tempfile
from threading import Thread
from http.server import ThreadingHTTPServer
from serve import Assets
import check_deliverables
from package_viewer import build,test

if __name__=='__main__':
    temp=Path(__file__).resolve().parents[2]/'tmp'
    temp.mkdir(exist_ok=True)
    tempfile.tempdir=str(temp)
    with ThreadingHTTPServer(('127.0.0.1', 0), Assets) as server:
        check_deliverables.URL = f'http://127.0.0.1:{server.server_port}/'
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            check_deliverables.proof()
        finally:
            server.shutdown()
    test(build())
