#!/usr/bin/env python3
"""Print the dates of this and earlier weeks and months, for the calendar and week start in the config.

    python3 scripts/periods.py               all periods, as JSON
    python3 scripts/periods.py 1405-10-02    one date in both calendars, from either one
    python3 scripts/periods.py months        when each Persian month starts, this year and next
    python3 scripts/periods.py gaps 2026-11-22 2026-11-23 2026-11-25/2026-11-30
                                             days without entries. First the day to look from, then every
                                             day with an entry. A rough entry can cover several: first/last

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


def persian_months(today):
    """A list for the Notion page, where no script can convert a date."""
    this_year = to_persian(today)[0]
    return "\n".join(f"- {name} {year}: starts {from_persian(year, number, 1)}"
                     for year in (this_year, this_year + 1) for number, name in enumerate(PERSIAN_MONTHS, 1))


def gaps(since, covered, found):
    """Three or more full days in a row without entries, and which of the periods each one touches.

    found is the result of periods(). The dashboard uses the same rule: today counts only once it is over.
    """
    today, full = date.fromisoformat(found["today"]["gregorian"]), set()
    for text in covered:
        first, _, last = text.partition("/")
        first, last = date.fromisoformat(first), date.fromisoformat(last or first)
        full.update(first + DAY * i for i in range((last - first).days + 1))
    before = found["months"][1]
    spans = found["weeks"] + found["months"] + [
        {"name": f"{before['name']}, same days", "start": before["start"], "end": before["same_days_end"]}]
    result, day = [], date.fromisoformat(since)
    while day < today:
        after = day
        while after < today and after not in full:
            after += DAY
        if (after - day).days >= 3:
            result.append({"first": str(day), "last": str(after - DAY), "days": (after - day).days,
                           "touches": [s["name"] for s in spans if s["start"] < str(after) and s["end"] > str(day)]})
        day = after + DAY
    return result


def main(args):
    if args and args[0] not in ("months", "gaps"):
        return json.dumps(convert(args[0]))
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    now = datetime.now(ZoneInfo(config["timezone"])).date()
    if args and args[0] == "months":
        return persian_months(now)
    found = periods(now, config["calendar"], config["week_starts_on"])
    return json.dumps(gaps(args[1], args[2:], found) if args else found, indent=1)


if __name__ == "__main__":
    print(main(sys.argv[1:]))
