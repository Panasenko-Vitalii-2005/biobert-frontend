import asyncio
import json
import logging
import os
import aiohttp
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.enums import ParseMode
from aiogram.types import Message
from aiogram.types import ReplyKeyboardRemove
from aiogram.client.default import DefaultBotProperties
from websockets import connect
from dotenv import load_dotenv

load_dotenv()

API_TOKEN = os.getenv('API_TOKEN')
TG_SECRET = os.getenv('TG_SECRET')
BACKEND_URL = os.getenv('BACKEND_URL')

BACKEND_AUTH_URL = f"http://{BACKEND_URL}/auth/telegram"
WS_URL = f"ws://{BACKEND_URL}/socket.io/?EIO=4&transport=websocket"

bot = Bot(
    token=API_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()

user_tokens = {}

def translate_direction_to_uk(speciality: str) -> str:
    translations = {
        "None": "Не визначено",
        "Cardiology": "Кардіологія",
        "Hematology": "Гематологія",
        "Oncology": "Онкологія",
        "Endocrinology": "Ендокринологія",
        "Respiratory": "Пульмонологія",
        "Allergy": "Алергологія",
        "Dermatology": "Дерматологія",
        "Nephrology": "Нефрологія",
        "Gastroenterology": "Гастроентерологія",
        "Rheumatology": "Ревматологія",
        "Otorhinolaryngology": "Отоларингологія",
        "Anesthesiology": "Анестезіологія",
        "Biochemistry": "Біохімія",
        "Pharmacology": "Фармакологія",
        "Psychiatry": "Психіатрія",
        "Microbiology": "Мікробіологія",
        "Physiology": "Фізіологія",
        "Pathology": "Патологія",
        "Obstetrics": "Акушерство",
        "Gynecology": "Гінекологія",
        "Surgery": "Хірургія",
        "Emergency": "Невідкладна допомога",
        "Orthopedics": "Ортопедія",
        "Neurology": "Неврологія",
        "Urology": "Урологія",
        "Anatomy": "Анатомія",
        "Genetics": "Генетика",
        "Radiology": "Радіологія",
        "Ophthalmology": "Офтальмологія",
        "Odontology": "Стоматологія",
        "Pediatrics": "Педіатрія",
        "Geriatrics": "Геріатрія",
        "Nursing": "Медсестринство",
        "Chemistry": "Хімія",
        "Psychology": "Психологія"
    }
    return translations.get(speciality, "Невідомо")

def translate_speciality_to_uk(speciality: str) -> str:
    translations = {
        "None": "Не визначено",
        "Cardiology": "Кардіолог",
        "Hematology": "Гематолог",
        "Oncology": "Онколог",
        "Endocrinology": "Ендокринолог",
        "Respiratory": "Пульмонолог",
        "Allergy": "Алерголог",
        "Dermatology": "Дерматолог",
        "Nephrology": "Нефролог",
        "Gastroenterology": "Гастроентеролог",
        "Rheumatology": "Ревматолог",
        "Otorhinolaryngology": "ЛОР (отоларинголог)",
        "Anesthesiology": "Анестезіолог",
        "Biochemistry": "Біохімік",
        "Pharmacology": "Фармаколог",
        "Psychiatry": "Психіатр",
        "Microbiology": "Мікробіолог",
        "Physiology": "Фізіолог",
        "Pathology": "Патологоанатом",
        "Obstetrics": "Акушер",
        "Gynecology": "Гінеколог",
        "Surgery": "Хірург",
        "Emergency": "Лікар невідкладної допомоги",
        "Orthopedics": "Ортопед",
        "Neurology": "Невролог",
        "Urology": "Уролог",
        "Anatomy": "Анатоміст",
        "Genetics": "Генетик",
        "Radiology": "Радіолог",
        "Ophthalmology": "Офтальмолог",
        "Odontology": "Стоматолог",
        "Pediatrics": "Педіатр",
        "Geriatrics": "Геріатр",
        "Nursing": "Медсестра / Медбрат",
        "Chemistry": "Хімік",
        "Psychology": "Психолог"
    }
    return translations.get(speciality, "Невідомо")

def format_answer(question): 
    direction = translate_direction_to_uk(question["direction"])
    category = translate_speciality_to_uk(question["category"])

    return f"""Напрямок: <b>{direction}</b>
Категорія: <b>{category}</b>
Швидка рекомендація:

{question["answer"]}
"""

async def get_jwt_token(telegram_id: int) -> str:
    async with aiohttp.ClientSession() as session:
        async with session.post(BACKEND_AUTH_URL, json={
            "telegram_user_id": telegram_id, 
            "telegram_username": "Telegram User",
            "secret": TG_SECRET
            }) as resp:
            if resp.status == 201 or resp.status == 200:
                data = await resp.json()
                return data["access_token"]
            else:
                logging.error("Auth failed")
                return None

async def websocket_ask_question(jwt_token, question, telegram_id):
    async with connect(f"{WS_URL}&token={jwt_token}") as ws:
        # Socket.IO protocol opening handshake
        await ws.send("40")  # open connection
        await asyncio.sleep(1)  # wait for ack

        msg = f'42["question", {json.dumps(question)}]'
        await ws.send(msg)

        while True:
            response = await ws.recv()
            if response.startswith("42"):
                data = json.loads(response[2:])
                event, message = data
                if event == "answer":
                    logging.log(logging.INFO, data) 
                    answer = format_answer(json.loads(message))
                    logging.log(logging.INFO, answer)
                    return answer

@dp.message(CommandStart())
async def handle_start(message: Message):
    await message.answer("Send me a question and I’ll get the answer for you.")

@dp.message()
async def handle_message(message: Message):
    telegram_id = message.from_user.id
    question = message.text.strip()

    # Ignore commands
    if question.startswith("/"):
        return

    # Get or refresh token
    token = user_tokens.get(telegram_id)
    if not token:
        token = await get_jwt_token(telegram_id)
        if not token:
            await message.answer("Authentication failed. Try again later.")
            return
        user_tokens[telegram_id] = token

    try:
        answer = await websocket_ask_question(token, question, telegram_id)
        await message.answer(answer or "No response from model.")
        
    except Exception as e:
        logging.exception(e)
        await message.answer("Something went wrong. Please try again.")

async def main():
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
