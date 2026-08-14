import asyncio
from datetime import datetime
from aiogram  import Bot, Dispatcher, F, Router
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, BotCommand
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from config import BOT_TOKEN, BOT_NAME, MESSAGES, MAX_MESSAGES_PER_MINUTE
from logger import log, log_user_action, log_error
from database import db
from modules.ai_chat import ai_chat
from modules.text_analysis import text_analysis
from modules.voice_analysis import voice_analysis
from modules.image_analysis import image_analysis
from modules.music_recommendation import music_recommendation
from modules.memory_system import memory_system
from modules.planner import planner_router
from services.scheduler import reminder_scheduler
from services.speech_to_text import save_voice_file, save_image_file

main_router = Router()

def get_main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📅 Reja"), KeyboardButton(text="🎵 Musiqa"), KeyboardButton(text="💡 Motivatsiya")],
            [KeyboardButton(text="🧠 Xotiram"), KeyboardButton(text="📝 Matn tahlili"), KeyboardButton(text="❓ Yordam")],
        ],
        resize_keyboard=True,
        input_field_placeholder="Xabar yozing yoki tugma bosing...",
    )

async def check_spam(message: Message) -> bool:
    allowed = await db.check_rate_limit(message.from_user.id, MAX_MESSAGES_PER_MINUTE)
    if not allowed:
        await message.answer("⚠️ Juda ko'p xabar yubordingiz! Bir daqiqa kuting.")
        return False
    return True

@main_router.message(CommandStart())
async def cmd_start(message: Message):
    user = message.from_user
    await db.get_or_create_user(user_id=user.id, username=user.username or "", first_name=user.first_name or "", last_name=user.last_name or "")
    welcome_text = MESSAGES["welcome"].format(bot_name=BOT_NAME)
    await message.answer(welcome_text, parse_mode="Markdown", reply_markup=get_main_keyboard())
    log_user_action(user.id, user.username or "", "/start")

@main_router.message(Command("help"))
@main_router.message(F.text == "❓ Yordam")
async def cmd_help(message: Message):
    await message.answer(MESSAGES["help"], parse_mode="Markdown", reply_markup=get_main_keyboard())

@main_router.message(Command("ai"))
async def cmd_ai(message: Message):
    if not await check_spam(message):
        return
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("💬 Savol bering: `/ai Python nima?`", parse_mode="Markdown")
        return
    user_id = message.from_user.id
    thinking_msg = await message.answer(MESSAGES["thinking"])
    try:
        history = await db.get_recent_history(user_id, limit=10)
        greeting_name = await memory_system.get_greeting_name(user_id, message.from_user.first_name or "Do'stim")
        response = await ai_chat.generate_response(user_message=args[1], history=history, user_name=greeting_name)
        await db.add_message(user_id, "user", args[1])
        await db.add_message(user_id, "assistant", response)
        await memory_system.learn_from_message(user_id, args[1])
        await thinking_msg.delete()
        await message.answer(response, reply_markup=get_main_keyboard())
    except Exception as e:
        log_error(e, "AI chat")
        await thinking_msg.edit_text(MESSAGES["error"])

@main_router.message(Command("musiqa"))
@main_router.message(F.text == "🎵 Musiqa")
async def cmd_musiqa(message: Message):
    text = message.text
    if " " in text and not text.startswith("🎵"):
        mood_text = text.split(maxsplit=1)[1]
        result = await music_recommendation.recommend(mood_text)
        await message.answer(music_recommendation.format_result(result), parse_mode="Markdown")
    else:
        await message.answer("🎵 Kayfiyatingizni yozing:\n\n• `/musiqa motivatsiya` 💪\n• `/musiqa xafa` 😔\n• `/musiqa quvnoq` 😄\n• `/musiqa romantik` ❤️\n• `/musiqa dam olish` 😌", parse_mode="Markdown")

@main_router.message(Command("tahlil"))
@main_router.message(F.text == "📝 Matn tahlili")
async def cmd_tahlil(message: Message):
    await message.answer("📝 Tahlil qilmoqchi bo'lgan matnni yuboring!")

@main_router.message(F.text == "💡 Motivatsiya")
async def handle_motivation(message: Message):
    await message.answer(await ai_chat.get_daily_motivation(), parse_mode="Markdown")

@main_router.message(F.text == "🧠 Xotiram")
@main_router.message(Command("xotira"))
async def handle_memory(message: Message):
    await message.answer(await memory_system.show_memory(message.from_user.id), parse_mode="Markdown")

@main_router.message(F.voice)
async def handle_voice(message: Message):
    if not await check_spam(message):
        return
    user_id = message.from_user.id
    processing_msg = await message.answer(MESSAGES["processing"])
    try:
        file_path = await save_voice_file(message.bot, message.voice.file_id, user_id)
        if not file_path:
            await processing_msg.edit_text("❌ Ovoz faylni saqlashda xato.")
            return
        result = await voice_analysis.transcribe(file_path)
        await processing_msg.delete()
        await message.answer(voice_analysis.format_result(result), parse_mode="Markdown")
        log_user_action(user_id, message.from_user.username or "", "voice")
    except Exception as e:
        log_error(e, "voice handler")
        await processing_msg.edit_text(MESSAGES["error"])

@main_router.message(F.photo)
async def handle_photo(message: Message):
    if not await check_spam(message):
        return
    user_id = message.from_user.id
    processing_msg = await message.answer(MESSAGES["processing"])
    try:
        photo = message.photo[-1]
        file_path = await save_image_file(message.bot, photo.file_id, user_id)
        if not file_path:
            await processing_msg.edit_text("❌ Rasmni saqlashda xato.")
            return
        result = await image_analysis.analyze(file_path)
        await processing_msg.delete()
        await message.answer(image_analysis.format_result(result), parse_mode="Markdown")
        log_user_action(user_id, message.from_user.username or "", "photo")
    except Exception as e:
        log_error(e, "photo handler")
        await processing_msg.edit_text(MESSAGES["error"])

@main_router.message(F.text)
async def handle_text_message(message: Message):
    if not await check_spam(message):
        return
    user_id = message.from_user.id
    text = message.text
    asyncio.create_task(memory_system.learn_from_message(user_id, text))
    if len(text.split()) >= 50:
        thinking_msg = await message.answer("📊 Matn tahlil qilinmoqda...")
        result = await text_analysis.analyze(text)
        await thinking_msg.delete()
        await message.answer(text_analysis.format_analysis_result(result), parse_mode="Markdown")
    else:
        thinking_msg = await message.answer(MESSAGES["thinking"])
        try:
            history = await db.get_recent_history(user_id, limit=8)
            greeting_name = await memory_system.get_greeting_name(user_id, message.from_user.first_name or "Do'stim")
            response = await ai_chat.generate_response(user_message=text, history=history, user_name=greeting_name)
            await db.add_message(user_id, "user", text)
            await db.add_message(user_id, "assistant", response)
            await thinking_msg.delete()
            await message.answer(response)
        except Exception as e:
            log_error(e, "text handler")
            await thinking_msg.edit_text(MESSAGES["error"])

async def set_bot_commands(bot: Bot):
    await bot.set_my_commands([
        BotCommand(command="start", description="Botni ishga tushirish"),
        BotCommand(command="help", description="Yordam"),
        BotCommand(command="ai", description="AI bilan suhbat"),
        BotCommand(command="reja", description="Kunlik reja"),
        BotCommand(command="eslatma", description="Eslatma qo'shish"),
        BotCommand(command="musiqa", description="Musiqa tavsiya"),
        BotCommand(command="tahlil", description="Matn tahlili"),
        BotCommand(command="xotira", description="Xotiramni ko'rish"),
    ])

async def on_startup(bot: Bot):
    log.info(f"🚀 {BOT_NAME} ishga tushmoqda...")
    await db.init()
    asyncio.create_task(ai_chat.load_model())
    asyncio.create_task(text_analysis.load_models())
    asyncio.create_task(image_analysis.load_model())
    asyncio.create_task(voice_analysis.load())
    reminder_scheduler.set_bot(bot)
    reminder_scheduler.start()
    await set_bot_commands(bot)
    bot_info = await bot.get_me()
    log.info(f"✅ Bot tayyor! @{bot_info.username}")

async def on_shutdown(bot: Bot):
    reminder_scheduler.stop()
    log.info("Bot to'xtatildi. Xayr! 👋")

async def main():
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(planner_router)
    dp.include_router(main_router)
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types(), drop_pending_updates=True)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main()) 
