"""Local/demo HTTP server. Put behind an authenticated, rate-limited service in production."""
import http.server, json, os, subprocess, sys, threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAX_BODY = 280_000
slots = threading.BoundedSemaphore(2)

class Handler(http.server.BaseHTTPRequestHandler):
    def reply(self, code, body, kind='application/json; charset=utf-8'):
        self.send_response(code)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)
    def data(self, code, data): self.reply(code, json.dumps(data).encode())
    def do_GET(self):
        if self.path.split('?')[0] == '/': self.reply(200, (ROOT/'index.html').read_bytes(), 'text/html; charset=utf-8')
        elif self.path == '/health': self.data(200, {'status':'ok'})
        else: self.data(404, {'error':'Not found'})
    def do_POST(self):
        if self.path != '/api/obfuscate': return self.data(404, {'error':'Not found'})
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if length <= 0 or length > MAX_BODY: return self.data(413, {'error':'Request too large (max 256 KB source).'})
            obj = json.loads(self.rfile.read(length))
            source = obj.get('source')
            if not isinstance(source, str) or not source.strip(): return self.data(400, {'error':'Please enter source code.'})
            if len(source.encode()) > 256_000: return self.data(413, {'error':'Source is too large (max 256 KB).'})
            if obj.get('mode') not in ('lightweight','native','vm'): return self.data(400, {'error':'Invalid mode.'})
            if not slots.acquire(blocking=False): return self.data(429, {'error':'Engine busy. Try again shortly.'})
            try:
                result = subprocess.run([sys.executable, str(ROOT/'worker.py')], input=json.dumps({'source':source,'mode':obj['mode']}), text=True, capture_output=True, cwd=ROOT, timeout=20)
                data = json.loads(result.stdout)
                self.data(200 if result.returncode == 0 else 400, data)
            except subprocess.TimeoutExpired: self.data(408, {'error':'Processing timed out.'})
            except Exception: self.data(500, {'error':'Engine failed to process the request.'})
            finally: slots.release()
        except (ValueError, TypeError, AttributeError, json.JSONDecodeError): self.data(400, {'error':'Invalid request.'})
    def log_message(self, fmt, *args): pass

if __name__ == '__main__':
    port = int(os.environ.get('PORT', '8000'))
    http.server.ThreadingHTTPServer(('0.0.0.0', port), Handler).serve_forever()
