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

# Список бесплатных моделей LLM7 — если первая не сработает, пробуем следующую
MODELS = [
    "deepseek-v4-flash-0731",
    "gpt-oss:20b",
    "mistral-Nemo-Instruct-2407",
    "qwen2.5-coder:32b",
]

def ask_ai(messages):
    last_error = "не удалось получить ответ"
    for model in MODELS:
        try:
            r = requests.post(
                "https://api.llm7.io/v1/chat/completions",
                json={"model": model, "messages": messages},
                timeout=60
            )
            if r.status_code != 200:
                last_error = f"{model}: {r.status_code} {r.text[:200]}"
                continue
            data = r.json()
            content = data.get("choices", [{}])[0].get("message", {}).get("content")
            if content:
                return content
            last_error = f"{model}: пустой ответ"
        except Exception as e:
            last_error = f"{model}: {e}"
    return f"Ошибка: {last_error}"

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
