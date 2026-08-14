with open('config.py', 'w', encoding='utf-8') as f:
    f.write("""import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
BOT_NAME = os.getenv("BOT_NAME", "AI Yordamchi")
MAX_MESSAGES_PER_MINUTE = int(os.getenv("MAX_MESSAGES_PER_MINUTE", "30"))

if not BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN topilmadi!")

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
IMAGES_DIR = DATA_DIR / "images"
VOICES_DIR = DATA_DIR / "voices"
FILES_DIR = DATA_DIR / "files"
DB_PATH = DATA_DIR / "database.db"

for directory in [DATA_DIR, IMAGES_DIR, VOICES_DIR, FILES_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

MODEL_CACHE_DIR = BASE_DIR / "model_cache"
MODEL_CACHE_DIR.mkdir(exist_ok=True)

MUSIC_DATABASE = {
    "motivatsiya": ["Shirin Murod - Mard bol", "Ulmas Aliyev - Oldinga", "Dimash - Daumdy"],
    "xafa": ["Shahzoda - Koz yoshlarim", "Rayhona - Yiglama", "Kairat Nurtas - Ata-ana"],
    "quvnoq": ["Ulugbek Rahmatullayev - Baxt", "Bobur - Sening uchun", "Ninety One - Neo"],
    "romantik": ["Ulugbek - Yoru kunduz", "Dilnoza - Mehr", "Dimash - Love of Tired Swans"],
    "dam olish": ["Sevara Nazarkhan - Dutor", "Yulduz Usmonova - Seni Sevaman"],
}

MESSAGES = {
    "welcome": "Salom {bot_name} ga xush kelibsiz! /help yozing",
    "help": "/start /help /ai /reja /musiqa /tahlil",
    "error": "Xatolik yuz berdi.",
    "thinking": "O'ylamoqdaman...",
    "processing": "Qayta ishlamoqdaman...",
}
""")
print("config.py yozildi!")
