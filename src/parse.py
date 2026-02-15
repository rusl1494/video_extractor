from __future__ import annotations

from typing import Any, Optional
from urllib.parse import quote_plus

ARCHIVE_DETAILS = "https://archive.org/details/{identifier}"
ARCHIVE_METADATA = "https://archive.org/metadata/{identifier}"
ARCHIVE_THUMB = "https://archive.org/services/img/{identifier}"


def build_details_url(identifier: str) -> str:
    return ARCHIVE_DETAILS.format(identifier=identifier)


def build_metadata_url(identifier: str) -> str:
    return ARCHIVE_METADATA.format(identifier=identifier)


def build_thumbnail_url(identifier: str) -> str:
    return ARCHIVE_THUMB.format(identifier=identifier)


def _as_str(x: Any) -> Optional[str]:
    if x is None:
        return None
    if isinstance(x, (list, tuple)):
        x = x[0] if x else None
    if x is None:
        return None
    s = str(x).strip()
    return s or None


def build_advancedsearch_params(query: str, media_types: list[str], rows: int, sort: str) -> dict[str, Any]:
    """
    Use Archive.org advancedsearch.php JSON output.
    We bias towards titles matching the query and restrict mediatype to video-like.
    """
    # Query strategy:
    # 1) title:(query) AND mediatype:(movies OR video)
    # (Archive search syntax uses Lucene-like query)
    mt = " OR ".join(media_types)
    q = f'title:("{query}") AND mediatype:({mt})'

    return {
        "q": q,
        "fl[]": ["identifier", "title", "mediatype", "downloads"],
        "rows": int(rows),
        "page": 1,
        "sort[]": sort,
        "output": "json",
    }


def pick_best_identifier(search_json: dict) -> Optional[str]:
    """
    search_json structure:
      { "response": { "docs": [ {identifier:..., ...}, ... ] } }
    We assume already sorted by downloads desc; take first with identifier.
    """
    try:
        docs = search_json.get("response", {}).get("docs", [])
        for d in docs:
            ident = _as_str(d.get("identifier"))
            if ident:
                return ident
        return None
    except Exception:
        return None


def extract_fields_from_metadata(meta_json: dict) -> dict[str, Optional[str]]:
    """
    meta_json structure:
      { "metadata": {...}, ... }
    title: metadata.title
    description: metadata.description
    """
    md = meta_json.get("metadata", {}) if isinstance(meta_json, dict) else {}
    title = _as_str(md.get("title"))
    desc = md.get("description")
    # description can be list/str/html
    description = _as_str(desc)

    # Some items put description under other keys; fallback lightly
    if not description:
        description = _as_str(md.get("summary")) or _as_str(md.get("notes"))

    return {"title": title, "description": description}
