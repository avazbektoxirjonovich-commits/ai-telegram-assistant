import asyncio
import random
from typing import List, Dict, Optional
from logger import log

class AIChatModule:
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.is_loaded = False
        self.fallback_responses = {
            "salom": [
                "Salom! Yaxshimisiz? Sizga qanday yordam bera olaman? 😊",
                "Assalomu alaykum! Bugun qanday yordam kerak? 🤖",
            ],
            "rahmat": [
                "Arzimaydi! Boshqa savollaringiz bo'lsa, so'rang! 😊",
                "Xursand bo'ldim yordam bera olganimdan! 🌟",
            ],
            "nima qila olasiz": [
                "Men quyidagilarni bajara olaman:\n📅 Kunlik reja tuzish\n🎵 Musiqa tavsiya\n📝 Matn tahlili\n🎤 Ovoz xabarini matnga aylantirish\n🖼 Rasmni tavsiflab berish\n💡 Savollarga javob berish",
            ],
            "kayfiyat": [
                "Mening kayfiyatim doim yaxshi, chunki sizga yordam berishdan xursandman! 😄",
            ],
        }

    async def load_model(self):
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer
            import torch
            log.info("🤖 AI model yuklanmoqda...")
            model_name = "microsoft/DialoGPT-small"
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForCausalLM.from_pretrained(model_name)
            self.model.eval()
            self.is_loaded = True
            log.info("✅ AI Chat modeli yuklandi")
        except Exception as e:
            log.warning(f"⚠️ AI model yuklanmadi ({e}), fallback rejimda ishlaydi")
            self.is_loaded = False

    async def generate_response(self, user_message: str, history: List[Dict] = None, user_name: str = "Do'stim") -> str:
        user_msg_lower = user_message.lower().strip()
        for keyword, responses in self.fallback_responses.items():
            if keyword in user_msg_lower:
                return random.choice(responses)
        if self.is_loaded and self.model:
            return await self._generate_with_model(user_message, history)
        return await self._smart_fallback(user_message, user_name)

    async def _generate_with_model(self, message: str, history: List[Dict] = None) -> str:
        try:
            import torch
            conversation = ""
            if history:
                for msg in history[-5:]:
                    if msg["role"] == "user":
                        conversation += f"User: {msg['message']}\n"
                    else:
                        conversation += f"Bot: {msg['message']}\n"
            conversation += f"User: {message}\nBot:"
            inputs = self.tokenizer.encode(conversation + self.tokenizer.eos_token, return_tensors='pt')
            with torch.no_grad():
                output = self.model.generate(
                    inputs, max_new_tokens=100,
                    pad_token_id=self.tokenizer.eos_token_id,
                    temperature=0.7, do_sample=True, top_p=0.9,
                )
            response = self.tokenizer.decode(output[:, inputs.shape[-1]:][0], skip_special_tokens=True)
            return response.strip() if response.strip() else await self._smart_fallback(message)
        except Exception as e:
            log.error(f"Model xatosi: {e}")
            return await self._smart_fallback(message)

    async def _smart_fallback(self, message: str, user_name: str = "Do'stim") -> str:
        msg = message.lower()
        if any(w in msg for w in ["nima", "kim", "qaysi", "qachon", "qanday"]):
            return f"Bu juda qiziq savol! 🤔\nAfsuski hozircha bu mavzuda to'liq ma'lumot bera olmayman. /tahlil buyrug'i bilan matn yuborsangiz, uni tahlil qila olaman! 📝"
        elif any(w in msg for w in ["yordam", "help", "qil", "bajar"]):
            return f"Albatta yordam berishga harakat qilaman, {user_name}! 💪\nAniqroq aytib bering — nima kerak? 😊"
        elif any(w in msg for w in ["yaxshi", "zo'r", "ajoyib", "rahmat"]):
            return f"Rahmat, {user_name}! 🌟 Bu menga kuch beradi!"
        elif any(w in msg for w in ["yomon", "xafa", "qiyin", "muammo"]):
            return f"Tushunaman, ba'zan qiyin bo'ladi 🤗\nMuammoni menga aytib bering, birga yechim topamiz! 💪"
        elif any(w in msg for w in ["reja", "plan", "bugun", "ertaga"]):
            return "Kunlik reja tuzishni xohlaysizmi? 📅\n/reja buyrug'ini ishlating!"
        elif any(w in msg for w in ["musiqa", "qo'shiq", "song"]):
            return "Musiqa tavsiya kerakmi? 🎵\nKayfiyatingizni yozing: /musiqa [kayfiyat]"
        else:
            return random.choice([
                f"Tushunarli, {user_name}! Yana nima haqida gaplashamiz? 😊",
                f"Qiziq! Bu haqida ko'proq aytib bering 🤔",
                f"Ha, davom eting — eshitmoqdaman! 👂",
                f"Siz bilan suhbatlashish menga yoqadi! Boshqa nima kerak? 🌟",
            ])

    async def get_daily_motivation(self) -> str:
        motivations = [
            "🌅 Bugun yangi imkoniyatlar kuni! Har bir qadam oldinga! 💪",
            "⭐ Muvaffaqiyat — bu kichik sa'y-harakatlarning kundalik takrorlanishidir!",
            "🚀 Bugun kecha qilolmagan narsani qila olasiz! Harakat qiling!",
            "💡 Har qiyinchilikning orqasida katta imkoniyat yashiringan! 🌟",
            "🌱 Sekin o'sish ham o'sishdir. To'xtab qolmang!",
            "🔥 Kuchli odam qiyinchiliklardan qo'rqmaydi, balki ularni yengib o'tadi!",
            "✨ Bugun bitta yaxshi ish qiling — o'zingiz uchun yoki boshqalar uchun!",
        ]
        return random.choice(motivations)

ai_chat = AIChatModule()