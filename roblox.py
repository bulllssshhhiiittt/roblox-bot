import json
import urllib.request
import urllib.parse

# Несколько публичных зеркал официального Roblox games API.
# Бот берёт первое, что ответило данными (не пустым errors).
# Порядок: самые надёжные на первом месте.
BASES = [
    "https://games.roproxy.com/v1/games",
    "https://games.rprxy.xyz/v1/games",
    "https://roproxy.com/v1/games",
]

def _fetch(url: str, timeout: float = 10.0):
    """Загрузить URL через любое живое зеркало.

    Пробует каждый BASE из списка: подставляет его в начало url и ждёт JSON.
    Возвращает распарсенный dict, если ответ — не пустой errors и не пусто.
    Если все зеркала молчат — возвращает None.
    """
    for base in BASES:
        full = base + url
        try:
            req = urllib.request.Request(
                full,
                headers={"User-Agent": "Mozilla/5.0 (telegram-roblox-bot/1.0)"},
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.load(resp)
            # пустой errors или пусто — считаем «не ответил», пробуем следующий
            if isinstance(data, dict):
                if data.get("errors") and len(data["errors"]) > 0 and not data.get("games") and not data.get("name"):
                    continue
            if data:
                return data
        except Exception:
            continue
    return None


def search_games(query: str, limit: int = 5):
    """Поиск игр по названию. Возвращает список (place_id, name) или []."""
    q = urllib.parse.quote(query)
    data = _fetch(f"/search?keyword={q}&limit={limit}")
    if not data:
        return []
    out = []
    for item in data.get("games", []):
        place_id = item.get("placeId") or item.get("id")
        name = item.get("name") or "без названия"
        if place_id:
            out.append((int(place_id), name))
    return out


def get_game_info(place_id: int):
    """Снять данные об игре по place_id.

    Возвращает словарь: name, visits, genre, updated, url.
    """
    data = _fetch(f"/get-game-info?placeId={place_id}")
    if not data:
        return None
    # официальный API отдаёт name/visits прямо; зеркала — те же поля
    return {
        "name": data.get("name") or "без названия",
        "visits": data.get("visits"),
        "genre": data.get("genre") or "не указан",
        "updated": data.get("lastUpdated") or "неизвестно",
        "url": f"https://www.roblox.com/games/{place_id}/",
    }