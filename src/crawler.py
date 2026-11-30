from __future__ import annotations

import requests
from bs4 import BeautifulSoup


def fetch_html(url: str) -> BeautifulSoup:
    response = requests.get(
        url,
        timeout=30,
        headers={"User-Agent": "timetable-sync/0.1"},
    )
    response.raise_for_status()
    response.encoding = response.apparent_encoding or response.encoding
    return BeautifulSoup(response.text, "html.parser")
