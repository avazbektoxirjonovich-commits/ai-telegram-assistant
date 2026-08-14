import asyncio
from datetime import datetime
from typing import List, Dict, Optional
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import db
from logger import log, log_user_action

class PlannerStates(StatesGroup):
    waiting_for_plan = State()
    waiting_for_reminder_time = State()
    waiting_for_reminder_text = State()

planner_router = Router()

def parse_time(time_str: str) -> Optional[str]:
    time_str = time_str.strip()
    if ":" in time_str:
        parts = time_str.split(":")
        if len(parts) == 2:
            try:
                h, m = int(parts[0]), int(parts[1])
                if 0 <= h <= 23 and 0 <= m <= 59:
                    return f"{h:02d}:{m:02d}"
            except ValueError:
                pass
    if len(time_str) == 4 and time_str.isdigit():
        h, m = int(time_str[:2]), int(time_str[2:])
        if 0 <= h <= 23 and 0 <= m <= 59:
            return f"{h:02d}:{m:02d}"
    if time_str.isdigit() and len(time_str) <= 2:
        h = int(time_str)
        if 0 <= h <= 23:
            return f"{h:02d}:00"
    return None

def format_plans(plans: List[Dict], date: str) -> str:
    if not plans:
        return f"📅 *{date}* uchun reja yo'q.\n\nYozing: `08:00 dars` formatida"
    try:
        dt = datetime.strptime(date, "%Y-%m-%d")
        day_names = ["Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma", "Shanba", "Yakshanba"]
        formatted_date = f"{dt.day}-{dt.month}-{dt.year} ({day_names[dt.weekday()]})"
    except:
        formatted_date = date
    lines = [f"📅 *{formatted_date} rejasi:*\n"]
    for plan in plans:
        if plan["is_done"]:
            lines.append(f"✅ {plan['time']} — {plan['title']}")
        else:
            lines.append(f"⏰ {plan['time']} — {plan['title']}")
    done_count = sum(1 for p in plans if p["is_done"])
    total = len(plans)
    lines.append(f"\n📊 Bajarildi: {done_count}/{total}")
    if total > 0:
        progress = int((done_count / total) * 10)
        bar = "█" * progress + "░" * (10 - progress)
        lines.append(f"[{bar}] {int(done_count/total*100)}%")
    return "\n".join(lines)

def make_plans_keyboard(plans: List[Dict]) -> Optional[InlineKeyboardMarkup]:
    buttons = []
    for plan in plans:
        if not plan["is_done"]:
            buttons.append([
                InlineKeyboardButton(text=f"✅ {plan['time']} - {plan['title'][:20]}", callback_data=f"plan_done_{plan['id']}"),
                InlineKeyboardButton(text="🗑", callback_data=f"plan_delete_{plan['id']}")
            ])
    return InlineKeyboardMarkup(inline_keyboard=buttons) if buttons else None

@planner_router.message(Command("reja"))
async def cmd_reja(message: Message, state: FSMContext):
    user_id = message.from_user.id
    today = datetime.now().strftime("%Y-%m-%d")
    plans = await db.get_plans(user_id, today)
    text = format_plans(plans, today)
    keyboard = make_plans_keyboard(plans)
    await message.answer(
        text + "\n\n📝 Yangi reja: `08:00 Dars` formatida yozing",
        parse_mode="Markdown", reply_markup=keyboard
    )
    await state.set_state(PlannerStates.waiting_for_plan)
    log_user_action(user_id, message.from_user.username or "", "reja")

@planner_router.message(PlannerStates.waiting_for_plan)
async def handle_plan_input(message: Message, state: FSMContext):
    text = message.text.strip()
    user_id = message.from_user.id
    today = datetime.now().strftime("%Y-%m-%d")
    parts = text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("❌ Format: `08:00 Dars`", parse_mode="Markdown")
        return
    time_str, title = parts[0], parts[1]
    parsed_time = parse_time(time_str)
    if not parsed_time:
        await message.answer(f"❌ Vaqt noto'g'ri: `{time_str}`\nTo'g'ri: `08:00`", parse_mode="Markdown")
        return
    await db.add_plan(user_id, today, parsed_time, title)
    plans = await db.get_plans(user_id, today)
    text_out = format_plans(plans, today)
    keyboard = make_plans_keyboard(plans)
    await message.answer(f"✅ Qo'shildi: *{parsed_time} — {title}*\n\n" + text_out, parse_mode="Markdown", reply_markup=keyboard)
    await state.clear()

@planner_router.callback_query(F.data.startswith("plan_done_"))
async def callback_plan_done(callback: CallbackQuery):
    plan_id = int(callback.data.split("_")[-1])
    user_id = callback.from_user.id
    today = datetime.now().strftime("%Y-%m-%d")
    await db.mark_plan_done(plan_id, user_id)
    plans = await db.get_plans(user_id, today)
    keyboard = make_plans_keyboard(plans)
    await callback.message.edit_text(format_plans(plans, today), parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer("✅ Bajarildi!")

@planner_router.callback_query(F.data.startswith("plan_delete_"))
async def callback_plan_delete(callback: CallbackQuery):
    plan_id = int(callback.data.split("_")[-1])
    user_id = callback.from_user.id
    today = datetime.now().strftime("%Y-%m-%d")
    await db.delete_plan(plan_id, user_id)
    plans = await db.get_plans(user_id, today)
    keyboard = make_plans_keyboard(plans)
    await callback.message.edit_text(format_plans(plans, today), parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer("🗑 O'chirildi!")

@planner_router.message(Command("eslatma"))
async def cmd_eslatma(message: Message):
    user_id = message.from_user.id
    args = message.text.split(maxsplit=2)
    if len(args) < 3:
        await message.answer("📌 Format: `/eslatma 15:30 Dori ichish`", parse_mode="Markdown")
        return
    parsed_time = parse_time(args[1])
    if not parsed_time:
        await message.answer(f"❌ Vaqt noto'g'ri: `{args[1]}`", parse_mode="Markdown")
        return
    today = datetime.now().strftime("%Y-%m-%d")
    remind_at = f"{today} {parsed_time}"
    await db.add_reminder(user_id, remind_at, args[2])
    await message.answer(f"⏰ Eslatma qo'shildi!\n🕐 Vaqt: *{parsed_time}*\n📝 Matn: _{args[2]}_", parse_mode="Markdown")