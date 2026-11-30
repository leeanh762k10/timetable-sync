"""Parser for FET's horizontal timetable export."""
from __future__ import annotations

import re
from datetime import timedelta

from bs4 import BeautifulSoup

from config import CLASS_LABEL, LESSON_TIMES, WEEK_START_DATE


class TimetableParseError(RuntimeError):
    pass


def _cell_content(cell) -> tuple[str, str]:
    lines = [part.strip() for part in cell.stripped_strings if part.strip()]
    if not lines or lines[0] in {"-x-", "---"}:
        return "", ""
    subject = lines[0]
    teacher = lines[1] if len(lines) > 1 else ""
    return subject, teacher


def parse_class_table(soup: BeautifulSoup) -> list[dict]:
    table = soup.find("table", id="table_43")
    if table is None:
        raise TimetableParseError("Không tìm thấy table_43 trong trang TKB.")

    caption = table.find("caption")
    caption_text = caption.get_text(" ", strip=True) if caption else ""
    if CLASS_LABEL not in caption_text:
        raise TimetableParseError(
            f"Caption không khớp lớp {CLASS_LABEL}: {caption_text!r}"
        )

    # FET exports a 6-day grid. Expand rowspan cells so each lesson period
    # becomes its own event, as requested.
    day_names = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7"]
    rows = table.find_all("tr")
    grid: list[list[tuple[str, str] | None]] = [
        [None for _ in range(6)] for _ in range(5)
    ]

    for tr in rows:
        axis = tr.find("th", class_="yAxis")
        if axis is None:
            continue
        match = re.search(r"Tiết\s*(\d+)", axis.get_text(" ", strip=True))
        if not match:
            continue
        period_index = int(match.group(1)) - 1
        if not 0 <= period_index < 5:
            continue

        col = 0
        cells = tr.find_all("td", recursive=False)
        for cell in cells:
            while col < 6 and grid[period_index][col] is not None:
                col += 1
            if col >= 6:
                break

            subject, teacher = _cell_content(cell)
            rowspan = int(cell.get("rowspan", 1))
            colspan = int(cell.get("colspan", 1))
            for row_offset in range(rowspan):
                target_row = period_index + row_offset
                if target_row >= 5:
                    break
                for col_offset in range(colspan):
                    target_col = col + col_offset
                    if target_col < 6:
                        grid[target_row][target_col] = (
                            (subject, teacher) if subject else ("", "")
                        )
            col += colspan

    lessons = []
    for period_index in range(5):
        for day_index, day_name in enumerate(day_names):
            item = grid[period_index][day_index]
            if item is None:
                continue
            subject, teacher = item
            if not subject:
                continue

            weekday = day_index
            times = LESSON_TIMES.get(weekday, [])
            if period_index >= len(times):
                # Monday only has four scheduled lessons.
                continue

            lesson_date = WEEK_START_DATE + timedelta(days=day_index)
            start, end = times[period_index]
            lessons.append({
                "date": lesson_date.isoformat(),
                "day": day_name,
                "period": period_index + 1,
                "subject": subject,
                "teacher": teacher,
                "start": start,
                "end": end,
            })

    if not lessons:
        raise TimetableParseError("Bảng được tìm thấy nhưng không có tiết học nào.")
    return lessons
