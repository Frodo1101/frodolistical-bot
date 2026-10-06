import os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import bot

class ConfigurationTests(unittest.TestCase):
    def test_file_and_environment_precedence(self):
        with tempfile.TemporaryDirectory() as temp:
            Path(temp,'.env').write_text('TELEGRAM_BOT_TOKEN=file-token\nGEMINI_API_KEY=file-key\nTELEGRAM_OWNER_ID=123\n')
            with patch.object(bot,'ROOT',Path(temp)), patch.dict(os.environ,{'GEMINI_API_KEY':'host-key'},clear=True):
                c=bot.load_config()
                self.assertEqual(c['token'],'file-token'); self.assertEqual(c['key'],'host-key')
                self.assertEqual(c['owner'],123)
    def test_missing_and_invalid(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(bot,'ROOT',Path(temp)):
            with patch.dict(os.environ,{},clear=True), self.assertRaisesRegex(RuntimeError,'TELEGRAM_BOT_TOKEN'):
                bot.load_config()
            with patch.dict(os.environ,{'TELEGRAM_BOT_TOKEN':'private-token','GEMINI_API_KEY':'private-key','TELEGRAM_OWNER_ID':'abc'},clear=True):
                with self.assertRaises(RuntimeError) as caught: bot.load_config()
                self.assertNotIn('private-key',str(caught.exception))
    def test_placeholders_rejected(self):
        with patch.dict(os.environ,{'TELEGRAM_BOT_TOKEN':'YOUR_TOKEN','GEMINI_API_KEY':'YOUR_KEY','TELEGRAM_OWNER_ID':'YOUR_ID'},clear=True), self.assertRaises(RuntimeError):
            bot.load_config()

if __name__=='__main__': unittest.main()
