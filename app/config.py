"""Runtime configuration. Everything is overridable with CF_* environment variables."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone, tzinfo
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    data_dir: Path
    content_dir: Path
    frontend_dir: Path
    ollama_url: str
    default_model: str
    tz: tzinfo | None = None  # where a "day" starts for streaks; None = server local time

    @property
    def local_tz(self) -> tzinfo:
        return self.tz or datetime.now().astimezone().tzinfo

    @property
    def db_path(self) -> Path:
        return self.data_dir / "cyberforge.db"


def load_settings() -> Settings:
    return Settings(
        data_dir=Path(os.environ.get("CF_DATA_DIR", ROOT / "data")),
        content_dir=Path(os.environ.get("CF_CONTENT_DIR", ROOT / "content")),
        frontend_dir=Path(os.environ.get("CF_FRONTEND_DIR", ROOT / "frontend")),
        ollama_url=os.environ.get("CF_OLLAMA_URL", "http://127.0.0.1:11434"),
        default_model=os.environ.get("CF_MODEL", "qwen3.5:4b"),
        tz=_offset(os.environ.get("CF_UTC_OFFSET")),
    )


def _offset(hours: str | None) -> tzinfo | None:
    """CF_UTC_OFFSET=7 pins the day boundary to UTC+7; unset uses server local time."""
    return timezone(timedelta(hours=float(hours))) if hours else None
