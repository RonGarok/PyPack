"""Small, resilient client for the public PyPI website."""
from __future__ import annotations

from html.parser import HTMLParser
from urllib.parse import quote_plus

import requests

PYPI_ROOT = "https://pypi.org"
TIMEOUT = (4, 12)
HEADERS = {"User-Agent": "PyPack/2.1 (+https://github.com/RonGarok/PyPack)"}


class _SearchParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.names: list[str] = []
        self._inside_name = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        classes = attributes.get("class", "") or ""
        if tag == "h3" and "package-snippet__name" in classes.split():
            self._inside_name = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "h3":
            self._inside_name = False

    def handle_data(self, data: str) -> None:
        if self._inside_name:
            name = data.strip()
            if name and name not in self.names:
                self.names.append(name)


def search_pypi(query: str, limit: int = 30) -> list[str]:
    """Search PyPI's HTML results page; never download the entire package index."""
    query = query.strip()
    if not query:
        return []
    if limit < 1:
        return []

    url = f"{PYPI_ROOT}/search/?q={quote_plus(query)}"
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        response.raise_for_status()
    except requests.RequestException:
        return []

    parser = _SearchParser()
    parser.feed(response.text)
    return parser.names[:limit]


def get_package_info(name: str) -> dict[str, str | None] | None:
    """Return normalized package metadata, or None when unavailable."""
    normalized = name.strip()
    if not normalized:
        return None

    url = f"{PYPI_ROOT}/pypi/{quote_plus(normalized)}/json"
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        if response.status_code == 404:
            return None
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError):
        return None

    info = data.get("info", {})
    if not isinstance(info, dict):
        return None
    project_urls = info.get("project_urls") or {}
    homepage = info.get("home_page") or (
        next(iter(project_urls.values()), None) if isinstance(project_urls, dict) else None
    )
    return {
        "name": info.get("name"),
        "summary": info.get("summary"),
        "home_page": homepage,
        "author": info.get("author") or info.get("author_email"),
        "version": info.get("version"),
        "license": info.get("license"),
    }
