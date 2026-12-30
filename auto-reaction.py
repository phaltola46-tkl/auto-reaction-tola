# ============================================================
#  Telegram Auto Reactions Bot — Single File Edition
#  Author: AutoReactBot
#  ត្រូវការ: pip install pyTelegramBotAPI==4.14.0
# ============================================================

import logging
import sys
import time

import telebot
from telebot.types import ReactionTypeEmoji

# ============================================================
#  ⚙️  ការកំណត់ — កែត្រង់នេះ
# ============================================================

BOT_TOKEN = "9046961089:AAHQggk1uAUOJ1CVqJe90hUTmqlZv2BiZbE"   # ← ដាក់ Token ពី @BotFather ត្រង់នេះ

DEFAULT_REACTION = "❤️"                 # emoji លំនាំដើម
IS_BIG = False                          # True = reaction ធំ (animation)

# Filter (ទុក list ទទេ = គ្រប់ទាំងអស់)
ALLOWED_CHAT_IDS = []                   # ឧ. [-1001234567890]
ALLOWED_USER_IDS = []                   # ឧ. [123456789]
GROUP_ONLY = False                      # True = react តែក្នុង group/channel

LOG_FILE = "bot.log"

# ============================================================
#  📝  LOGGING SETUP
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("AutoReactBot")

# ============================================================
#  🚀  INIT BOT
# ============================================================

if not BOT_TOKEN or BOT_TOKEN == "PUT_YOUR_BOT_TOKEN_HERE":
    log.error("❌ សូមដាក់ BOT_TOKEN ត្រង់បន្ទាត់ទី ១២!")
    sys.exit(1)

bot = telebot.TeleBot(BOT_TOKEN, parse_mode=None)

# ============================================================
#  🎯  HELPER FUNCTIONS
# ============================================================

def should_react(message) -> bool:
    """កំណត់ថាតើសារនេះគួរទទួល reaction ឬអត់"""
    chat = message.chat
    user = message.from_user

    if GROUP_ONLY and chat.type == "private":
        return False
    if ALLOWED_CHAT_IDS and chat.id not in ALLOWED_CHAT_IDS:
        return False
    if ALLOWED_USER_IDS and (user is None or user.id not in ALLOWED_USER_IDS):
        return False
    if user and user.is_bot:
        return False

    return True


def pick_reaction(message) -> str:
    """ជ្រើសរើស emoji តាមប្រភេទ/ខ្លឹមសារសារ"""
    text = (message.text or message.caption or "").lower()

    if any(w in text for w in ["សូមអរគុណ", "thanks", "thank", "thx"]):
        return "🙏"
    if any(w in text for w in ["អបអរសាទរ", "congrats", "congratulation"]):
        return "🎉"
    if any(w in text for w in ["ហាហា", "haha", "lol"]):
        return "😂"
    if message.photo:
        return "🔥"
    if message.sticker:
        return "😍"
    if message.document or message.video:
        return "👍"

    return DEFAULT_REACTION


def do_react(message, source: str = "message"):
    """ដាក់ reaction លើសារ (មាន error handling)"""
    try:
        if not should_react(message):
            return

        emoji = pick_reaction(message)
        bot.set_message_reaction(
            chat_id=message.chat.id,
            message_id=message.message_id,
            reaction=[ReactionTypeEmoji(emoji)],
            is_big=IS_BIG,
        )
        log.info(
            f"✅ [{source}] Reacted {emoji} "
            f"| chat={message.chat.id} "
            f"| msg={message.message_id} "
            f"| from={getattr(message.from_user, 'id', None)}"
        )
    except telebot.apihelper.ApiTelegramException as e:
        log.warning(f"⚠️ Telegram API error ({source}): {e.description}")
    except Exception as e:
        log.exception(f"❌ Unexpected error ({source}): {e}")


# ============================================================
#  📨  HANDLERS
# ============================================================

@bot.message_handler(
    content_types=[
        "text", "photo", "video", "document", "audio",
        "voice", "sticker", "animation", "video_note",
        "location", "contact",
    ],
    func=lambda m: True,
)
def on_message(message):
    do_react(message, source="message")


@bot.channel_post_handler(func=lambda m: True)
def on_channel_post(message):
    do_react(message, source="channel")


# ============================================================
#  💬  COMMANDS
# ============================================================

@bot.message_handler(commands=["start"])
def cmd_start(message):
    bot.reply_to(
        message,
        "🤖 *Auto Reaction Bot* កំពុងដំណើរការ!\n\n"
        "Bot នឹងបន្ថែម reaction ដោយស្វ័យប្រវត្តិលើសារថ្មីៗ។\n"
        "Commands:\n"
        "• /ping — ពិនិត្យល្បឿន\n"
        "• /status — មើល settings បច្ចុប្បន្ន",
        parse_mode="Markdown",
    )


@bot.message_handler(commands=["ping"])
def cmd_ping(message):
    t0 = time.time()
    msg = bot.reply_to(message, "🏓 Pong!")
    dt = (time.time() - t0) * 1000
    bot.edit_message_text(
        f"🏓 Pong! `{dt:.0f} ms`",
        message.chat.id,
        msg.message_id,
        parse_mode="Markdown",
    )


@bot.message_handler(commands=["status"])
def cmd_status(message):
    text = (
        "📊 *Bot Status*\n\n"
        f"• Default reaction: {DEFAULT_REACTION}\n"
        f"• Is big: `{IS_BIG}`\n"
        f"• Group only: `{GROUP_ONLY}`\n"
        f"• Allowed chats: `{len(ALLOWED_CHAT_IDS)}`\n"
        f"• Allowed users: `{len(ALLOWED_USER_IDS)}`\n"
    )
    bot.reply_to(message, text, parse_mode="Markdown")


# ============================================================
#  ▶️  RUN
# ============================================================

def main():
    log.info("🚀 Bot ចាប់ផ្តើមដំណើរការ...")
    try:
        bot.infinity_polling(
            timeout=30,
            long_polling_timeout=30,
            skip_pending=True,
            allowed_updates=["message", "channel_post"],
        )
    except KeyboardInterrupt:
        log.info("🛑 បញ្ឈប់ដោយអ្នកប្រើ (Ctrl+C)")
    except Exception as e:
        log.exception(f"💥 Fatal error: {e}")
    finally:
        try:
            bot.stop_polling()
        except Exception:
            pass
        log.info("👋 Bot បានបញ្ចប់")


if __name__ == "__main__":
    main()