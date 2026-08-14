import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
BOT_NAME = "AI Yordamchi"
MAX_MESSAGES_PER_MINUTE = 30

if not BOT_TOKEN:
    raise ValueError("Token topilmadi!")

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
IMAGES_DIR = DATA_DIR / "images"
VOICES_DIR = DATA_DIR / "voices"
FILES_DIR = DATA_DIR / "files"
DB_PATH = DATA_DIR / "database.db"

for d in [DATA_DIR, IMAGES_DIR, VOICES_DIR, FILES_DIR]:
    d.mkdir(parents=True, exist_ok=True)

MODEL_CACHE_DIR = BASE_DIR / "model_cache"
MODEL_CACHE_DIR.mkdir(exist_ok=True)

MUSIC_DATABASE = {"motivatsiya": ["Shirin Murod", "Ulmas Aliyev"], "xafa": ["Shahzoda", "Rayhona"], "quvnoq": ["Ulugbek", "Bobur"], "romantik": ["Dilnoza", "Dimash"], "dam olish": ["Sevara", "Yulduz"]}

MESSAGES = {"welcome": "Salom {bot_name}! /help yozing", "help": "/start /help /ai /reja /musiqa", "error": "Xatolik!", "thinking": "O'ylamoqdaman...", "processing": "Ishlamoqdaman..."}
