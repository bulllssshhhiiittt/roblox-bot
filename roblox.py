import json
import urllib.request
import urllib.parse

# Бот ходит к локальному прокси (proxy.py на localhost:8081), а тот —
# до Roblox из США напрямую, без внешних зеркал и без API-ключа.
BASE = "http://localhost:8081/v1/games"

def _fetch(url: str, timeout: float = 15.0):
    full = BASE + url
    try:
        req = urllib.request.Request(
            full,
            headers={"User-Agent": "Mozilla/5.0 (telegram-roblox-bot/1.0)"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.load(resp)
        return data if data else None
    except Exception:
        return None

def search_games(query: str, limit: int = 5):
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
    data = _fetch(f"/get-game-info?placeId={place_id}")
    if not data:
        return None
    return {
        "name": data.get("name") or "без названия",
        "visits": data.get("visits"),
        "genre": data.get("genre") or "не указан",
        "updated": data.get("lastUpdated") or "неизвестно",
        "url": f"https://www.roblox.com/games/{place_id}/",
    }