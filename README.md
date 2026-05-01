# Telegram Spell Messaging Tool

This is a local Python tool that signs in to your Telegram user account and sends messages on your behalf.

It includes a simple spell checker command:
- `/spell <chat> | <message>` -> shows corrected text, then asks before sending
- `/send <chat> | <message>` -> sends as-is

## 1) Create Telegram API credentials

1. Open [https://my.telegram.org](https://my.telegram.org)
2. Log in with your Telegram account
3. Go to `API development tools`
4. Create an app and copy:
   - `api_id`
   - `api_hash`

## 2) Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`:

```env
API_ID=your_api_id
API_HASH=your_api_hash
SESSION_NAME=desktop_user_session
```

## 3) Run

```bash
python main.py
```

On first run it asks for:
- phone number
- Telegram login code
- (optional) 2FA password

Then you can use:

```text
/spell username_or_chat_id | Helo I hop you are doin well
/send username_or_chat_id | hello from my desktop script
/quit
```

## Notes

- This uses your Telegram user session (not a bot token).
- Session data is saved locally in a `.session` file named by `SESSION_NAME`.
- Keep your `.env` and session file private.
