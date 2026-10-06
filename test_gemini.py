import unittest
from unittest.mock import patch
from bot import Assistant

class GeminiTests(unittest.TestCase):
    def test_payload_and_response(self):
        a=Assistant({'owner':1,'key':'fake','token':'fake'})
        response={'candidates':[{'content':{'parts':[{'text':'hidden','thought':True},{'text':'Hi!'}]}}]}
        with patch('bot.request',return_value=response) as req:
            self.assertEqual(a.generate([{'role':'user','content':'Hi'},{'role':'assistant','content':'Hello'},{'role':'user','content':'How are you?'}]),'Hi!')
            url,data,key=req.call_args.args
            self.assertIn(':generateContent',url); self.assertEqual(key,'fake')
            self.assertEqual(data['contents'][1]['role'],'model')
            self.assertIn('systemInstruction',data)
    def test_blocked_response(self):
        a=Assistant({'owner':1,'key':'fake','token':'fake'})
        with patch('bot.request',return_value={'promptFeedback':{'blockReason':'SAFETY'}}), self.assertRaises(RuntimeError):
            a.generate([{'role':'user','content':'Hello'}])

if __name__=='__main__': unittest.main()
