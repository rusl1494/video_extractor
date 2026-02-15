from __future__ import annotations

import os
from pathlib import Path

import pandas as pd


def read_queries(csv_path: str) -> list[str]:
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Input file not found: {csv_path}")
    if os.path.getsize(csv_path) == 0:
        raise ValueError(f"Input file is empty: {csv_path}")

    # Accept:
    # - 1 column without header
    # - or with header (query_id)
    df = pd.read_csv(csv_path, dtype=str, engine="python")

    if df.empty:
        raise ValueError(f"No data found in CSV: {csv_path}")

    # If user provides a single column w/out header, pandas will name it something;
    # if has header, try common names.
    col = None
    for candidate in ["query_id", "query", "q"]:
        if candidate in df.columns:
            col = candidate
            break
    if col is None:
        # fallback: first column
        col = df.columns[0]

    queries = df[col].dropna().astype(str).str.strip().tolist()
    queries = [q for q in queries if q]

    if not queries:
        raise ValueError(f"No valid queries in column '{col}' of: {csv_path}")

    return queries


def write_results(csv_path: str, rows: list[dict]) -> None:
    if rows is None:
        raise ValueError("Rows is None")

    df = pd.DataFrame(rows, columns=[
        "query_id",
        "video_page_url",
        "thumbnail_url",
        "title",
        "extra_info",
        "status",
        "error",
    ])

    Path(csv_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(csv_path, index=False)
