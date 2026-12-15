import http.server, os, time, urllib.parse
LOG = open(os.environ.get('TUTORIAL_WORK', '/tmp/suiteschat-tutorial') + '/marks.log', 'a', buffering=1)
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.urlparse(self.path)
        n = urllib.parse.parse_qs(q.query).get('n', ['?'])[0]
        LOG.write(f"{time.time():.3f} {n}\n")
        self.send_response(200); self.end_headers(); self.wfile.write(b'ok')
    def log_message(self, *a): pass
http.server.HTTPServer(('127.0.0.1', 8765), H).serve_forever()
