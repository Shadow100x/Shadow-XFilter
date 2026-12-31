"""Tiny HTTP server: a health endpoint for uptime monitors and PaaS health checks."""
from __future__ import annotations

import time

from aiohttp import web


async def start_web(port: int, started_at: float, extra_routes=()) -> web.AppRunner:
    async def health(_request: web.Request) -> web.Response:
        return web.json_response({"status": "ok", "uptime_seconds": int(time.time() - started_at)})

    app = web.Application()
    app.add_routes([web.get("/", health), web.get("/health", health), *extra_routes])
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", port).start()
    return runner
