"""Run initial crawl + indexing for prototype.

Usage:
python scripts/scrape_and_train.py --seed https://www.grinnell.edu --domain grinnell.edu --max-pages 40
"""

from __future__ import annotations

import argparse

from app.services.retriever import Retriever
from app.services.scraper import SiteScraper


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", nargs="+", required=True)
    parser.add_argument("--domain", nargs="+", required=True)
    parser.add_argument("--max-pages", type=int, default=50)
    args = parser.parse_args()

    scraper = SiteScraper(allowed_domains=args.domain)
    pages = scraper.scrape(seed_urls=args.seed, max_pages=args.max_pages)

    retriever = Retriever()
    indexed = retriever.build_index([{"url": p.url, "title": p.title, "text": p.text} for p in pages])

    print(f"Scraped pages: {len(pages)}")
    print(f"Indexed chunks: {indexed}")
