"""
main.py — Bot entry point.
"""

import logging
import signal

from telegram import Update, BotCommand
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
)

from config import Config
from utils.logger import setup_logging
from services.api_client import ApiClient
from database.command_registry import registry
from database.key_store import init_db
from handlers.error_handler import error_handler
from utils.discord_logger import log_bot_start, log_bot_stop, log_error

from commands.menu import cmd_start
from commands.admin import cmd_admin, cmd_admininfo, cmd_resetrl
from commands.basic import cmd_ping, cmd_status
from commands.keys import (
    cmd_createkey, cmd_listkeys, cmd_deletekey, cmd_revokekey,
    cmd_redeem, cmd_mykey,
    handle_deletekey_callback,
)
from commands.search_cmds import (
    cmd_email, cmd_phone, cmd_name, cmd_discord,
    cmd_ip, cmd_tiktok, cmd_search, cmd_fivem_search, cmd_help,
    cmd_address, cmd_dni, cmd_username, cmd_domain,
)



# ── Inline menu callback handler ──────────────────────────────────────────────

async def handle_menu_callback(update: Update, context) -> None:
    """Handles inline keyboard buttons from the main menu."""
    query = update.callback_query
    await query.answer()

    data = query.data  # e.g. "menu:email", "menu:back"
    action = data.split(":")[1] if ":" in data else data

    PROMPT_MAP = {
        "email":   "Escribe el email a buscar:",
        "phone":   "Escribe el número de teléfono (ej: +34612345678):",
        "name":    "Escribe el nombre completo:",
        "username":"Escribe el username:",
        "discord": "Escribe el Discord ID:",
        "ip":      "Escribe la dirección IP:",
        "domain":  "Escribe el dominio (ej: ejemplo.com):",
        "tiktok":  "Escribe el usuario de TikTok:",
        "address": "Escribe la dirección:",
        "dni":     "Escribe el DNI:",
        "search":  "Escribe la búsqueda (auto-detecta tipo):",
        "fivem":   "Escribe el query FiveM (Discord ID, Steam, IP o nombre):",
    }

    COMMAND_MAP = {
        "email":   "/email",
        "phone":   "/phone",
        "name":    "/name",
        "username":"/username",
        "discord": "/discord",
        "ip":      "/ip",
        "domain":  "/domain",
        "tiktok":  "/tiktok",
        "address": "/address",
        "dni":     "/dni",
        "search":  "/search",
        "fivem":   "/fivem",
    }

    if action == "back":
        from utils.branding import HELP_TEXT, send_branded_message
        # Re-send the start message
        user = query.from_user
        name = user.first_name if user else "there"
        text = (
            f"👋 Hola *{name}*!\n\n"
            f"Bienvenido a *{Config.BOT_NAME}*\n\n"
            f"{HELP_TEXT}"
        )
        await query.edit_message_caption(caption=text, parse_mode="Markdown") if query.message.caption else await query.edit_message_text(text, parse_mode="Markdown")
        return

    if action in PROMPT_MAP:
        cmd = COMMAND_MAP[action]
        prompt = PROMPT_MAP[action]
        await query.edit_message_text(
            f"*{prompt}*\n\nUsa el comando: `{cmd} <valor>`\n\nEjemplo: `{cmd} ejemplo`",
            parse_mode="Markdown",
        ) if not query.message.caption else await query.edit_message_caption(
            caption=f"*{prompt}*\n\nUsa el comando: `{cmd} <valor>`\n\nEjemplo: `{cmd} ejemplo`",
            parse_mode="Markdown",
        )


# ── Application factory ───────────────────────────────────────────────────────

def build_application() -> Application:
    app = (
        Application.builder()
        .token(Config.BOT_TOKEN)
        .post_init(_post_init)
        .post_shutdown(_post_shutdown)
        .build()
    )

    app.bot_data["api_client"] = ApiClient()

    # Comandos generales
    app.add_handler(CommandHandler("start",     cmd_start))
    app.add_handler(CommandHandler("help",      cmd_help))
    app.add_handler(CommandHandler("ping",      cmd_ping))
    app.add_handler(CommandHandler("status",    cmd_status))
    app.add_handler(CommandHandler("admin",     cmd_admin))
    app.add_handler(CommandHandler("admininfo", cmd_admininfo))
    app.add_handler(CommandHandler("resetrl",   cmd_resetrl))

    # Búsquedas
    app.add_handler(CommandHandler("email",     cmd_email))
    app.add_handler(CommandHandler("phone",     cmd_phone))
    app.add_handler(CommandHandler("name",      cmd_name))
    app.add_handler(CommandHandler("username",  cmd_username))
    app.add_handler(CommandHandler("discord",   cmd_discord))
    app.add_handler(CommandHandler("ip",        cmd_ip))
    app.add_handler(CommandHandler("domain",    cmd_domain))
    app.add_handler(CommandHandler("tiktok",    cmd_tiktok))
    app.add_handler(CommandHandler("search",    cmd_search))
    app.add_handler(CommandHandler("fivem",     cmd_fivem_search))
    app.add_handler(CommandHandler("address",   cmd_address))
    app.add_handler(CommandHandler("dni",       cmd_dni))

    # Keys — admin
    app.add_handler(CommandHandler("createkey", cmd_createkey))
    app.add_handler(CommandHandler("listkeys",  cmd_listkeys))
    app.add_handler(CommandHandler("deletekey", cmd_deletekey))
    app.add_handler(CommandHandler("revokekey", cmd_revokekey))

    # Keys — usuario
    app.add_handler(CommandHandler("redeem",    cmd_redeem))
    app.add_handler(CommandHandler("mykey",     cmd_mykey))

    # Callback admin (confirmar borrado de key)
    app.add_handler(CallbackQueryHandler(handle_deletekey_callback, pattern=r"^delkey:"))

    # Callback menú inline principal
    app.add_handler(CallbackQueryHandler(handle_menu_callback, pattern=r"^menu:"))

    app.add_error_handler(error_handler)
    return app


# ── Lifecycle ─────────────────────────────────────────────────────────────────

async def _post_init(app: Application) -> None:
    logger = logging.getLogger(__name__)
    await app.bot_data["api_client"].open()
    logger.info("ApiClient session opened.")

    await app.bot.set_my_commands([
        BotCommand("start",     "Inicio"),
        BotCommand("help",      "Ayuda y comandos"),
        BotCommand("ping",      "Latencia del bot"),
        BotCommand("status",    "Estado de la API"),
        BotCommand("email",     "Buscar por email"),
        BotCommand("phone",     "Buscar por teléfono"),
        BotCommand("name",      "Buscar por nombre"),
        BotCommand("username",  "Buscar usuario"),
        BotCommand("discord",   "Buscar Discord ID"),
        BotCommand("ip",        "Buscar por IP"),
        BotCommand("domain",    "Buscar dominio"),
        BotCommand("tiktok",    "Buscar TikTok"),
        BotCommand("search",    "Búsqueda general"),
        BotCommand("fivem",     "Buscar en FiveM DB"),
        BotCommand("address",   "Buscar por dirección"),
        BotCommand("dni",       "Buscar por DNI"),
        BotCommand("redeem",    "Activar key"),
        BotCommand("mykey",     "Ver mi key"),
        BotCommand("admin",     "Panel admin"),
    ])
    logger.info("Bot started. %s", Config.log_safe_repr())
    await log_bot_start()


async def _post_shutdown(app: Application) -> None:
    logger = logging.getLogger(__name__)
    await app.bot_data["api_client"].close()
    logger.info("ApiClient session closed.")
    registry.log_summary()
    logger.info("Bot shut down cleanly.")
    await log_bot_stop()


# ── Entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    setup_logging()
    logger = logging.getLogger(__name__)
    logger.info("Initialising %s Bot…", Config.BOT_NAME)

    init_db()

    app = build_application()

    def _handle_signal(sig: int, frame) -> None:
        logger.info("Signal %s received — stopping…", signal.Signals(sig).name)
        app.stop_running()

    for sig in (signal.SIGINT,):
        try:
            signal.signal(sig, _handle_signal)
        except (OSError, ValueError):
            pass

    logger.info("Starting polling loop…")
    app.run_polling(
        allowed_updates=Update.ALL_TYPES,
        drop_pending_updates=True,
    )


if __name__ == "__main__":
    main()
