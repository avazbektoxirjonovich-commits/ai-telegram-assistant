import asyncio
from pathlib import Path
from typing import Optional
from logger import log

async def save_voice_file(bot, file_id: str, user_id: int) -> Optional[str]:
    from config import VOICES_DIR
    try:
        file = await bot.get_file(file_id)
        timestamp = int(asyncio.get_event_loop().time())
        filename = f"voice_{user_id}_{timestamp}.ogg"
        filepath = VOICES_DIR / filename
        await bot.download_file(file.file_path, destination=str(filepath))
        log.info(f"Voice fayl saqlandi: {filepath}")
        return str(filepath)
    except Exception as e:
        log.error(f"Voice fayl saqlashda xato: {e}")
        return None

async def save_image_file(bot, file_id: str, user_id: int) -> Optional[str]:
    from config import IMAGES_DIR
    try:
        file = await bot.get_file(file_id)
        ext = Path(file.file_path).suffix or ".jpg"
        timestamp = int(asyncio.get_event_loop().time())
        filename = f"image_{user_id}_{timestamp}{ext}"
        filepath = IMAGES_DIR / filename
        await bot.download_file(file.file_path, destination=str(filepath))
        log.info(f"Rasm saqlandi: {filepath}")
        return str(filepath)
    except Exception as e:
        log.error(f"Rasm saqlashda xato: {e}")
        return None