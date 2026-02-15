# Archive.org Video Metadata Extractor

A production-ready CLI tool that extracts video page URLs, thumbnails, titles and descriptions from archive.org using the official JSON API.

## Features

- Stable JSON-based search (no fragile HTML scraping)
- Async concurrency
- Retry strategy (tenacity)
- Clean modular architecture
- Config-driven behavior
- CSV input/output
- Ready for automation / Upwork deployment

## Tech Stack

- Python 3.10+
- requests
- pandas
- tenacity
- asyncio

## Installation

```bash
git clone https://github.com/YOURNAME/archive-video-extractor.git
cd archive-video-extractor
pip install -r requirements.txt
