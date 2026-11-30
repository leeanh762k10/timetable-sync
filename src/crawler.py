"""Fetch the school's timetable index and XML export."""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

INDEX_URL = "https://c3tranquoctuan.quangngai.edu.vn/tkb/tran-quoc-tuan/"


@dataclass
class TimetableSource:
    xml_url: str
    effective_date: date


def _get(url: str) -> requests.Response:
    response = requests.get(
        url,
        timeout=30,
        headers={"User-Agent": "Mozilla/5.0 (compatible; timetable-sync/1.0)"},
    )
    response.raise_for_status()
    response.encoding = response.apparent_encoding or response.encoding
    return response


def discover_timetable() -> TimetableSource:
    """Find the subgroup XML linked from the current school timetable page."""
    response = _get(INDEX_URL)
    soup = BeautifulSoup(response.text, "html.parser")

    page_text = soup.get_text(" ", strip=True)
    match = re.search(
        r"ÁP DỤNG NGÀY\s*(\d{1,2})[/-](\d{1,2})[/-](\d{4})",
        page_text,
        flags=re.IGNORECASE,
    )
    if not match:
        raise RuntimeError("Không đọc được ngày áp dụng từ trang TKB.")

    effective_date = date(
        int(match.group(3)), int(match.group(2)), int(match.group(1))
    )

    candidates = []
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"].strip()
        label = anchor.get_text(" ", strip=True).casefold()
        if "subgroups.xml" in href.casefold() or (
            "nhóm con" in label and href.casefold().endswith(".xml")
        ):
            candidates.append(urljoin(response.url, href))

    if not candidates:
        raise RuntimeError("Không tìm thấy liên kết XML Nhóm con trên trang TKB.")

    return TimetableSource(xml_url=candidates[0], effective_date=effective_date)


def download_xml(url: str) -> bytes:
    response = _get(url)
    content = response.content
    if b"<Students_Timetable" not in content and b"<Students_Timetable " not in content:
        raise RuntimeError("File tải về không có gốc Students_Timetable.")
    return content
