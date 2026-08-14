import re
from typing import Dict, List, Optional
from database import db
from logger import log

class MemorySystem:
    PATTERNS = {
        "name": [
            r"ismim\s+(\w+)",
            r"meni\s+(\w+)\s+deb\s+chaq",
            r"my name is\s+(\w+)",
            r"i am\s+(\w+)",
        ],
        "hobby": [
            r"sevaman\s+(.{3,30})",
            r"yaxshi\s+ko'raman\s+(.{3,30})",
            r"qiziqaman\s+(.{3,30})",
            r"i love\s+(.{3,30})",
            r"i like\s+(.{3,30})",
        ],
        "job": [
            r"ishlayman\s+(.{3,30})",
            r"kasbim\s+(.{3,30})",
            r"i work as\s+(.{3,30})",
        ],
        "location": [
            r"yashayman\s+(.{3,30})",
            r"shaharim\s+(.{3,30})",
            r"i live in\s+(.{3,30})",
        ],
    }

    async def learn_from_message(self, user_id: int, message: str) -> List[str]:
        learned = []
        message_lower = message.lower()
        for info_type, patterns in self.PATTERNS.items():
            for pattern in patterns:
                match = re.search(pattern, message_lower)
                if match:
                    value = match.group(1).strip().title()
                    if len(value) > 1:
                        await db.set_memory(user_id, info_type, value)
                        learned.append(f"{info_type}: {value}")
                        break
        return learned

    async def get_user_context(self, user_id: int) -> str:
        memory = await db.get_all_memory(user_id)
        if not memory:
            return ""
        context_parts = []
        if memory.get("name"):
            context_parts.append(f"Foydalanuvchi ismi: {memory['name']}")
        if memory.get("job"):
            context_parts.append(f"Kasbi: {memory['job']}")
        if memory.get("location"):
            context_parts.append(f"Yashash joyi: {memory['location']}")
        if memory.get("hobby"):
            context_parts.append(f"Qiziqishlari: {memory['hobby']}")
        return "\n".join(context_parts)

    async def get_greeting_name(self, user_id: int, default_name: str = "Do'stim") -> str:
        saved_name = await db.get_memory(user_id, "name")
        return saved_name if saved_name else default_name

    async def show_memory(self, user_id: int) -> str:
        memory = await db.get_all_memory(user_id)
        if not memory:
            return "🧠 Hali sizning haqingizda ma'lumot yo'q.\n\nGaplashganimizda o'rganib boraman! 😊"
        labels = {
            "name": "👤 Ism",
            "job": "💼 Kasb",
            "location": "📍 Joylashuv",
            "hobby": "🎯 Qiziqish",
        }
        lines = ["🧠 *Men sizning haqingizda bilaman:*\n"]
        for key, value in memory.items():
            if value:
                label = labels.get(key, key.title())
                lines.append(f"{label}: {value}")
        lines.append("\n_Bu ma'lumotlar suhbat davomida o'rganildi._")
        return "\n".join(lines)

    async def forget_memory(self, user_id: int):
        for info_type in self.PATTERNS.keys():
            await db.set_memory(user_id, info_type, "")

memory_system = MemorySystem()