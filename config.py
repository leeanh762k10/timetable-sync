"""Configuration for the timetable synchronization project."""
from zoneinfo import ZoneInfo

TIMEZONE = ZoneInfo("Asia/Ho_Chi_Minh")

# Week 13 source is used only for initial parser validation.
# Automatic discovery of the newest timetable page is a later milestone.
SOURCE_URL = (
    "https://c3tranquoctuan.quangngai.edu.vn/tkb/tran-quoc-tuan/"
    "ban%20goc%20Sang%202026_tuan%2013%20gui_groups_days_horizontal.html"
)

CLASS_LABELS = {"11B04", "11B4"}

# Python weekday: Monday=0 ... Saturday=5
LESSON_TIMES = {
    0: [("07:15", "08:00"), ("08:05", "08:50"),
        ("08:55", "09:40"), ("09:45", "10:30")],
    1: [("06:45", "07:30"), ("07:45", "08:30"),
        ("08:40", "09:25"), ("09:30", "10:15"),
        ("10:20", "11:05")],
    2: [("06:45", "07:30"), ("07:45", "08:30"),
        ("08:40", "09:25"), ("09:30", "10:15"),
        ("10:20", "11:05")],
    3: [("06:45", "07:30"), ("07:45", "08:30"),
        ("08:40", "09:25"), ("09:30", "10:15"),
        ("10:20", "11:05")],
    4: [("06:45", "07:30"), ("07:45", "08:30"),
        ("08:40", "09:25"), ("09:30", "10:15"),
        ("10:20", "11:05")],
    5: [("06:45", "07:30"), ("07:45", "08:30"),
        ("08:40", "09:25"), ("09:30", "10:15"),
        ("10:20", "11:05")],
}

OUTPUT_FILE = "public/timetable.ics"
