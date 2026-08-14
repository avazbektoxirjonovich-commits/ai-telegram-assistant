import asyncio
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from database import db
from logger import log

class ReminderScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.bot = None

    def set_bot(self, bot):
        self.bot = bot

    def start(self):
        self.scheduler.add_job(
            self._check_reminders,
            trigger=IntervalTrigger(seconds=30),
            id="check_reminders",
            replace_existing=True,
        )
        self.scheduler.add_job(
            self._send_daily_plan_reminder,
            trigger="cron",
            hour=7, minute=0,
            id="daily_plan",
            replace_existing=True,
        )
        self.scheduler.start()
        log.info("✅ Scheduler ishga tushdi")

    def stop(self):
        self.scheduler.shutdown()
        log.info("Scheduler to'xtatildi")

    async def _check_reminders(self):
        if not self.bot:
            return
        try:
            pending = await db.get_pending_reminders()
            for reminder in pending:
                try:
                    await self.bot.send_message(
                        chat_id=reminder["user_id"],
                        text=f"⏰ *Eslatma!*\n\n📝 {reminder['text']}",
                        parse_mode="Markdown"
                    )
                    await db.mark_reminder_sent(reminder["id"])
                    log.info(f"Eslatma yuborildi: user={reminder['user_id']}")
                except Exception as e:
                    log.error(f"Eslatma yuborishda xato: {e}")
        except Exception as e:
            log.error(f"Eslatma tekshirishda xato: {e}")

    async def _send_daily_plan_reminder(self):
        log.info("Kunlik reja eslatmasi tekshirilmoqda...")

reminder_scheduler = ReminderScheduler()