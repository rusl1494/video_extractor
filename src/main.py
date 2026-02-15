from __future__ import annotations

import argparse
import asyncio
import logging

from config import AppConfig
from fetch import fetch_json_requests, polite_delay_async
from io_csv import read_queries, write_results
from normalize import normalize_query
from parse import (
    pick_best_identifier,
    build_advancedsearch_params,
    build_details_url,
    build_metadata_url,
    build_thumbnail_url,
    extract_fields_from_metadata,
)

ARCHIVE_ADVANCEDSEARCH = "https://archive.org/advancedsearch.php"


async def process_one(query: str, cfg: AppConfig, sem: asyncio.Semaphore) -> dict:
    async with sem:
        q = normalize_query(query)

        try:
            # 1) find best identifier via advancedsearch JSON
            params = build_advancedsearch_params(
                query=q,
                media_types=cfg.media_types,
                rows=cfg.search_rows,
                sort=cfg.search_sort,
            )
            search_data = await asyncio.to_thread(
                fetch_json_requests,
                ARCHIVE_ADVANCEDSEARCH,
                params,
                cfg.user_agent,
                cfg.timeout_seconds,
            )

            identifier = pick_best_identifier(search_data)
            if not identifier:
                logging.info("Not found: %r", q)
                return {
                    "query_id": q,
                    "video_page_url": None,
                    "thumbnail_url": None,
                    "title": None,
                    "extra_info": None,
                    "status": "not_found",
                    "error": None,
                }

            await polite_delay_async(cfg.delay_seconds)

            # 2) fetch metadata JSON for fields
            metadata_url = build_metadata_url(identifier)
            meta_data = await asyncio.to_thread(
                fetch_json_requests,
                metadata_url,
                None,
                cfg.user_agent,
                cfg.timeout_seconds,
            )

            fields = extract_fields_from_metadata(meta_data)

            return {
                "query_id": q,
                "video_page_url": build_details_url(identifier),
                "thumbnail_url": build_thumbnail_url(identifier),
                "title": fields.get("title"),
                "extra_info": fields.get("description"),
                "status": "ok",
                "error": None,
            }

        except Exception as e:
            logging.exception("Error for query=%r", q)
            return {
                "query_id": q,
                "video_page_url": None,
                "thumbnail_url": None,
                "title": None,
                "extra_info": None,
                "status": "error",
                "error": str(e),
            }


async def run_async(cfg: AppConfig, input_csv: str, output_csv: str, concurrency: int) -> None:
    queries = read_queries(input_csv)
    sem = asyncio.Semaphore(concurrency)
    results = await asyncio.gather(*[process_one(q, cfg, sem) for q in queries])
    write_results(output_csv, results)


def main() -> None:
    p = argparse.ArgumentParser(description="Archive.org video metadata extractor (stable JSON-based).")
    p.add_argument("--config", required=True)
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--concurrency", type=int, default=5)

    args = p.parse_args()
    cfg = AppConfig.from_json(args.config)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    asyncio.run(run_async(cfg, args.input, args.output, args.concurrency))


if __name__ == "__main__":
    main()
