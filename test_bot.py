import unittest, time
from bot import Assistant

class Tests(unittest.TestCase):
    def setUp(self):
        self.a = Assistant({'owner':1,'token':'fake','key':'fake'})
        self.sent=[]
        def tg(method, **kw):
            self.sent.append((method,kw))
            return {'user':{'id':1},'is_enabled':True,'rights':{'can_reply':True}}
        self.a.tg=tg
        self.a.generate=lambda h: 'Hello!'
    def incoming(self, sender=2):
        return {'business_message':{'business_connection_id':'c','chat':{'id':2,'type':'private'},'from':{'id':sender,'first_name':'Test'},'text':'Hi','date':int(time.time())}}
    def command(self, t, owner=1):
        self.a.update({'message':{'from':{'id':owner},'chat':{'type':'private'},'text':t}})
    def callback(self, action, ident, owner=1):
        self.a.update({'callback_query':{'id':'q','from':{'id':owner},'data':action+':'+ident}})
    def test_approval_send_once(self):
        self.a.update(self.incoming()); self.assertEqual(len(self.a.pending),1)
        ident=next(iter(self.a.pending)); self.callback('send',ident); self.callback('send',ident)
        self.assertEqual(sum(method == 'sendMessage' and 'business_connection_id' in kw for method,kw in self.sent),1)
    def test_unauthorized(self):
        self.command('/auto',99); self.assertEqual(self.a.mode,'approve')
        self.a.update(self.incoming()); ident=next(iter(self.a.pending))
        self.callback('send',ident,99); self.assertIn(ident,self.a.pending)
    def test_auto_pause(self):
        self.command('/auto'); self.a.update(self.incoming())
        self.assertTrue(any(method == 'sendMessage' and 'business_connection_id' in kw for method,kw in self.sent))
        self.command('/pause'); n=len(self.sent); self.a.update(self.incoming()); self.assertEqual(n,len(self.sent))
    def test_edit_skip(self):
        self.a.update(self.incoming()); ident=next(iter(self.a.pending)); self.callback('edit',ident)
        self.command('Replacement'); p=next(iter(self.a.pending.values())); self.assertEqual(p['text'],'Replacement')
        self.callback('skip',next(iter(self.a.pending))); self.assertFalse(self.a.pending)
    def test_takeover(self):
        self.a.update(self.incoming()); self.a.update(self.incoming(1)); self.assertFalse(self.a.pending)
        self.command('/auto'); self.a.update(self.incoming()); self.assertFalse(any(method == 'sendMessage' and 'business_connection_id' in kw for method,kw in self.sent))
    def test_expired(self):
        with self.assertRaises(RuntimeError): self.a.send({'cid':'c','chat':2,'date':time.time()-86400,'text':'Hi'})
    def test_wrong_connection(self):
        self.a.connections['c']={'user':{'id':99},'is_enabled':True,'rights':{'can_reply':True}}
        self.a.update(self.incoming()); self.assertFalse(self.a.pending)

if __name__=='__main__': unittest.main()
