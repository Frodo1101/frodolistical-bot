import os,time,threading,unittest,urllib.request,urllib.error
from unittest.mock import patch
from types import SimpleNamespace
from http.server import ThreadingHTTPServer
from main import module,settings,handler
class Tests(unittest.TestCase):
    def test_modules_independent(self):
        dm=module('testdm','dm_bot');ai=module('testai','personal_bot')
        self.assertNotEqual(dm.ROOT,ai.ROOT)
        c={'owner':1,'token':'fake','key':'fake','model':'gemini-3.5-flash-lite'}
        self.assertEqual(dm.Assistant(c).mode,'approve');self.assertEqual(ai.Assistant(c).history,[])
    def test_token_routing(self):
        env={'DM_BOT_TOKEN':'dm','ASSISTANT_BOT_TOKEN':'ai','GEMINI_API_KEY':'fake','TELEGRAM_OWNER_ID':'1'}
        with patch.dict(os.environ,env,clear=True):
            dm,ai=settings();self.assertEqual(dm['token'],'dm');self.assertEqual(ai['token'],'ai')
        env['ASSISTANT_BOT_TOKEN']='dm'
        with patch.dict(os.environ,env,clear=True),self.assertRaises(RuntimeError):settings()
    def test_health_both(self):
        bots=[SimpleNamespace(last_poll=time.time()),SimpleNamespace(last_poll=time.time())]
        failed=threading.Event();server=ThreadingHTTPServer(('127.0.0.1',0),handler(bots,failed))
        threading.Thread(target=server.serve_forever,daemon=True).start();url='http://127.0.0.1:'+str(server.server_port)+'/health'
        try:
            with urllib.request.urlopen(url) as r:self.assertEqual(r.read(),b'{"status":"ok","bots":2}')
            bots[1].last_poll=0
            with self.assertRaises(urllib.error.HTTPError) as e:urllib.request.urlopen(url)
            self.assertEqual(e.exception.code,503)
        finally:server.shutdown();server.server_close()
if __name__=='__main__':unittest.main()
