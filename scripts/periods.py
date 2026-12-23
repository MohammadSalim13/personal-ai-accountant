#!/usr/bin/env python3
"""Print the dates of this and earlier weeks and months, for the calendar and week start in the config.

    python3 scripts/periods.py               all periods, as JSON
    python3 scripts/periods.py 1405-10-02    one date in both calendars, from either one

Every "end" is the first day after the period, ready for: day >= start AND day < end.
"""
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

CONFIG = Path(__file__).resolve().parent.parent / "config.local.json"
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
PERSIAN_MONTHS = ["Farvardin", "Ordibehesht", "Khordad", "Tir", "Mordad", "Shahrivar",
                  "Mehr", "Aban", "Azar", "Dey", "Bahman", "Esfand"]
DAY = timedelta(days=1)


def to_persian(day):
    """(year, month, day) in the Persian calendar, by its 33-year leap cycle."""
    days = day.toordinal() + 356032
    year = -1595 + 33 * (days // 12053)
    days %= 12053
    year += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        year += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        return year, 1 + days // 31, 1 + days % 31
    return year, 7 + (days - 186) // 30, 1 + (days - 186) % 30


def from_persian(year, month, day):
    new_year = next(d for d in (date(year + 621, 3, 18) + DAY * i for i in range(6)) if to_persian(d) == (year, 1, 1))
    offset = (month - 1) * 31 if month <= 7 else 186 + (month - 7) * 30
    found = new_year + DAY * (offset + day - 1)
    if to_persian(found) != (year, month, day):
        raise ValueError(f"{year}-{month:02}-{day:02} is not a day in the Persian calendar")
    return found


def both(day):
    year, month, number = to_persian(day)
    return {"gregorian": day.isoformat(), "persian": f"{year}-{month:02}-{number:02}", "weekday": WEEKDAYS[day.weekday()]}


def convert(text):
    year, month, day = map(int, text.split("-"))
    return both(from_persian(year, month, day) if year < 1700 else date(year, month, day))


def month_of(day, calendar):
    """(first day, first day after, name) of the month that holds this day."""
    if calendar == "Persian":
        year, month, number = to_persian(day)
        start = day - DAY * (number - 1)
        after = start + DAY * 32
        return start, after - DAY * (to_persian(after)[2] - 1), f"{PERSIAN_MONTHS[month - 1]} {year}"
    start = day.replace(day=1)
    return start, (start + DAY * 32).replace(day=1), f"{start:%B %Y}"


def periods(today, calendar, week_start, months=6):
    week = today - DAY * ((today.weekday() - WEEKDAYS.index(week_start)) % 7)
    result = {"today": both(today), "calendar": calendar, "weeks": [], "months": []}
    for name, start in [("this week", week), ("last week", week - DAY * 7)]:
        result["weeks"].append({"name": name, "start": str(start), "end": str(start + DAY * 7)})
    day = today
    for _ in range(months):
        start, end, name = month_of(day, calendar)
        result["months"].append({"name": name, "start": str(start), "end": str(end), "days": (end - start).days})
        day = start - DAY
    # The same number of days of the month before, to compare an unfinished month fairly.
    current, before = result["months"][0], result["months"][1]
    done = (today - date.fromisoformat(current["start"])).days + 1
    current["days_so_far"] = done
    before["same_days_end"] = min(str(date.fromisoformat(before["start"]) + DAY * done), before["end"])
    return result


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(json.dumps(convert(sys.argv[1])))
    else:
        config = json.loads(CONFIG.read_text(encoding="utf-8"))
        now = datetime.now(ZoneInfo(config["timezone"])).date()
        print(json.dumps(periods(now, config["calendar"], config["week_starts_on"]), indent=1))
