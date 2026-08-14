import re
from typing import Dict, List
from logger import log

class TextAnalysisModule:
    def __init__(self):
        self.summarizer = None
        self.sentiment_analyzer = None
        self.is_loaded = False

    async def load_models(self):
        try:
            from transformers import pipeline
            log.info("📝 Text analysis modeli yuklanmoqda...")
            self.summarizer = pipeline("summarization", model="facebook/bart-large-cnn", device=-1)
            self.sentiment_analyzer = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english", device=-1)
            self.is_loaded = True
            log.info("✅ Text analysis modellari yuklandi")
        except Exception as e:
            log.warning(f"⚠️ Matn tahlil modeli yuklanmadi ({e})")
            self.is_loaded = False

    async def analyze(self, text: str) -> Dict:
        if not text or len(text.strip()) < 10:
            return {"error": "Matn juda qisqa. Kamida 10 ta belgi kerak."}
        result = {}
        result["word_count"] = len(text.split())
        result["sentence_count"] = len(re.split(r'[.!?]+', text))
        result["char_count"] = len(text)
        result["keywords"] = self._extract_keywords(text)
        result["main_ideas"] = self._extract_main_ideas(text)
        if self.is_loaded and self.summarizer and len(text.split()) > 30:
            try:
                summary_result = self.summarizer(text[:1024], max_length=100, min_length=20, do_sample=False)
                result["summary"] = summary_result[0]["summary_text"]
            except Exception as e:
                result["summary"] = self._simple_summary(text)
        else:
            result["summary"] = self._simple_summary(text)
        if self.is_loaded and self.sentiment_analyzer:
            try:
                sentiment_result = self.sentiment_analyzer(text[:512])
                label = sentiment_result[0]["label"]
                result["sentiment"] = "Ijobiy 😊" if label == "POSITIVE" else "Salbiy 😔"
            except:
                result["sentiment"] = self._simple_sentiment(text)
        else:
            result["sentiment"] = self._simple_sentiment(text)
        return result

    def _extract_keywords(self, text: str, top_n: int = 8) -> List[str]:
        stop_words = {
            "va", "yoki", "ham", "bu", "u", "biz", "siz", "men", "ular",
            "bir", "bilan", "uchun", "dan", "ga", "da", "ni", "ning",
            "the", "a", "an", "is", "are", "was", "were", "be", "have",
            "has", "had", "do", "does", "did", "to", "of", "in", "for",
            "on", "with", "at", "by", "from", "or", "but", "and", "not",
            "this", "that", "it", "i", "we", "they", "you", "he", "she",
        }
        words = re.findall(r'\b\w+\b', text.lower())
        filtered = [w for w in words if w not in stop_words and len(w) >= 3]
        freq = {}
        for word in filtered:
            freq[word] = freq.get(word, 0) + 1
        sorted_words = sorted(freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, count in sorted_words[:top_n]]

    def _extract_main_ideas(self, text: str) -> List[str]:
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        sentences.sort(key=len, reverse=True)
        return sentences[:3]

    def _simple_summary(self, text: str) -> str:
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        if not sentences:
            return text[:200] + "..."
        if len(sentences) <= 3:
            return ". ".join(sentences)
        mid = len(sentences) // 2
        return f"{sentences[0]}. {sentences[mid]}. {sentences[-1]}."

    def _simple_sentiment(self, text: str) -> str:
        positive = ["yaxshi", "ajoyib", "zo'r", "baxtli", "sevaman", "xursand", "good", "great", "happy", "love", "excellent"]
        negative = ["yomon", "qiyin", "xafa", "muammo", "xato", "bad", "terrible", "sad", "hate", "wrong", "problem"]
        text_lower = text.lower()
        pos_count = sum(1 for w in positive if w in text_lower)
        neg_count = sum(1 for w in negative if w in text_lower)
        if pos_count > neg_count:
            return "Ijobiy 😊"
        elif neg_count > pos_count:
            return "Salbiy 😔"
        else:
            return "Neytral 😐"

    def format_analysis_result(self, result: Dict) -> str:
        if "error" in result:
            return f"❌ {result['error']}"
        lines = ["📊 *MATN TAHLILI*\n"]
        lines.append(f"📈 *Statistika:*")
        lines.append(f"  • So'zlar: {result.get('word_count', 0)} ta")
        lines.append(f"  • Jumlalar: {result.get('sentence_count', 0)} ta")
        lines.append(f"  • Belgilar: {result.get('char_count', 0)} ta")
        lines.append(f"  • Kayfiyat: {result.get('sentiment', 'Noma`lum')}\n")
        if result.get("summary"):
            lines.append(f"📝 *Qisqa xulosa:*")
            lines.append(f"_{result['summary']}_\n")
        if result.get("keywords"):
            keywords_str = ", ".join(f"`{kw}`" for kw in result["keywords"])
            lines.append(f"🔑 *Kalit so'zlar:*\n{keywords_str}\n")
        if result.get("main_ideas"):
            lines.append(f"💡 *Asosiy fikrlar:*")
            for i, idea in enumerate(result["main_ideas"][:3], 1):
                lines.append(f"  {i}. _{idea[:100]}_")
        return "\n".join(lines)

text_analysis = TextAnalysisModule()