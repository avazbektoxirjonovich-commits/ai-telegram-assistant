import random
from typing import List, Dict
from config import MUSIC_DATABASE
from logger import log

class MusicRecommendationModule:
    def __init__(self):
        self.music_db = MUSIC_DATABASE
        self.mood_synonyms = {
            "motivatsiya": ["motivatsiya", "ilhom", "kuch", "g'ayrat", "energiya", "motivation"],
            "xafa": ["xafa", "g'amgin", "qayg'u", "yig'i", "sad", "yolg'iz", "afsus"],
            "quvnoq": ["quvnoq", "xursand", "shod", "bayram", "happy", "baxtli", "zavq"],
            "romantik": ["romantik", "sevgi", "muhabbat", "oshiq", "love", "ishq"],
            "dam olish": ["dam olish", "relax", "tin olish", "tinch", "hordiq"],
        }

    async def recommend(self, mood_text: str, count: int = 5) -> Dict:
        detected_mood = self._detect_mood(mood_text.lower())
        if not detected_mood:
            return {"mood": "noma'lum", "songs": [], "message": self._get_help_message()}
        songs = self.music_db.get(detected_mood, [])
        if not songs:
            return {"mood": detected_mood, "songs": [], "message": "Bu kayfiyat uchun qo'shiq yo'q."}
        selected_songs = random.sample(songs, min(count, len(songs)))
        return {"mood": detected_mood, "songs": selected_songs, "message": None}

    def _detect_mood(self, text: str) -> str:
        for mood, synonyms in self.mood_synonyms.items():
            for synonym in synonyms:
                if synonym in text:
                    return mood
        for mood in self.music_db.keys():
            if mood in text:
                return mood
        return None

    def _get_help_message(self) -> str:
        moods = list(self.music_db.keys())
        moods_str = "\n".join(f"  • {m}" for m in moods)
        return f"❓ Kayfiyatingizni aniqlay olmadim.\n\n📋 Mavjud kayfiyatlar:\n{moods_str}\n\nMasalan: `/musiqa motivatsiya`"

    def format_result(self, result: Dict) -> str:
        if result.get("message") and not result.get("songs"):
            return result["message"]
        mood_emojis = {
            "motivatsiya": "💪", "xafa": "😔", "quvnoq": "😄",
            "romantik": "❤️", "dam olish": "😌",
        }
        emoji = mood_emojis.get(result["mood"], "🎵")
        lines = [f"{emoji} *{result['mood'].capitalize()} kayfiyat uchun tavsiyalar:*\n"]
        for i, song in enumerate(result["songs"], 1):
            lines.append(f"{i}. {song}")
        lines.append(f"\n🎧 Yaxshi tinglashlar!")
        lines.append(f"\nBoshqa kayfiyat: `/musiqa [kayfiyat]`")
        return "\n".join(lines)

    def get_all_moods(self) -> List[str]:
        return list(self.music_db.keys())

music_recommendation = MusicRecommendationModule()