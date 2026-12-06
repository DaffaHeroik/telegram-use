# telegram-use

**Telegram MTProto tools for AI agents.** `telegram-use` is a local MCP server built on Telethon. It can read Telegram chats and messages through the logged-in account you configure, and optionally exposes account-level actions when you explicitly enable them.

> **Status:** This repository is being maintained again. Review the security notes and test it with a non-critical account or read-only configuration before relying on it. Telegram behavior and rate limits can change; no performance figure is guaranteed.

## Features

- Read chat lists, chat history, search messages, and request per-chat digests.
- Batch chat reads and agent helpers for bounded reads, threads, and triage.
- Optional send/edit/delete/forward/file/read-status actions, disabled by default.
- Local MCP stdio server; credentials and session files stay on your machine.

## Requirements

- Python 3.11 or newer.
- A Telegram API ID and API hash from [my.telegram.org](https://my.telegram.org).
- A Telethon user session. This project acts as a **user client**, not a Telegram Bot API client.

## Install

```bash
git clone https://github.com/DaffaHeroik/telegram-use.git
cd telegram-use
python3 -m venv .venv
source .venv/bin/activate             # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Create a private credentials file and keep it outside the repository:

```bash
mkdir -p "$HOME/.config/telegram-use"
chmod 700 "$HOME/.config/telegram-use"
cat > "$HOME/.config/telegram-use/telegram.env" <<'EOF_ENV'
TG_API_ID=your_api_id
TG_API_HASH=your_api_hash
EOF_ENV
chmod 600 "$HOME/.config/telegram-use/telegram.env"
```

Set the environment and create the Telethon session interactively:

```bash
export TG_ENV_FILE="$HOME/.config/telegram-use/telegram.env"
export TG_SESSION_PATH="$HOME/.config/telegram-use/session"
python -c 'import os; from telethon.sync import TelegramClient; from pathlib import Path; e=dict(line.strip().split("=", 1) for line in Path(os.environ["TG_ENV_FILE"]).read_text().splitlines() if "=" in line and not line.lstrip().startswith("#")); c=TelegramClient(os.environ["TG_SESSION_PATH"], int(e["TG_API_ID"]), e["TG_API_HASH"]); c.start(); c.disconnect()'
python setup_check.py
```

The first login prompts for your phone number and Telegram login code. Never commit or share the `.session` file, API hash, or login code. Treat the session file as account access.

## Run

Start the MCP stdio server from your client configuration:

```bash
python server.py serve
```

Example client config shape (adapt the keys to your MCP client):

```json
{
  "mcpServers": {
    "telegram-use": {
      "command": "/absolute/path/to/telegram-use/.venv/bin/python",
      "args": ["/absolute/path/to/telegram-use/server.py", "serve"],
      "env": {
        "TG_ENV_FILE": "/home/you/.config/telegram-use/telegram.env",
        "TG_SESSION_PATH": "/home/you/.config/telegram-use/session"
      }
    }
  }
}
```

For a local read-only smoke check after setup:

```bash
python server.py call me '{}'
python server.py call list_chats '{"limit":5}'
```

## Configuration

Required environment variables:

| Variable | Meaning |
|---|---|
| `TG_ENV_FILE` | File containing `TG_API_ID` and `TG_API_HASH`. |
| `TG_SESSION_PATH` | Telethon session path without the `.session` suffix. |

Optional:

| Variable | Default | Meaning |
|---|---:|---|
| `TG_CACHE_DIR` | `./cache` | Local response-cache directory. |
| `TG_CACHE_TTL` | `300` | Cache lifetime in seconds. |
| `TG_ALLOW_SEND` | `0` | Must be `1` to enable mutating actions. Keep unset for read-only use. |
| `TG_SANDBOX` | `0` | Enable the peer allowlist guard for mutating actions. |
| `TG_SAFE_PEERS` | empty | Comma-separated allowed peer IDs/usernames when sandbox is enabled. |

## Tools

The server advertises tools including `me`, `list_chats`, `read_chat`, `batch_read`, `search_messages`, `digest`, `chat_info`, `smart_read`, `thread`, and `digest2`. It also includes `send_message`, `edit_message`, `delete_messages`, `forward_messages`, `send_file`, and `mark_read`; these write or change account state and are guarded by `TG_ALLOW_SEND=1` in the code. See [`server.py`](server.py) for the live schemas and full tool list.

## Security and responsible use

- This is a **user-client** integration: it can access data available to the configured Telegram account. Use it only with an account you control and in accordance with Telegram's terms and applicable law.
- Keep API credentials and `.session` files private, use restrictive file permissions, and never put them in source control, logs, or prompts.
- Start with `TG_ALLOW_SEND` unset. Enabling it permits account actions such as sending, editing, deleting, forwarding, and marking messages read. Review each requested action and destination carefully.
- `TG_SANDBOX=1` and `TG_SAFE_PEERS` are additional controls, not a substitute for checking the code and action. Test their behavior before relying on them.
- Protect MCP client access: tools may expose private messages, contact details, and account metadata to that client.
- Respect Telegram rate limits and stop if Telegram returns flood-wait or account warnings. This project makes no guarantee of avoiding restrictions.

## Development

```bash
python -m compileall -q .
```

Issues and pull requests are welcome. Please include the Python version and a minimal reproduction, and do not attach credentials, message contents, or session files.

## License

MIT. See [`LICENSE`](LICENSE).
