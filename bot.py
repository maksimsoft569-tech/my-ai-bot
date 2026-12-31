import os, asyncio, requests, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from aiogram import Bot, Dispatcher, F

BOT_TOKEN = os.getenv("TELEGRAM_TOKEN")

# --- Фиктивный HTTP-сервер для Render Web Service ---
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

def run_server():
    port = int(os.getenv("PORT", 8080))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

threading.Thread(target=run_server, daemon=True).start()
# --- Конец фиктивного сервера ---

bot = Bot(BOT_TOKEN)
dp = Dispatcher()
sessions = {}

def ask_ai(messages):
    r = requests.post(
        "https://text.pollinations.ai/openai",
        json={"model": "openai", "messages": messages},
        timeout=60
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]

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
    await msg.answer(ans)

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
