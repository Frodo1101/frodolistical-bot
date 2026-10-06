"""Read your bot's /start updates to identify your numeric user ID locally."""
from dotenv import load_dotenv
from bot import ROOT, request
import os

if __name__ == '__main__':
    load_dotenv(ROOT / '.env', override=False)
    token = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
    if not token or token.startswith('YOUR_'):
        raise SystemExit('Fill TELEGRAM_BOT_TOKEN in .env first.')
    print('Send /start to your bot from your own account before running this. Stop other bot copies.')
    try:
        result = request('https://api.telegram.org/bot'+token+'/getUpdates', {'timeout':0})
        found = False
        for update in result.get('result', []):
            message = update.get('message', {})
            user = message.get('from', {})
            if message.get('text', '').split(' ')[0] == '/start':
                found = True
                print(user.get('first_name'), '@'+user.get('username',''), 'ID:', user.get('id'))
        if not found: print('No /start found. Send it again, then rerun. Check for an existing webhook if needed.')
    except Exception:
        print('Could not read updates. Check token, internet, and that no other bot service is running.')
