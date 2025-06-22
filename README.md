# 🤖 BioBERT Telegram Bot

A Telegram bot for interacting with the BioBERT-LLM backend via WebSocket. It receives a user's medical question, authenticates via JWT, sends the question to the model, and returns the AI-generated answer.

---

## 🚀 Features

- Accepts questions via Telegram
- Authenticates users via backend with JWT
- Sends questions via WebSocket (`socket.io`)
- Receives and formats model answers
- Caches JWT tokens per user

---

## 🛠️ Requirements

If you run locally:

- Python 3.9+
- `aiogram` v3
- `aiohttp`, `websockets`, `python-dotenv`

### Install dependencies (if local):

```bash
pip install -r requirements.txt
```

---

## 📦 Environment variables

Create a `.env` file in the root directory with the following:

```env
API_TOKEN=your_telegram_bot_token
TG_SECRET=your_secret_shared_with_backend
BACKEND_URL=your.backend.host:port
```

Example:
```env
API_TOKEN=123456:ABCDEF-your-token
TG_SECRET=my-secret
BACKEND_URL=localhost:3000
```

---

## ▶️ Run from Docker (no source code needed)

You can run the bot directly from the Docker image without cloning the repo:

```bash
docker run -d \
  --name telegram-bot \
  -e API_TOKEN=your_telegram_bot_token \
  -e TG_SECRET=your_secret_shared_with_backend \
  -e BACKEND_URL=your.backend.host:port \
  ozzey72/biobert-telegram-bot
```

> Example:
> ```bash
> docker run -d \
>   -e API_TOKEN=123456:ABCDEF \
>   -e TG_SECRET=mysecret \
>   -e BACKEND_URL=api.biobert.ai \
>   ozzey72/biobert-telegram-bot
> ```

---

## 📚 Example Answer Format

```text
Напрямок: <b>Кардіологія</b>
Категорія: <b>Кардіолог</b>
Швидка рекомендація:

Drink water and don't panic.
```

---

## 🔐 Authentication Endpoint

The backend should expose the following route:

```
POST http://<BACKEND_URL>/auth/telegram
{
  "telegram_user_id": 123,
  "telegram_username": "User",
  "secret": "TG_SECRET"
}
```

Response must contain:

```json
{ "access_token": "..." }
```

---

## 🧠 WebSocket Events

- `42["question", { "text": "..." }]` — send question
- `42["answer", { "answer": "...", "category": "...", "direction": "..." }]` — receive answer

---

## 🧪 File structure
```
main.py               # Bot source
.env                  # Your environment variables
requirements.txt      # Python dependencies
Dockerfile            # Docker config (pre-built image already available)
```

---

## 🐳 Build & run locally with Docker (optional)

If you want to build your own version:

```bash
docker build -t biobert-bot .
docker run -d --env-file .env biobert-bot
```

---

## 📩 Example Telegram interaction

> 🧑‍💬 User:
> ```
> Why i have pain in heart after running?
> ```

> 🤖 Bot:
> ```
> Напрямок: <b>Кардіологія</b>
> Категорія: <b>Кардіолог</b>
> Швидка рекомендація:
>
> There may be a temporary increase in the load on the heart. If the pain persists, consult a cardiologist.
> ```
---
