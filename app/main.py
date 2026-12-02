"""CyberForge application entry point.

Run locally:  uvicorn app.main:app --host 127.0.0.1 --port 8600
"""
from contextlib import asynccontextmanager
import asyncio
import logging

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles

from .clock import utcnow
from .config import load_settings
from .content import load_content
from .db import connect, migrate
from .engine import rewards
from .routers import academy, engine, profile, progress, system

log = logging.getLogger("cyberforge")


def create_app(settings=None) -> FastAPI:
    settings = settings or load_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        conn = connect(settings.db_path)
        applied = migrate(conn)
        if applied:
            log.info("applied migrations %s", applied)
        counts = load_content(conn, settings.content_dir)
        log.info("content loaded: %s", counts)
        with conn:  # award anything earned but not yet recorded (also backfills old progress)
            synced = rewards.sync(conn, app.state.now(), settings.local_tz)
        if synced["xp_gained"]:
            log.info("backfilled %s XP, %d achievements", synced["xp_gained"], len(synced["achievements"]))
        app.state.db = conn
        app.state.settings = settings
        app.state.content_counts = counts
        yield
        conn.close()

    app = FastAPI(title="CyberForge", lifespan=lifespan, docs_url="/api/docs")
    app.state.now = utcnow  # tests replace this to time-travel

    # One shared sqlite3 connection, but sync endpoints run in a thread pool: parallel
    # requests would interleave cursors and transactions. One learner -> just serialise /api.
    db_lock = asyncio.Lock()

    @app.middleware("http")
    async def one_db_user_at_a_time(request: Request, call_next):
        if not request.url.path.startswith("/api"):
            return await call_next(request)
        async with db_lock:
            return await call_next(request)

    for r in (system, academy, progress, engine, profile):
        app.include_router(r.router, prefix="/api")
    if settings.frontend_dir.exists():
        app.mount("/", StaticFiles(directory=settings.frontend_dir, html=True), name="ui")
    return app


app = create_app()
