"""CyberForge application entry point.

Run locally:  uvicorn app.main:app --host 127.0.0.1 --port 8600
"""
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .config import load_settings
from .content import load_content
from .db import connect, migrate
from .routers import academy, system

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
        app.state.db = conn
        app.state.settings = settings
        app.state.content_counts = counts
        yield
        conn.close()

    app = FastAPI(title="CyberForge", lifespan=lifespan, docs_url="/api/docs")
    app.include_router(system.router, prefix="/api")
    app.include_router(academy.router, prefix="/api")
    if settings.frontend_dir.exists():
        app.mount("/", StaticFiles(directory=settings.frontend_dir, html=True), name="ui")
    return app


app = create_app()
