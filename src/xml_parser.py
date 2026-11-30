"""Parse FET subgroup XML exports into lesson records."""
from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import date, timedelta

from config import CLASS_LABEL, LESSON_TIMES

DAY_INDEX = {
    "Thứ 2": 0,
    "Thứ 3": 1,
    "Thứ 4": 2,
    "Thứ 5": 3,
    "Thứ 6": 4,
    "Thứ 7": 5,
}


class TimetableParseError(RuntimeError):
    pass


def parse_subgroup_xml(
    xml_content: bytes | str, week_start: date
) -> list[dict]:
    try:
        root = ET.fromstring(xml_content)
    except ET.ParseError as exc:
        raise TimetableParseError(f"XML không hợp lệ: {exc}") from exc

    subgroup = next(
        (
            node for node in root.findall(".//Subgroup")
            if node.attrib.get("name", "").split()[0:1] == [CLASS_LABEL]
        ),
        None,
    )
    if subgroup is None:
        raise TimetableParseError(
            f"Không tìm thấy Subgroup cho lớp {CLASS_LABEL}."
        )

    lessons: list[dict] = []
    for day in subgroup.findall("Day"):
        day_name = day.attrib.get("name", "").strip()
        if day_name not in DAY_INDEX:
            continue
        day_index = DAY_INDEX[day_name]
        lesson_date = week_start + timedelta(days=day_index)

        for hour in day.findall("Hour"):
            hour_name = hour.attrib.get("name", "").strip()
            try:
                period = int(hour_name.replace("Tiết", "").strip())
            except ValueError:
                continue

            times = LESSON_TIMES.get(day_index, [])
            if period < 1 or period > len(times):
                continue

            subject_node = hour.find("Subject")
            teacher_node = hour.find("Teacher")
            subject = (subject_node.attrib.get("name", "").strip()
                       if subject_node is not None else "")
            teacher = (teacher_node.attrib.get("name", "").strip()
                       if teacher_node is not None else "")
            if not subject:
                continue

            start, end = times[period - 1]
            lessons.append({
                "date": lesson_date.isoformat(),
                "day": day_name,
                "period": period,
                "subject": subject,
                "teacher": teacher,
                "start": start,
                "end": end,
            })

    if not lessons:
        raise TimetableParseError(
            f"Đã tìm thấy {CLASS_LABEL} nhưng không có tiết học hợp lệ."
        )
    return lessons
