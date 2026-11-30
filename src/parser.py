"""FET timetable parser.

The exact DOM structure is being verified against the school's live export.
This module intentionally fails closed rather than guessing cell positions.
"""
from __future__ import annotations

from bs4 import BeautifulSoup


class TimetableParseError(RuntimeError):
    pass


def parse_class_table(soup: BeautifulSoup, class_labels: set[str]) -> list[dict]:
    candidates = []
    for table in soup.find_all("table"):
        text = " ".join(table.stripped_strings)
        if any(label.casefold() in text.casefold() for label in class_labels):
            candidates.append(table)

    if not candidates:
        raise TimetableParseError(
            "Không tìm thấy bảng của lớp 11B04/11B4 trong HTML."
        )

    raise TimetableParseError(
        "Đã tìm thấy bảng ứng viên nhưng cấu trúc hàng/cột chưa được xác nhận. "
        "Tạm dừng để tránh tạo lịch sai."
    )
