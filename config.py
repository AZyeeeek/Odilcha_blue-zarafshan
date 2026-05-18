import os
from dotenv import load_dotenv

load_dotenv()

# ── Bot credentials ──────────────────────────────────────────────────────────
BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")          # from @BotFather
ADMIN_USER_ID: int = int(os.getenv("ADMIN_USER_ID", "0"))  # your Telegram user_id

# ── Database ─────────────────────────────────────────────────────────────────
DB_PATH: str = os.getenv("DB_PATH", "eco_quiz.db")

# ── Sanity checks ─────────────────────────────────────────────────────────────
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is not set. Add it to your .env file.")
if ADMIN_USER_ID == 0:
    raise ValueError("ADMIN_USER_ID is not set. Add it to your .env file.")
