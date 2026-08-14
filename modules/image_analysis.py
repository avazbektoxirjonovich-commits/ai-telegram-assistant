import asyncio
from pathlib import Path
from typing import Dict, Optional
from config import IMAGES_DIR
from logger import log

class ImageAnalysisModule:
    def __init__(self):
        self.model = None
        self.processor = None
        self.is_loaded = False

    async def load_model(self):
        try:
            from transformers import BlipProcessor, BlipForConditionalGeneration
            import torch
            log.info("🖼 Image analysis modeli yuklanmoqda...")
            model_name = "Salesforce/blip-image-captioning-base"
            self.processor = BlipProcessor.from_pretrained(model_name)
            self.model = BlipForConditionalGeneration.from_pretrained(model_name)
            self.model.eval()
            self.is_loaded = True
            log.info("✅ Image analysis modeli yuklandi")
        except Exception as e:
            log.warning(f"⚠️ Image analysis modeli yuklanmadi ({e})")
            self.is_loaded = False

    async def analyze(self, image_path: str) -> Dict:
        result = {}
        result["info"] = await self._get_image_info(image_path)
        if self.is_loaded:
            result["caption"] = await asyncio.to_thread(self._generate_caption, image_path)
        else:
            result["caption"] = self._fallback_description(image_path)
        result["colors"] = await asyncio.to_thread(self._detect_colors, image_path)
        return result

    def _generate_caption(self, image_path: str) -> str:
        try:
            from PIL import Image
            import torch
            image = Image.open(image_path).convert("RGB")
            inputs = self.processor(image, return_tensors="pt")
            with torch.no_grad():
                out = self.model.generate(**inputs, max_new_tokens=50, num_beams=5, early_stopping=True)
            return self.processor.decode(out[0], skip_special_tokens=True)
        except Exception as e:
            log.error(f"Caption xatosi: {e}")
            return "Rasmni tavsiflay olmadim"

    def _fallback_description(self, image_path: str) -> str:
        try:
            from PIL import Image
            img = Image.open(image_path)
            width, height = img.size
            if width > 1920:
                size_desc = "katta o'lchamli"
            elif width > 800:
                size_desc = "o'rta o'lchamli"
            else:
                size_desc = "kichik o'lchamli"
            color_desc = "rangli" if img.mode == "RGB" else "oq-qora"
            return f"{size_desc}, {color_desc} rasm ({width}x{height} px)"
        except:
            return "Rasm yuklab olindi"

    def _detect_colors(self, image_path: str) -> list:
        try:
            from PIL import Image
            img = Image.open(image_path).convert("RGB")
            img = img.resize((100, 100))
            pixels = list(img.getdata())
            color_counts = {"qizil": 0, "yashil": 0, "ko'k": 0, "sariq": 0, "oq": 0, "qora": 0, "kulrang": 0}
            for r, g, b in pixels:
                if r > 200 and g > 200 and b > 200:
                    color_counts["oq"] += 1
                elif r < 50 and g < 50 and b < 50:
                    color_counts["qora"] += 1
                elif abs(r-g) < 30 and abs(g-b) < 30:
                    color_counts["kulrang"] += 1
                elif r > g and r > b:
                    color_counts["qizil"] += 1
                elif g > r and g > b:
                    color_counts["yashil"] += 1
                elif b > r and b > g:
                    color_counts["ko'k"] += 1
                elif r > 180 and g > 180 and b < 100:
                    color_counts["sariq"] += 1
            sorted_colors = sorted(color_counts.items(), key=lambda x: x[1], reverse=True)
            return [color for color, count in sorted_colors[:3] if count > 100]
        except Exception as e:
            return []

    async def _get_image_info(self, image_path: str) -> Dict:
        try:
            from PIL import Image
            import os
            img = Image.open(image_path)
            file_size = os.path.getsize(image_path)
            return {
                "width": img.size[0], "height": img.size[1],
                "mode": img.mode,
                "format": img.format or Path(image_path).suffix.upper().replace(".", ""),
                "size_kb": round(file_size / 1024, 1)
            }
        except:
            return {}

    def format_result(self, result: Dict) -> str:
        lines = ["🖼 *RASM TAHLILI*\n"]
        if result.get("caption"):
            lines.append(f"👁 *Rasmda ko'rinadi:*\n_{result['caption']}_\n")
        if result.get("info"):
            info = result["info"]
            lines.append(f"📐 *Texnik ma'lumot:*")
            if info.get("width"):
                lines.append(f"  • O'lcham: {info['width']}×{info['height']} px")
            if info.get("size_kb"):
                lines.append(f"  • Hajm: {info['size_kb']} KB")
        if result.get("colors"):
            lines.append(f"\n🎨 *Asosiy ranglar:* {', '.join(result['colors'])}")
        return "\n".join(lines)

image_analysis = ImageAnalysisModule()