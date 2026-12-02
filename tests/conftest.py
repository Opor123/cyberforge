from datetime import timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app

FIXTURES = Path(__file__).parent / "fixtures" / "content"


@pytest.fixture
def settings(tmp_path):
    return Settings(
        data_dir=tmp_path / "data",
        content_dir=FIXTURES,
        frontend_dir=tmp_path / "no-frontend",
        ollama_url="http://127.0.0.1:9",  # nothing listens here
        tz=timezone(timedelta(hours=7)),  # fixed day boundary for streak tests
        default_model="test-model",
    )


@pytest.fixture
def client(settings):
    with TestClient(create_app(settings)) as c:
        yield c
