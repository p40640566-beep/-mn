# Likor OSINT Bot

A professional, async Telegram bot that exposes the full [Likor API](http://lmpujqh6j55fh5imtkyves4ksffjc2lcvlldtcnkn4efjtqmvxkvy3yd.onion/) as Telegram commands. Built with Python 3.12 and `python-telegram-bot` v21.

---

## Project Structure

```
bot/
├── main.py                  # Entry point — wires everything together
├── config.py                # Typed config loader from .env
├── requirements.txt
├── Dockerfile
├── .env                     # ← never commit this
├── .env.example
│
├── commands/                # One file per command group
│   ├── basic.py             # /start /help /ping /status
│   ├── breach.py            # /breach /snusbase /leakcheck ...
│   ├── osint.py             # /email /username /holehe /seon ...
│   ├── network.py           # /ip /domain /dns /crypto /stealer ...
│   ├── gaming.py            # /steam /xbox /discord
│   └── admin.py             # /admin /admininfo /resetrl
│
├── handlers/
│   ├── middleware.py        # @rate_limited, @require_admin, @log_command
│   └── error_handler.py     # Global exception handler
│
├── services/
│   └── api_client.py        # ApiClient — all 82 Likor endpoints
│
├── keyboards/
│   └── main_keyboard.py     # Reply / inline keyboards
│
├── utils/
│   ├── logger.py            # Rotating file + stream logging
│   ├── rate_limiter.py      # Per-user sliding-window rate limiter
│   └── formatters.py        # JSON → Telegram Markdown helpers
│
├── database/
│   └── command_registry.py  # In-memory command usage stats
│
└── logs/                    # Auto-created; .log files go here
```

---

## Prerequisites

| Requirement | Version |
|---|---|
| Python | 3.12+ |
| Tor | Running on `127.0.0.1:9050` (SOCKS5) |
| pip | Latest |

The bot reaches the Likor `.onion` API through the local Tor SOCKS5 proxy. Make sure Tor is running before starting the bot.

---

## Setup

### 1. Clone and enter the directory

```bash
git clone <your-repo>
cd bot
```

### 2. Create a virtual environment

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

| Variable | Required | Description |
|---|---|---|
| `BOT_TOKEN` | ✅ | Your Telegram bot token from @BotFather |
| `API_KEY` | ✅ | Your Likor API key |
| `BASE_URL` | ✅ | Likor base URL (`.onion` address) |
| `ADMIN_IDS` | ✅ | Comma-separated Telegram user IDs |
| `RATE_LIMIT_CALLS` | optional | Max calls per user per period (default: 5) |
| `RATE_LIMIT_PERIOD` | optional | Period in seconds (default: 60) |
| `LOG_LEVEL` | optional | `DEBUG`, `INFO`, `WARNING` (default: INFO) |
| `HTTP_TIMEOUT` | optional | API request timeout in seconds (default: 30) |
| `HTTP_PROXY` | optional | SOCKS5 proxy for Tor (default: `socks5://127.0.0.1:9050`) |

### 5. Run

```bash
python main.py
```

---

## Running with Docker

```bash
# Build
docker build -t likor-bot .

# Run (mount .env, persist logs)
docker run -d \
  --name likor-bot \
  --env-file .env \
  --network host \
  -v $(pwd)/logs:/app/logs \
  likor-bot
```

`--network host` lets the container reach the Tor SOCKS5 proxy running on the host at `127.0.0.1:9050`.

---

## Command Reference

### General
| Command | Description |
|---|---|
| `/start` | Welcome message |
| `/help` | Full command list |
| `/ping` | Bot latency and uptime |
| `/status` | Live API source status |

### Breach Databases
| Command | Usage |
|---|---|
| `/breach` | `/breach email\|username\|ip\|discord_id` |
| `/snusbase` | `/snusbase <query>` |
| `/leakosint` | `/leakosint <query>` |
| `/leakcheck` | `/leakcheck <query>` |
| `/breachbase` | `/breachbase email\|username <term>` |
| `/breachdirectory` | `/breachdirectory email\|username\|ip <query>` |
| `/hackcheck` | `/hackcheck email\|username\|password <term>` |
| `/breachvip` | `/breachvip <category> <query>` |
| `/leaksight` | `/leaksight <type> <query>` |
| `/cypherdynamics` | `/cypherdynamics <category> <query>` |

### OSINT / Social
| Command | Usage |
|---|---|
| `/email` | `/email <email>` |
| `/emailbreach` | `/emailbreach <email>` |
| `/holehe` | `/holehe <email>` |
| `/ghunt` | `/ghunt <gmail>` |
| `/username` | `/username <username>` |
| `/usernamebreach` | `/usernamebreach <username>` |
| `/phonebreach` | `/phonebreach <phone>` |
| `/memory` | `/memory <username>` |
| `/tiktok` | `/tiktok <username>` |
| `/twitter` | `/twitter <username>` |
| `/reddit` | `/reddit <username>` |
| `/roblox` | `/roblox <username>` |
| `/minecraft` | `/minecraft <username\|uuid>` |
| `/seon` | `/seon <email\|phone\|ip>` |
| `/melissa` | `/melissa <email\|phone\|name\|address>` |

### Network / IP / Domain
| Command | Usage |
|---|---|
| `/ip` | `/ip <ip>` |
| `/ipwhois` | `/ipwhois <ip>` |
| `/domain` | `/domain <domain>` |
| `/dns` | `/dns <domain>` |
| `/crypto` | `/crypto btc\|eth <wallet>` |
| `/stealer` | `/stealer <query>` |
| `/wentyn` | `/wentyn email\|domain <query>` |
| `/hudsonrock` | `/hudsonrock <domain>` |

### Gaming & Discord
| Command | Usage |
|---|---|
| `/steam` | `/steam <SteamID64\|vanity>` |
| `/xbox` | `/xbox <gamertag>` |
| `/discord` | `/discord <user_id>` |

### Specialised
| Command | Usage |
|---|---|
| `/bin` | `/bin <6-8 digit BIN>` |
| `/vin` | `/vin decode\|batch\|makes <value>` |
| `/checko` | `/checko inn\|ogrn <value>` |

### Admin only
| Command | Usage |
|---|---|
| `/admin` | Show admin panel |
| `/admininfo` | Config summary (no secrets) |
| `/resetrl` | `/resetrl <user_id>` — clear rate limit |

---

## Architecture Notes

### ApiClient
`services/api_client.py` is fully independent of Telegram. It holds a single `httpx.AsyncClient` session routed through the Tor SOCKS5 proxy. To add a new endpoint:

```python
async def my_new_endpoint(self, param: str) -> Any:
    return await self._get("endpoint/path", {"param": param})
```

### Middleware stack
Decorators in `handlers/middleware.py` are composable:

```python
@rate_limited          # log + rate-limit (any user)
@admin_and_rate_limited  # log + admin check + rate-limit
```

### Rate Limiter
Sliding-window per-user limiter. Defaults: 5 calls / 60 s. Override via `.env`.

### Logging
Dual output: rotating file (`logs/bot.log`, 5 MB × 3) and stdout. Level controlled by `LOG_LEVEL` in `.env`.

---

## Security Notes

- All secrets are read from `.env` — never hardcoded.
- The `.env` file is in `.gitignore`.
- The Docker image runs as a non-root user.
- API key is sent as both a query parameter and `X-API-Key` header.
- Admin commands validate `user_id` against `ADMIN_IDS` before execution.
