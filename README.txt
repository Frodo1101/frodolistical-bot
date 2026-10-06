FRDOLISTICALBOT — WINDOWS STARTER

1. Install Python 3.11 or newer from https://www.python.org/downloads/windows/ (include the Python launcher).
2. Extract this ZIP into a private folder. Do not run it from inside the ZIP.
3. Open .env in Notepad. Fill TELEGRAM_BOT_TOKEN and GEMINI_API_KEY privately.
4. Set TELEGRAM_OWNER_ID to your numeric Telegram user ID, not your @username. Send /start to your bot first. To find your ID without third-party bots, run: py -3 find_owner_id.py. Select your own matching account from the output, then enter its ID in .env. Do not run the bot while using discovery.
5. Double-click Start.bat. It installs python-dotenv and loads .env automatically.
6. In Telegram Settings > Telegram Business > Chatbots, connect @FrodolisticalBot with read/reply access. Enable Business Mode in BotFather first. Start with one test contact.
7. Have that contact send a NEW text message. A draft should arrive privately in your bot chat. Send, Edit, or Skip it.
8. /auto enables immediate automatic replies. /approve returns to approval. /pause stops processing new incoming messages. Pending drafts remain manually sendable; /clear removes them and local memory. /cancel cancels an edit.

Automatic mode is immediate, not delayed. After you send a message yourself, the assistant pauses that chat for 30 minutes when Telegram delivers the outgoing message update. Bot replies have a 30-second cooldown per chat. Messages arriving during cooldown are skipped. Start in approval mode after EVERY restart. Use Telegram's per-chat bot pause for explicit takeover.

Keep the computer awake, connected to the internet, and the window open. Closing it stops the assistant. This is a local starter, not hosted 24/7. Text only: photos, voice notes and files are ignored. It sees new messages delivered while running and up to 12 recent text messages held in memory, not your full historical inbox. Drafts expire after 23 hours or a newer message from the same contact. Telegram reply permissions normally have a 24-hour incoming-message window.

Privacy: selected chat text is sent to Gemini to generate responses. History/drafts stay in RAM;  .env stores your two secrets in plain text locally. Never share .env or any old config.json, upload this configured folder, or screenshot keys. Edit style.txt to personalize tone and add facts you are comfortable sharing. Changes apply to the next generation. Gemini free tier is limited; keep the project on the free tier. Google may use free-tier inputs and outputs to improve its products, so avoid sensitive DMs. Auto mode can make mistakes; verify approval mode first.

Problems: If py is not recognized, reinstall Python with its launcher, or run python bot.py in this folder. A 400/403 may indicate a key or access problem; 404 may indicate model availability; 429 may mean free quota exhaustion or a rate limit. The program avoids printing API response bodies or secrets. Edit .env to update settings. The program no longer reads config.json. Remove your old config.json after copying its values privately into .env. Do not run multiple copies or attach another bot service/webhook. After an ambiguous sending error, inspect the recipient chat before retrying; automatic resend is avoided.

Verification: included offline tests cover mode controls, unauthorized users, approval send/edit/skip, takeover, and expired reply rejection. Real Telegram/Gemini calls require your local keys and have not been live-tested here.

GITHUB / RENDER HOSTING
Upload only source files to a PRIVATE repository. Do not upload .env, config.json, caches, or the ZIP. Gitignore protects git commands, not manual browser uploads.
Repository root must contain bot.py, web.py, style.txt, requirements.txt, .gitignore and .env.example. Test files and README may also be committed.
Render: New > Web Service > connect GitHub > select repository.
Language: Python 3. Build: pip install -r requirements.txt
Start: python -u web.py
Health check: /health
Plan: Free, if available for your account.
Add TELEGRAM_BOT_TOKEN, GEMINI_API_KEY, TELEGRAM_OWNER_ID and GEMINI_MODEL=gemini-3.5-flash-lite in Render environment settings. Do not upload .env.
STOP the laptop bot before deploying; only one polling instance can run. If Render overlaps instances during deployment, Telegram may briefly report a conflict; stop all duplicate services and wait for the new instance.
After deployment, open https://YOUR-SERVICE.onrender.com/health. It should return status ok once Telegram polling succeeds. Ask a contact for a new test message in approval mode. Each restart clears memory/drafts and resets to approval mode; messages accumulated during downtime are discarded.
For an HTTP uptime monitor, use the /health URL with an interval below 15 minutes, e.g. 5 minutes if supported. This adds inbound traffic but is not a guarantee of continuous availability. Render free services have monthly limits, may restart or be suspended, and sleep after 15 minutes without inbound traffic. Polling Telegram does not count as inbound HTTP traffic. Check current Render docs at https://render.com/docs/free.
The health endpoint exposes only status, no secrets or messages. It becomes unavailable (503) if no successful Telegram poll for 180 seconds. It does not test Gemini quota, so use test_ai.py or a new DM for that.
No GitHub push, live deployment, or uptime monitor configuration has been performed here.

Run offline tests: py -3 -m unittest discover -v

UPDATING FROM OPENAI VERSION
Stop the old bot. Extract into a NEW folder. Copy your Telegram token and owner ID privately from your old .env. Set GEMINI_API_KEY to your new Google AI Studio key. No OpenAI key is required. Do not run both copies. Run test_ai.py before testing a new DM. No deployment or live-key testing was done here.
