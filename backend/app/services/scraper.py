from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


@dataclass
class ScrapedPage:
    url: str
    title: str
    text: str
    links: list[str]


class SiteScraper:
    def __init__(self, allowed_domains: list[str], timeout_seconds: int = 12) -> None:
        self.allowed_domains = {d.lower() for d in allowed_domains}
        self.timeout_seconds = timeout_seconds

    def scrape(self, seed_urls: list[str], max_pages: int = 50) -> list[ScrapedPage]:
        queue = deque(seed_urls)
        visited: set[str] = set()
        pages: list[ScrapedPage] = []

        while queue and len(pages) < max_pages:
            url = queue.popleft()
            normalized = self._normalize(url)
            if not normalized or normalized in visited:
                continue
            visited.add(normalized)
            if not self._is_allowed(normalized):
                continue

            page = self._fetch_page(normalized)
            if not page:
                continue

            pages.append(page)
            for link in page.links:
                if link not in visited:
                    queue.append(link)

        return pages

    def _fetch_page(self, url: str) -> ScrapedPage | None:
        try:
            response = requests.get(url, timeout=self.timeout_seconds)
            response.raise_for_status()
        except requests.RequestException:
            return None

        soup = BeautifulSoup(response.text, "html.parser")
        links = self._extract_links(url, soup)

        for tag in soup(["script", "style", "noscript", "svg"]):
            tag.extract()

        title = soup.title.string.strip() if soup.title and soup.title.string else url
        text = " ".join(soup.stripped_strings)
        if len(text) < 120:
            return None

        return ScrapedPage(url=url, title=title, text=text, links=links)

    def _extract_links(self, base_url: str, soup: BeautifulSoup) -> list[str]:
        links: list[str] = []
        for anchor in soup.find_all("a", href=True):
            href = anchor["href"].strip()
            if href.startswith(("mailto:", "tel:", "javascript:")):
                continue
            absolute = self._normalize(urljoin(base_url, href))
            if absolute and self._is_allowed(absolute):
                links.append(absolute)
        return links

    def _normalize(self, url: str) -> str | None:
        parsed = urlparse(url)
        if not parsed.scheme:
            parsed = urlparse(f"https://{url}")
        if parsed.scheme not in {"http", "https"}:
            return None
        return parsed._replace(fragment="", query="").geturl().rstrip("/")

    def _is_allowed(self, url: str) -> bool:
        domain = urlparse(url).netloc.lower()
        return any(domain == d or domain.endswith(f".{d}") for d in self.allowed_domains)
