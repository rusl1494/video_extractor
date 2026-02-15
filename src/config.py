from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AppConfig:
    user_agent: str
    timeout_seconds: int
    delay_seconds: float

    # search behavior
    media_types: list[str]
    search_rows: int
    search_sort: str  # e.g. "downloads desc"

    @staticmethod
    def from_json(path: str) -> "AppConfig":
        data = json.loads(Path(path).read_text(encoding="utf-8"))

        media_types = data.get("media_types", ["movies", "video"])
        if isinstance(media_types, str):
            media_types = [media_types]

        return AppConfig(
            user_agent=data.get("user_agent", "Mozilla/5.0"),
            timeout_seconds=int(data.get("timeout_seconds", 25)),
            delay_seconds=float(data.get("delay_seconds", 1.0)),
            media_types=list(media_types),
            search_rows=int(data.get("search_rows", 25)),
            search_sort=str(data.get("search_sort", "downloads desc")),
        )
