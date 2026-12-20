"""Local presentation server using the original coursework solver. No extra packages."""
import json
import sys
import webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'src'))
from algorithms import ALGORITHMS
from puzzle import verify_solution, validate_state
class Handler(BaseHTTPRequestHandler):
    def reply(self, payload, status=200, mime='application/json'):
        data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path in ('/', '/index.html'):
            self.reply((ROOT / 'index.html').read_bytes(), mime='text/html; charset=utf-8')
        elif self.path == '/api/health':
            self.reply({'engine': 'python'})
        else:
            self.reply({'error': 'Not found'}, 404)
    def do_POST(self):
        if self.path != '/api/solve':
            return self.reply({'error': 'Not found'}, 404)
        try:
            size = int(self.headers.get('Content-Length', 0))
            if not 0 < size <= 4096:
                raise ValueError('Invalid request size')
            request = json.loads(self.rfile.read(size))
            state, algorithm = request['state'], request['algorithm']
            if algorithm not in ALGORITHMS or not validate_state(state):
                raise ValueError('Invalid puzzle or algorithm')
            result = ALGORITHMS[algorithm](tuple(state))
            data = vars(result).copy()
            data['verified'] = verify_solution(tuple(state), result.moves) if result.moves is not None else None
            self.reply(data)
        except (ValueError, KeyError, TypeError) as exc:
            self.reply({'error': str(exc)}, 400)
if __name__ == '__main__':
    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    url = 'http://127.0.0.1:%s/' % server.server_address[1]
    print('Presentation:', url, '\nKeep this terminal open. Press Ctrl+C to stop.', flush=True)
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
