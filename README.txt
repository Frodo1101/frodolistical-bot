TWO FRODO BOTS — ONE RENDER SERVICE

DM bot @FrodolisticalBot: /auto /approve /pause /clear.
Personal assistant @FrodolifyBot: chat directly; /new /help /status.
Both are restricted to your numeric Telegram user ID. DM replies also need your existing Telegram Business connection. Gemini quota is shared. Memory and drafts remain temporary and reset on restart. DM bot starts in approval mode. Text only.

MIGRATION
1. Keep credentials private. Extract this ZIP and upload files to a private GitHub repo. Repository root must contain main.py, requirements.txt, dm_bot/ and personal_bot/. Include folder contents and .env.example; exclude actual .env. Browser uploads do not enforce gitignore.
2. Send /start to BOTH bots from your own Telegram account.
3. In your existing DM bot Render service, switch the connected repository to this combined repo (or replace the old repo contents with this package).
4. If a separate FrodolifyBot Render service exists, SUSPEND it. Stop local copies of either bot. Only one polling copy per token may run.
5. Set these Render environment variables:
DM_BOT_TOKEN = token for @FrodolisticalBot
ASSISTANT_BOT_TOKEN = token for @FrodolifyBot
GEMINI_API_KEY = existing Google AI Studio key
TELEGRAM_OWNER_ID = your numeric ID
GEMINI_MODEL = gemini-3.5-flash-lite
Old TELEGRAM_BOT_TOKEN is unused; you may remove it.
6. Build: pip install -r requirements.txt
Start: python -u main.py
Health check: /health
Root directory: empty when main.py is at repo root.
7. Deploy. Same Render service keeps its current URL and existing uptime monitor URL. /health returns {"status":"ok","bots":2} only when BOTH bots recently polled successfully. It does not check Gemini quota.
8. Test new DM in approval mode, then chat with @FrodolifyBot. If desired send /auto to DM bot only. Check no separate service remains running.

Local optional: copy .env.example to .env, fill values, pip install -r requirements.txt, python main.py. Never run local while Render is polling.

Render free hours are shared across services. One instance running both bots consumes one instance's hours, but restarts, quotas, outbound traffic/bandwidth limits and free-plan suspension remain possible. Gemini free-tier text may be used by Google to improve its products; avoid sensitive information. This package cannot deploy or migrate accounts on its own. Tests use fake credentials, not live keys.
