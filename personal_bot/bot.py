import json, os, re, time, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent

class APIError(RuntimeError):
    pass

def request(url, data, key=None):
    headers = {'Content-Type':'application/json'}
    if key: headers['x-goog-api-key'] = key
    try:
        with urllib.request.urlopen(urllib.request.Request(url, json.dumps(data).encode(), headers), timeout=65) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        hints = {400:'Check API key and request settings.',401:'Check credentials.',
                 403:'Check API key permissions and model access.',404:'Check model availability.',
                 409:'Another copy may be polling this bot.',429:'Quota or rate limit reached. Wait or check your free-tier quota.'}
        raise APIError('HTTP '+str(e.code)+': '+hints.get(e.code,'Service request failed.')) from None
    except (urllib.error.URLError, TimeoutError):
        raise APIError('Connection timed out or could not reach the service.') from None

def load_config():
    from dotenv import load_dotenv
    load_dotenv(ROOT/'.env', override=False)
    names={'token':'TELEGRAM_BOT_TOKEN','key':'GEMINI_API_KEY','owner':'TELEGRAM_OWNER_ID'}
    config={k:os.environ.get(v,'').strip() for k,v in names.items()}
    missing=[v for k,v in names.items() if not config[k] or config[k].startswith('YOUR_')]
    if missing: raise APIError('Set '+', '.join(missing)+' in .env or Render Environment.')
    try:
        config['owner']=int(config['owner'])
        if config['owner']<=0:raise ValueError
    except ValueError:raise APIError('TELEGRAM_OWNER_ID must be your positive numeric user ID.') from None
    config['model']=os.environ.get('GEMINI_MODEL','gemini-3.5-flash-lite').strip()
    if not re.fullmatch(r'[a-zA-Z0-9._-]+',config['model']):raise APIError('Invalid GEMINI_MODEL.')
    return config

def chunks(text, size=3500):
    # Unicode codepoints <=3500 also stay within Telegram's character limit.
    for i in range(0,len(text),size):yield text[i:i+size]

class Assistant:
    def __init__(self,config):
        self.c=config;self.history=[];self.last_poll=0
    def tg(self,method,**data):
        result=request('https://api.telegram.org/bot'+self.c['token']+'/'+method,data)
        if not result.get('ok'):raise APIError('Telegram rejected '+method)
        return result['result']
    def reply(self,text):
        for chunk in chunks(text):self.tg('sendMessage',chat_id=self.c['owner'],text=chunk)
    def generate(self,history):
        system=(ROOT/'instructions.txt').read_text(encoding='utf-8')
        data={'systemInstruction':{'parts':[{'text':system}]},
              'contents':history,'generationConfig':{'maxOutputTokens':2048}}
        result=request('https://generativelanguage.googleapis.com/v1beta/models/'+self.c['model']+':generateContent',data,self.c['key'])
        candidates=result.get('candidates',[])
        parts=candidates[0].get('content',{}).get('parts',[]) if candidates else []
        text=''.join(p.get('text','') for p in parts if not p.get('thought')).strip()
        if not text:raise APIError('Gemini returned no text; the response may have been blocked. Try rephrasing.')
        if candidates[0].get('finishReason')=='MAX_TOKENS':text+='\n\n[Response limit reached. Ask me to continue.]'
        return text[:12000]
    def update(self,u):
        m=u.get('message',{})
        if m.get('from',{}).get('id')!=self.c['owner'] or m.get('chat',{}).get('id')!=self.c['owner'] or m.get('chat',{}).get('type')!='private':return
        text=m.get('text','')
        command=text.split()[0].split('@')[0] if text else ''
        if command in ('/start','/help'):
            self.reply('Hi! I am Frodolify, your private AI assistant. Send a question, ask for study help, a draft, or a translation.\n\n/new or /clear — reset chat memory\n/status — check settings\n/help — commands\n\nText only. No live web search or scheduled reminders. Memory resets on restart.');return
        if command in ('/new','/clear'):
            self.history=[];self.reply('Conversation memory cleared. What would you like to work on?');return
        if command=='/status':
            self.reply('Private assistant active.\nModel: '+self.c['model']+'\nRemembered messages: '+str(len(self.history))+'\nMemory is temporary; Gemini free-tier quota is shared by apps using the same project.');return
        if command.startswith('/'):
            self.reply('Unknown command. Use /help.');return
        if not text:
            self.reply('This version accepts text. Please type your question or paste the text.');return
        if len(text)>8000:
            self.reply('Please split this into messages of at most 8,000 characters.');return
        if time.time()-m.get('date',0)>300:return
        self.tg('sendChatAction',chat_id=self.c['owner'],action='typing')
        # Keep full user/model pairs so history begins with a user turn.
        trial=self.history[-10:]+[{'role':'user','parts':[{'text':text}]}]
        answer=self.generate(trial)
        self.reply(answer)
        self.history=(trial+[{'role':'model','parts':[{'text':answer}]}])[-12:]
    def run(self):
        me=self.tg('getMe')
        if me.get('username','').lower()!='frodolifybot':raise APIError('This token belongs to a different bot. Use @FrodolifyBot token.')
        if self.tg('getWebhookInfo').get('url'):raise APIError('An existing webhook is active. Disconnect the old service before polling.')
        updates=self.tg('getUpdates',offset=-1,timeout=0)
        offset=updates[-1]['update_id']+1 if updates else 0
        self.reply('Frodolify is online. Send /help or ask me anything.')
        while True:
            try:
                updates=self.tg('getUpdates',offset=offset,timeout=20,allowed_updates=['message'])
                self.last_poll=time.time()
                for u in updates:
                    offset=u['update_id']+1
                    try:self.update(u)
                    except Exception as e:
                        error=str(e) if isinstance(e,APIError) else 'Unexpected processing error.'
                        print(error,flush=True)
                        try:self.reply(error+'\nIf an answer was partly delivered, check before retrying.')
                        except Exception:pass
            except APIError as e:
                print(str(e),flush=True);time.sleep(5)

if __name__=='__main__':
    try:Assistant(load_config()).run()
    except KeyboardInterrupt:print('Stopped.')
    except APIError as e:print(str(e))
