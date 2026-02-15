from __future__ import annotations

import asyncio
import time
from typing import Any

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

_SESSION: requests.Session | None = None


def _get_session(user_agent: str) -> requests.Session:
    global _SESSION
    if _SESSION is None:
        s = requests.Session()
        s.headers.update({"User-Agent": user_agent})
        _SESSION = s
    return _SESSION


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=6))
def fetch_json_requests(
    url: str,
    params: dict[str, Any] | None,
    user_agent: str,
    timeout_seconds: int,
) -> dict:
    session = _get_session(user_agent)

    session.headers.setdefault("Accept", "application/json,text/plain,*/*")
    session.headers.setdefault("Accept-Language", "en-US,en;q=0.9")
    session.headers.setdefault("Connection", "keep-alive")
    session.headers.setdefault("DNT", "1")

    r = session.get(url, params=params, timeout=timeout_seconds)
    r.raise_for_status()
    return r.json()


def polite_delay(seconds: float) -> None:
    if seconds and seconds > 0:
        time.sleep(seconds)


async def polite_delay_async(seconds: float) -> None:
    if seconds and seconds > 0:
        await asyncio.sleep(seconds)
