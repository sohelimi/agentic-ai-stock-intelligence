from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _load_dotenv() -> None:
    env_path = Path(__file__).resolve().parents[2] / ".env"
    if not env_path.exists():
        return

    for line in env_path.read_text().splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_dotenv()


@dataclass(frozen=True)
class Settings:
    app_mode: str
    gemini_api_key: str
    gemini_model: str
    allowed_origins: list[str]

    @property
    def gemini_enabled(self) -> bool:
        return self.app_mode == "gemini" and bool(self.gemini_api_key)


def get_settings() -> Settings:
    allowed_origins = [
        origin.strip()
        for origin in os.getenv(
            "ALLOWED_ORIGINS",
            "http://127.0.0.1:5500,http://localhost:5500,https://markets.deltatechus.com",
        ).split(",")
        if origin.strip()
    ]

    return Settings(
        app_mode=os.getenv("APP_MODE", "demo").strip().lower(),
        gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip(),
        allowed_origins=allowed_origins or ["*"],
    )

