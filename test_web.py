import threading,time,unittest,urllib.request,urllib.error
from types import SimpleNamespace
from http.server import ThreadingHTTPServer
from web import health_handler
class WebTests(unittest.TestCase):
    def test_health(self):
        state=SimpleNamespace(last_poll=time.time())
        server=ThreadingHTTPServer(('127.0.0.1',0),health_handler(state))
        threading.Thread(target=server.serve_forever,daemon=True).start()
        base='http://127.0.0.1:'+str(server.server_port)
        try:
            with urllib.request.urlopen(base+'/health') as r:
                self.assertEqual(r.status,200);self.assertEqual(r.read(),b'{"status":"ok"}')
            state.last_poll=0
            with self.assertRaises(urllib.error.HTTPError) as caught:urllib.request.urlopen(base+'/health')
            self.assertEqual(caught.exception.code,503)
            with self.assertRaises(urllib.error.HTTPError) as caught:urllib.request.urlopen(base+'/.env')
            self.assertEqual(caught.exception.code,404)
        finally:server.shutdown();server.server_close()
if __name__=='__main__':unittest.main()
