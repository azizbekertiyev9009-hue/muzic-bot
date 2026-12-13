import os
import asyncio
import logging
from aiohttp import web
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
import yt_dlp

BOT_TOKEN = os.getenv("BOT_TOKEN", "BU_YERGA_TOKENINGIZNI_QO'YING")

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def start_cmd(message: types.Message):
    await message.answer(
        "👋 Salom! Menga **YouTube / Instagram havola (link)** yuboring "
        "yoki **qo‘shiq nomini** yozing — men uni topib yuklab beraman!"
    )

@dp.message(F.text)
async def handle_music(message: types.Message):
    query = message.text.strip()
    wait_msg = await message.answer("⏳ Qidirilmoqda va yuklanmoqda, biroz kuting...")

    is_url = query.startswith(("http://", "https://"))
    search_query = query if is_url else f"ytsearch1:{query}"

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': 'downloads/%(id)s.%(ext)s',
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
        'extractor_args': {
            'youtube': {
                'player_client': ['android', 'ios', 'web'],
            }
        },
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }

    try:
        os.makedirs("downloads", exist_ok=True)
        loop = asyncio.get_event_loop()

        def download():
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(search_query, download=True)
                if 'entries' in info:
                    info = info['entries'][0]
                filename = ydl.prepare_filename(info)
                mp3_file = os.path.splitext(filename)[0] + ".mp3"
                return mp3_file, info.get('title', 'Musiqa')

        file_path, title = await loop.run_in_executor(None, download)

        audio_file = types.FSInputFile(file_path)
        await message.answer_audio(audio=audio_file, title=title)
        await wait_msg.delete()

        if os.path.exists(file_path):
            os.remove(file_path)

    except Exception as e:
        logging.error(f"Xatolik: {e}")
        await wait_msg.edit_text("❌ Yuklab olishda xatolik yuz berdi. Boshqa nom yoki havola yuborib ko‘ring.")

async def handle_web(request):
    return web.Response(text="Bot ishlayapti!")

async def start_web_server():
    app = web.Application()
    app.router.add_get("/", handle_web)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

async def main():
    await start_web_server()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
