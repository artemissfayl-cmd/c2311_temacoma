"""Telegram-бот. Доступ только для ADMIN_ID."""
from __future__ import annotations

import os

import aiohttp
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (KeyboardButton, Message,
                           ReplyKeyboardMarkup)
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.environ["9276540676:AAGgx2QgCEwd_DjqtWbtuZasM03eRcwn5rY"]
ADMIN_ID = int(os.environ["8081420464"])
AGENT_URL = os.environ["AGENT_URL=http://192.168.0.104:8080"].rstrip("/")
AGENT_TOKEN = os.environ["W3!qF8#nJ5@rX2$vM9&kP4*tL7Zc6Ba"]

KB = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🔋 Включить ПК")],
        [KeyboardButton(text="⏻ Выключить"), KeyboardButton(text="🌙 Сон")],
        [KeyboardButton(text="🔒 Блокировка")],
    ],
    resize_keyboard=True,
)

ENDPOINTS = {
    "🔋 Включить ПК": "wake",
    "⏻ Выключить": "shutdown",
    "🌙 Сон": "sleep",
    "🔒 Блокировка": "lock",
}

dp = Dispatcher()


def only_admin(message: Message) -> bool:
    return message.from_user is not None and message.from_user.id == ADMIN_ID


async def call_agent(path: str) -> dict:
    url = f"{AGENT_URL}/{path}"
    timeout = aiohttp.ClientTimeout(total=15)
    async with aiohttp.ClientSession(timeout=timeout) as s:
        async with s.post(url, headers={"X-Agent-Token": AGENT_TOKEN}) as r:
            try:
                data = await r.json()
            except Exception:
                data = {"detail": await r.text()}
            return {"status": r.status, **data}


@dp.message(CommandStart(), F.from_user.id == ADMIN_ID)
async def start(message: Message) -> None:
    await message.answer("Готово. Выбирай действие:", reply_markup=KB)


@dp.message(F.text.in_(ENDPOINTS.keys()), F.from_user.id == ADMIN_ID)
async def control(message: Message) -> None:
    res = await call_agent(ENDPOINTS[message.text])
    st = res["status"]

    if st == 200:
        await message.answer(f"✅ {message.text} — выполнено")
    elif st == 409:
        await message.answer(f"⚠️ {res.get('detail', 'Агент отклонил запрос')}")
    elif st == 401:
        await message.answer("❌ Агент отклонил токен (AGENT_TOKEN не совпадает)")
    elif st == 500:
        await message.answer(f"❌ Ошибка на агенте: {res.get('detail')}")
    else:
        await message.answer("❌ Агент недоступен. Проверь AGENT_URL и запуск агента")


@dp.message()
async def denied(message: Message) -> None:
    if not only_admin(message):
        await message.answer("⛔ Нет доступа")
    else:
        await message.answer("Используй кнопки ниже 👇", reply_markup=KB)


def main() -> None:
    import asyncio
    asyncio.run(Bot(token=BOT_TOKEN).start_routing(
        dp, dp.emit, commands={"start": "start"}))


if __name__ == "__main__":
    main()