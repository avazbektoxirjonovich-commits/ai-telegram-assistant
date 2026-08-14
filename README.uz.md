# AI Telegram Assistant

**Ko'p modulli Telegram yordamchisi — chat, ovozni matnga o'tkazish, rasmga izoh, matn tahlili, musiqa tavsiyasi, xotira va rejalashtiruvchi — real kichik mahalliy modellar va xushmuomala qoidaviy fallback bilan.**

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Aiogram](https://img.shields.io/badge/Aiogram-3-2CA5E0)
![Transformers](https://img.shields.io/badge/Transformers-lazy--loaded-FFD21E)
![Litsenziya](https://img.shields.io/badge/litsenziya-MIT-blue)

[English](README.md) | [O'zbek](README.uz.md)

> **Halol holat:** bu ko'p modulli prototip. Bir nechta modul birinchi ishlatilganda real Hugging Face modellarini yuklaydi (chat uchun DialoGPT, rasm izohi uchun BLIP) va model yuklanmasa yoki keshlanmagan bo'lsa qoidaviy javoblarga qaytadi — bu modul kodini bevosita o'qib tasdiqlangan, nom asosida taxmin qilinmagan.

## Tavsif

Bir nechta mustaqil modulni birlashtirgan o'zbek tilidagi Telegram bot: suhbat, ovozli xabarni matnga o'tkazish, rasmga izoh, matn tahlili, kayfiyatga qarab musiqa tavsiyasi, kunlik reja va foydalanuvchi bo'yicha xotira.

## Demo

![Arxitektura](docs/architecture/system.svg)

Bu repo uchun skrinshot, GIF yoki video yo'q: bu botning butun interfeysi Telegram'ning o'z chat mijozi, veb-sahifa emas — avtomatlashtirilgan agent skrinshot qila oladigan brauzerda render qilinadigan UI yo'q, va uni jonli sinash haqiqiy bot tokeni bilan haqiqiy Telegram API'ga qarshi ishga tushirishni talab qiladi (faqat hujjatlashtirish o'tishi doirasidan tashqarida, va bu repo nashr qilinishidan oldin token almashtirilishi kerak — pastdagi Xavfsizlik bo'limiga qarang). Yuqoridagi arxitektura diagrammasi haqiqiy modul strukturasini hujjatlashtiradi.

## Xususiyatlar

- **Chat** (`modules/ai_chat.py`): `microsoft/DialoGPT-small`ni lazy-load qiladi; yuklanmasa kichik skriptlangan javoblarga qaytadi
- **Rasmga izoh** (`modules/image_analysis.py`): `Salesforce/blip-image-captioning-base` (BLIP)ni lazy-load qiladi; mavjud bo'lmasa asosiy rasm ma'lumotiga (o'lcham/ranglar) qaytadi
- **Ovozni matnga o'tkazish** (`modules/voice_analysis.py`): `speech_recognition` kutubxonasi orqali
- **Matn tahlili**, **musiqa tavsiyasi**, **kunlik reja**, **foydalanuvchi xotirasi**
- Daqiqasiga xabarlar sonini cheklash

## Arxitektura

[docs/architecture/system.svg](docs/architecture/system.svg) ga qarang.

```
Telegram yangilanishi
    ↓
aiogram Dispatcher
    ↓
modules/*  (ai_chat, voice_analysis, image_analysis, text_analysis,
            music_recommendation, planner, memory_system)
    ↓
SQLite (database.py)
```

## Xavfsizlik

- **Ushbu repo nashr qilinishidan oldin talab qilinadigan harakat:** hozirda lokal `.env` faylida jonli Telegram bot tokeni oshkor holda turibdi. Har qanday push'dan oldin @BotFather orqali bekor qilinib, qayta yaratilishi shart.
- `.env` git tomonidan e'tiborga olinmaydi; faqat `.env.example` (bo'sh qiymat) repo'ga qo'shilgan.
- `data/`, `model_cache/`, `logs/` git'da yo'q — hech qanday foydalanuvchi yuklagan ovoz/rasm fayli yoki lokal baza nashr qilinmaydi.

## O'rnatish

```bash
git clone <this-repository>
cd "bot telegram"
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # o'z bot tokeningizni qo'shing
python bot.py
```

## Roadmap

- [ ] Oshkor bo'lgan Telegram tokenini almashtirish, so'ng nashr qilish
- [ ] Avtomatlashtirilgan testlar qo'shish
- [ ] Faqat test bot akkaunti bilan skrinshot/GIF yozib olish

## Litsenziya

MIT — qarang [LICENSE](LICENSE).
