import asyncio
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.types import Message, FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.filters import Command
import yt_dlp

TOKEN = "8749086614:AAGC8OH_waalsLBQuddRXc96mhhdOnoNXRo"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Musiqa qidirish funksiyasi (faqat ma'lumot olish uchun)
def search_yt(query):
    ydl_opts = {'format': 'bestaudio/best', 'default_search': 'ytsearch5', 'noplaylist': True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(query, download=False)
        return info['entries']

# Yuklab olish funksiyasi
def download_audio(url, title):
    file_path = f"music_{title[:20]}.mp3"
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': file_path.replace('.mp3', '.%(ext)s'),
        'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'}],
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    return file_path

@dp.message(Command("start"))
async def start(message: Message):
    await message.answer("Sizga qanday musiqa kerak? Nomini yozing!")

@dp.message()
async def search_music(message: Message):
    results = search_yt(message.text)
    keyboard = []
    for res in results:
        btn = [InlineKeyboardButton(text=res['title'][:50], callback_data=f"dl|{res['id']}|{res['title'][:20]}")]
        keyboard.append(btn)
    
    markup = InlineKeyboardMarkup(inline_keyboard=keyboard)
    await message.answer("Topilgan natijalar:", reply_markup=markup)

@dp.callback_query(F.data.startswith("dl|"))
async def download_callback(callback: CallbackQuery):
    _, video_id, title = callback.data.split('|')
    url = f"https://www.youtube.com/watch?v={video_id}"
    msg = await callback.message.answer("Yuklanmoqda... ⏳")
    
    try:
        path = download_audio(url, title)
        audio = FSInputFile(path)
        await callback.message.answer_audio(audio=audio)
        await msg.delete()
        if os.path.exists(path): os.remove(path)
    except Exception as e:
        await callback.message.answer(f"Xato: {e}")

async def main():
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
