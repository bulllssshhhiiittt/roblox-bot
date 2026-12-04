import json
import urllib.request
import urllib.parse
from aiohttp import web

# Локальный прокси внутри Render-сервера: бот ходит сюда (localhost),
# а этот маленький сервер ходит до Roblox ИЗ США напрямую, минуя зеркала.
# Никакого API-ключа не нужно — используется публичный games API Roblox
# через официальный домен, который у сервера Render открыт.

ROUTES = [
    ("/v1/games/search", "https://games.roblox.com/v1/games/search"),
    ("/v1/games/get-game-info", "https://games.roblox.com/v1/games/get-game-info"),
]

async def handle(request):
    path = request.path
    for prefix, upstream in ROUTES:
        if path.startswith(prefix):
            target = upstream + "?" + request.query_string
            try:
                req = urllib.request.Request(
                    target,
                    headers={"User-Agent": "Mozilla/5.0 (roblox-local-proxy/1.0)"},
                )
                with urllib.request.urlopen(req, timeout=15) as resp:
                    body = resp.read()
                print("[proxy] got", len(body), "bytes from", target)
                return web.Response(body=body, content_type="application/json")
            except Exception:
                return web.Response(text='{"errors":[{"code":0,"message":"proxy failed"}]}', status=502)
    return web.Response(text="not found", status=404)

async def start(host="0.0.0.0", port=8081):
    app = web.Application()
    app.router.add_get("/{tail:.*}", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, host, port).start()
    print(f"local proxy up on {host}:{port}")