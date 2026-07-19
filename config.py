import os

from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.environ.get("BOT_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

if not BOT_TOKEN:
    raise RuntimeError(
        "BOT_TOKEN орнатылмаған. Локальде .env файлына, Railway-де "
        "Variables бөліміне BOT_TOKEN қосыңыз."
    )
