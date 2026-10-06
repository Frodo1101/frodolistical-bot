"""Render entry point: a health endpoint and one Telegram polling process."""
import os, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from bot import Assistant, load_config

def health_handler(assistant):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in ('/', '/health'):
                self.send_response(404); self.end_headers(); return
            healthy = time.time() - assistant.last_poll < 180
            body = b'{"status":"ok"}' if healthy else b'{"status":"starting_or_disconnected"}'
            self.send_response(200 if healthy else 503)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers(); self.wfile.write(body)
        def do_HEAD(self):
            if self.path not in ('/', '/health'):
                self.send_response(404)
            else:
                self.send_response(200 if time.time()-assistant.last_poll < 180 else 503)
            self.end_headers()
        def log_message(self, *args): pass
    return Handler

def main():
    assistant = Assistant(load_config())
    server = ThreadingHTTPServer(('0.0.0.0', int(os.environ.get('PORT','10000'))), health_handler(assistant))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        assistant.run()
    finally:
        server.shutdown(); server.server_close()

if __name__ == '__main__': main()
