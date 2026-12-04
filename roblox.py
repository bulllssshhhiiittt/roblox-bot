import re
import json
import urllib.request
import urllib.parse

# Публичный прокси Roblox: не требует API-ключа и не упирается в CORS.
# games.roproxy.com — зеркало официального games.roblox.com.
BASE = "https://games.roproxy.com/v1/games"

def _fetch(url: str, timeout: float = 10.0):
    """Загрузить URL и вернуть распарсенный JSON или None."""
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (telegram-roblox-bot/1.0)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.load(resp)
    except Exception:
        return None


def search_games(query: str, limit: int = 5):
    """Поиск игр по названию. Возвращает список (place_id, name) или []."""
    q = urllib.parse.quote(query)
    data = _fetch(f"{BASE}/search?keyword={q}&limit={limit}")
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
    Поле 'playing' (сколько сейчас в игре) отдаётся не всегда — берём что есть.
    """
    data = _fetch(f"{BASE}/get-game-info?placeId={place_id}")
    if not data:
        return None
    return {
        "name": data.get("name") or "без названия",
        "visits": data.get("visits"),          # число визитов (может быть None)
        "genre": data.get("genre") or "не указан",
        "updated": data.get("lastUpdated") or "неизвестно",
        "url": f"https://www.roblox.com/games/{place_id}/",
    }