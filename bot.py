import asyncio
import json
import os
from dotenv import load_dotenv
load_dotenv()
from datetime import datetime

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart, Command
from aiogram.types import Message

from roblox import search_games, get_game_info

TOKEN = os.getenv("BOT_TOKEN")          # токен из .env, не из кода
WATCH_FILE = "watch.json"               # что наблюдаем: {user_id: [place_id, ...]}
bot = Bot(token=TOKEN, proxy="http://104.248.229.186:8080")
dp = Dispatcher()


def load_watch() -> dict:
    if os.path.exists(WATCH_FILE):
        try:
            with open(WATCH_FILE, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_watch(data: dict):
    with open(WATCH_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Бот по Roblox-играм.\n"
        "/find <название> — найти игру и показать визиты, жанр, ссылку\n"
        "/watch <название> — следить за игрой, бот раз в день пишет про изменение визитов\n"
        "/my — список ваших наблюдаемых игр"
    )


@dp.message(Command("find"))
async def find(message: Message):
    query = message.text.removeprefix("/find").strip()
    if not query:
        await message.answer("Напиши название после /find, например: /find Adopt Me")
        return

    found = search_games(query)
    if not found:
        await message.answer("Не нашёл игр по такому названию. Проверь написание.")
        return

    # Показываем первую найденную игру с подробностями
    place_id, name = found[0]
    info = get_game_info(place_id)
    if not info:
        await message.answer(f"Нашёл «{name}», но не смог снять данные. Попробуй позже.")
        return

    visits = f"{info['visits']:,}" if isinstance(info["visits"], int) else "нет данных"
    text = (
        f"🎮 {info['name']}\n"
        f"📈 Визиты: {visits}\n"
        f"🎭 Жанр: {info['genre']}\n"
        f"🕓 Обновлено: {info['updated']}\n"
        f"🔗 {info['url']}"
    )
    await message.answer(text)


@dp.message(Command("watch"))
async def watch(message: Message):
    query = message.text.removeprefix("/watch").strip()
    if not query:
        await message.answer("Напиши название после /watch, например: /watch Brookhaven")
        return

    found = search_games(query)
    if not found:
        await message.answer("Не нашёл такую игру.")
        return

    place_id, name = found[0]
    data = load_watch()
    uid = str(message.from_user.id)
    data.setdefault(uid, [])
    if place_id not in data[uid]:
        data[uid].append(place_id)
        save_watch(data)
        await message.answer(f"✅ Слежу за «{name}». Раз в день проверю визиты и напишу тебе.")
    else:
        await message.answer("Ты уже следишь за этой игрой.")


@dp.message(Command("my"))
async def my(message: Message):
    data = load_watch()
    uid = str(message.from_user.id)
    ids = data.get(uid, [])
    if not ids:
        await message.answer("Пока ничего не следишь. /watch <название> — добавить.")
        return

    lines = []
    for pid in ids:
        info = get_game_info(pid)
        if info:
            visits = f"{info['visits']:,}" if isinstance(info["visits"], int) else "?"
            lines.append(f"• {info['name']} — {visits} визитов")
        else:
            lines.append(f"• игра {pid} — данные не снялись")
    await message.answer("\n".join(lines))


async def daily_check():
    """Раз в день: для каждой наблюдаемой игры снять визиты и написать владельцу,
    если число изменилось с прошлой проверки."""
    while True:
        await asyncio.sleep(86400)          # 24 часа
        data = load_watch()
        for uid_str, ids in data.items():
            for pid in ids:
                info = get_game_info(pid)
                if not info or not isinstance(info.get("visits"), int):
                    continue
                # Здесь сравнение с прошлым значением — для простоты пишем всегда.
                # В реальном боте храни бы прошлые визиты в watch.json рядом.
                await bot.send_message(
                    int(uid_str),
                    f"📊 {info['name']}: {info['visits']:,} визитов "
                    f"(проверка {datetime.now().strftime('%d.%m %H:%M')})",
                )


async def main():
    # Запускаем ежедневную проверку в фоне
        # Render ждёт порт — поднимем минимальный HTTP-сервер на PORT
    import os as _os
    from aiohttp import web as _web
    _app = _web.Application()
    _app.router.add_get("/", lambda _req: _web.Response(text="ok"))
    _runner = _web.AppRunner(_app)
    await _runner.setup()
    await _web.TCPSite(_runner, "0.0.0.0", int(_os.getenv("PORT", "8080"))).start()
    from proxy import start as _start_proxy
    await _start_proxy()
    asyncio.create_task(daily_check())
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())