import os, asyncio, requests, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from aiogram import Bot, Dispatcher, F

BOT_TOKEN = os.getenv("TELEGRAM_TOKEN")

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")
    def log_message(self, format, *args):
        pass

def run_server():
    port = int(os.getenv("PORT", 8080))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

threading.Thread(target=run_server, daemon=True).start()

bot = Bot(BOT_TOKEN)
dp = Dispatcher()
sessions = {}

SIGNATURE = "\n\n👤 Основатель: @amaraIov"

def ask_ai(messages):
    r = requests.post(
        "https://api.llm7.io/v1/chat/completions",
        json={"model": "deepseek-v4-flash", "messages": messages},
        timeout=60
    )
    r.raise_for_status()
    data = r.json()
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        return str(data)

@dp.message(F.text)
async def handle(msg):
    uid = msg.from_user.id
    h = sessions.setdefault(uid, [{"role": "system",
        "content": "Ты — Умник, дружелюбный ИИ-ассистент. Отвечай по-русски."}])
    h.append({"role": "user", "content": msg.text})
    await msg.answer("⏳")
    try:
        ans = await asyncio.to_thread(ask_ai, h)
    except Exception as e:
        ans = f"Ошибка: {e}"
    await msg.answer(ans + SIGNATURE)

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
