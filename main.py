import importlib.util, os, re, threading, time
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer

ROOT=Path(__file__).resolve().parent

def module(name,folder):
    spec=importlib.util.spec_from_file_location(name,ROOT/folder/'bot.py')
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    return result

def settings():
    from dotenv import load_dotenv
    load_dotenv(ROOT/'.env',override=False)
    required=['DM_BOT_TOKEN','ASSISTANT_BOT_TOKEN','GEMINI_API_KEY','TELEGRAM_OWNER_ID']
    values={k:os.environ.get(k,'').strip() for k in required}
    missing=[k for k,v in values.items() if not v or v.startswith('YOUR_')]
    if missing:raise RuntimeError('Set '+', '.join(missing)+' in Render Environment or .env.')
    if values['DM_BOT_TOKEN']==values['ASSISTANT_BOT_TOKEN']:raise RuntimeError('The two bot tokens must be different.')
    try:
        owner=int(values['TELEGRAM_OWNER_ID'])
        if owner<=0:raise ValueError
    except ValueError:raise RuntimeError('TELEGRAM_OWNER_ID must be your positive numeric ID.') from None
    model=os.environ.get('GEMINI_MODEL','gemini-3.5-flash-lite').strip()
    if not re.fullmatch(r'[a-zA-Z0-9._-]+',model):raise RuntimeError('Invalid GEMINI_MODEL.')
    common={'owner':owner,'key':values['GEMINI_API_KEY'],'model':model}
    return dict(common,token=values['DM_BOT_TOKEN']),dict(common,token=values['ASSISTANT_BOT_TOKEN'])

def handler(bots,failed):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in ('/','/health'):
                self.send_response(404);self.end_headers();return
            healthy=not failed.is_set() and all(time.time()-b.last_poll<180 for b in bots)
            body=b'{"status":"ok","bots":2}' if healthy else b'{"status":"starting_or_disconnected"}'
            self.send_response(200 if healthy else 503)
            self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)))
            self.end_headers();self.wfile.write(body)
        def log_message(self,*args):pass
    return Handler

def main():
    configs=settings()
    dm=module('frodo_dm','dm_bot').Assistant(configs[0])
    personal=module('frodo_personal','personal_bot').Assistant(configs[1])
    failed=threading.Event()
    def worker(bot,label):
        try:bot.run()
        except Exception as e:
            # Never print arbitrary exception bodies containing credentials or URLs.
            print(label+' stopped: '+type(e).__name__+'. Check token, /start and existing webhook.',flush=True)
        finally:failed.set()
    server=ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','10000'))),handler([dm,personal],failed))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    for b,label in [(dm,'DM bot'),(personal,'Personal assistant')]:
        threading.Thread(target=worker,args=(b,label),daemon=True).start()
    try:
        # Exit on fatal bot failure so Render restarts the whole process.
        if failed.wait():raise RuntimeError('A bot stopped; review settings and remove duplicate polling copies.')
    finally:server.shutdown();server.server_close()

if __name__=='__main__':main()
