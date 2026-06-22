"""
config.py — Centralised configuration loader.
Reads all settings from .env and exposes them as typed attributes.
"""

import os
import logging
from pathlib import Path
from typing import FrozenSet

from dotenv import load_dotenv

# Load .env from the directory that contains this file
_BASE_DIR = Path(__file__).resolve().parent
load_dotenv(_BASE_DIR / ".env")


def _require(key: str) -> str:
    """Return an env variable or raise a clear error if it is missing."""
    value = os.getenv(key)
    if not value:
        raise RuntimeError(
            f"Required environment variable '{key}' is not set. "
            "Check your .env file."
        )
    return value


def _optional(key: str, default: str = "") -> str:
    return os.getenv(key, default)


class Config:
    """Single source of truth for all bot configuration."""

    # ── Telegram ──────────────────────────────────────────────────────────────
    BOT_TOKEN: str = _require("BOT_TOKEN")

    # ── Likor API ─────────────────────────────────────────────────────────────
    API_KEY: str = _require("API_KEY")
    BASE_URL: str = _require("BASE_URL").rstrip("/")

    # ── Admins ────────────────────────────────────────────────────────────────
    ADMIN_IDS: FrozenSet[int] = frozenset(
        int(uid.strip())
        for uid in _optional("ADMIN_IDS", "").split(",")
        if uid.strip().isdigit()
    )

    # ── Rate limiting (per-user) ───────────────────────────────────────────────
    RATE_LIMIT_CALLS: int = int(_optional("RATE_LIMIT_CALLS", "5"))
    RATE_LIMIT_PERIOD: int = int(_optional("RATE_LIMIT_PERIOD", "60"))

    # ── Logging ───────────────────────────────────────────────────────────────
    LOG_LEVEL: str = _optional("LOG_LEVEL", "INFO").upper()
    LOG_FILE: Path = _BASE_DIR / _optional("LOG_FILE", "logs/bot.log")

    # ── Discord Webhook ───────────────────────────────────────────────────────
    DISCORD_WEBHOOK: str = _optional("DISCORD_WEBHOOK", "")

    # ── Branding ──────────────────────────────────────────────────────────────
    BOT_NAME: str = _optional("BOT_NAME", "PRIME LOOKUP")
    # URL remota del banner (puede quedar vacío si se usa BANNER_FILE)
    BANNER_URL: str = _optional("BANNER_URL", "")
    # Ruta local del banner (relativa al directorio raíz del bot)
    BANNER_FILE: Path | None = (
        _BASE_DIR / _optional("BANNER_FILE", "assets/banner.png")
        if Path(_BASE_DIR / _optional("BANNER_FILE", "assets/banner.png")).exists()
        else None
    )

    # ── HTTP client ───────────────────────────────────────────────────────────
    HTTP_TIMEOUT: int = int(_optional("HTTP_TIMEOUT", "60"))
    # SOCKS5 proxy for .onion routing via Tor
    HTTP_PROXY: str = _optional("HTTP_PROXY", "socks5h://127.0.0.1:9150")

    # ── LeakOsint (direct clearnet API) ──────────────────────────────────────
    LEAKOSINT_TOKEN: str = _optional("LEAKOSINT_TOKEN", "")

    @classmethod
    def log_safe_repr(cls) -> str:
        """Return a representation safe to print in logs (no secrets)."""
        return (
            f"Config("
            f"BASE_URL={cls.BASE_URL!r}, "
            f"ADMIN_IDS={cls.ADMIN_IDS}, "
            f"RATE_LIMIT={cls.RATE_LIMIT_CALLS}/{cls.RATE_LIMIT_PERIOD}s, "
            f"LOG_LEVEL={cls.LOG_LEVEL!r}, "
            f"HTTP_TIMEOUT={cls.HTTP_TIMEOUT}s"
            f")"
        )


# Make sure the log directory exists at import time
Config.LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
