import asyncio
from pathlib import Path
from typing import Dict, Optional
from config import VOICES_DIR
from logger import log

class VoiceAnalysisModule:
    def __init__(self):
        self.recognizer = None
        self.is_loaded = False

    async def load(self):
        try:
            import speech_recognition as sr
            self.recognizer = sr.Recognizer()
            self.is_loaded = True
            log.info("✅ Voice analysis moduli yuklandi")
        except ImportError:
            log.warning("⚠️ SpeechRecognition o'rnatilmagan")
            self.is_loaded = False

    async def transcribe(self, audio_path: str, language: str = "uz-UZ") -> Dict:
        if not self.is_loaded:
            return {"text": "⚠️ Ovoz tahlili moduli yuklanmagan.", "error": True}
        try:
            wav_path = await self._convert_to_wav(audio_path)
            if not wav_path:
                return {"text": "❌ Audio fayl konvertatsiya qilishda xato.", "error": True}
            result = await asyncio.to_thread(self._recognize_speech, wav_path, language)
            if wav_path != audio_path:
                Path(wav_path).unlink(missing_ok=True)
            return result
        except Exception as e:
            log.error(f"Voice transcription xatosi: {e}")
            return {"text": f"❌ Xato: {str(e)}", "error": True}

    def _recognize_speech(self, wav_path: str, language: str) -> Dict:
        import speech_recognition as sr
        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_path) as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.record(source)
        try:
            text = recognizer.recognize_google(audio, language=language)
            return {"text": text, "service": "Google Speech", "language": language, "error": False}
        except sr.UnknownValueError:
            return {"text": "❌ Ovoz tushunilmadi. Aniqroq gapiring.", "error": True}
        except sr.RequestError as e:
            return {"text": f"❌ Internet yo'q: {e}", "error": True}

    async def _convert_to_wav(self, audio_path: str) -> Optional[str]:
        audio_path = Path(audio_path)
        if audio_path.suffix.lower() == ".wav":
            return str(audio_path)
        try:
            from pydub import AudioSegment
            wav_path = audio_path.with_suffix(".wav")
            suffix = audio_path.suffix.lower()
            if suffix == ".ogg":
                audio = AudioSegment.from_ogg(str(audio_path))
            elif suffix == ".mp3":
                audio = AudioSegment.from_mp3(str(audio_path))
            else:
                audio = AudioSegment.from_file(str(audio_path))
            audio.export(str(wav_path), format="wav")
            return str(wav_path)
        except Exception as e:
            log.error(f"Audio konvertatsiya xatosi: {e}")
            return str(audio_path)

    def format_result(self, result: Dict) -> str:
        if result.get("error"):
            return result["text"]
        lines = ["🎤 *OVOZ TAHLILI*\n"]
        lines.append(f"📝 *Matnga o'girildi:*")
        lines.append(f"_{result['text']}_\n")
        if result.get("service"):
            lines.append(f"🔧 Xizmat: {result['service']}")
        return "\n".join(lines)

voice_analysis = VoiceAnalysisModule()