"""Start Formation Lens in your browser.

    python start.py            (or double-click "Start Formation Lens.bat" on Windows)

Serves the dashboard folder at http://localhost:8000 (or the next free port) and opens it
in your default browser. Keep this window open while you use the dashboard; press Ctrl+C to stop.
"""
import functools, http.server, socket, socketserver, sys, threading, webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'dashboard'


def free_port(start=8000):
    for port in range(start, start + 50):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(('127.0.0.1', port)) != 0:
                return port
    raise SystemExit('No free port between 8000 and 8049.')


class Quiet(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript'}
    def log_message(self, *args):
        pass


def main():
    if not (ROOT / 'index.html').exists():
        raise SystemExit(f'Could not find {ROOT / "index.html"}. Keep start.py next to the dashboard folder.')
    port = int(sys.argv[1]) if len(sys.argv) > 1 else free_port()
    handler = functools.partial(Quiet, directory=str(ROOT))
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(('127.0.0.1', port), handler) as httpd:
        url = f'http://localhost:{port}/'
        print(f'\n  Formation Lens is running at {url}\n  Opening your browser... (press Ctrl+C here to stop)\n')
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print('\n  Stopped.')


if __name__ == '__main__':
    main()
