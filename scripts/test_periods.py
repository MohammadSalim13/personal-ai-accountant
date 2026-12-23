"""Run with: python3 -m unittest discover scripts"""
import unittest
from datetime import date, timedelta

from periods import convert, from_persian, gaps, month_of, periods, persian_months, to_persian


class PeriodsTest(unittest.TestCase):
    def test_known_days(self):
        for day, persian in [
            (date(1979, 2, 11), (1357, 11, 22)), (date(2000, 1, 1), (1378, 10, 11)),
            (date(2021, 3, 20), (1399, 12, 30)), (date(2025, 3, 21), (1404, 1, 1)), (date(2026, 12, 22), (1405, 10, 1)),
        ]:
            self.assertEqual(to_persian(day), persian)

    def test_every_day_converts_back(self):
        day = date(2015, 1, 1)
        while day < date(2045, 1, 1):
            self.assertEqual(from_persian(*to_persian(day)), day)
            day += timedelta(days=1)

    def test_convert_takes_either_calendar(self):
        self.assertEqual(convert("1405-10-02"), convert("2026-12-23"))
        with self.assertRaises(ValueError):
            convert("1405-12-30")  # 1405 is not a leap year

    def test_months(self):
        self.assertEqual(month_of(date(2026, 12, 23), "Persian"), (date(2026, 12, 22), date(2027, 1, 21), "Dey 1405"))
        self.assertEqual(month_of(date(2026, 12, 23), "Gregorian"), (date(2026, 12, 1), date(2027, 1, 1), "December 2026"))

    def test_week_starts_on_the_chosen_day(self):
        for name, start in [("Saturday", "2026-12-19"), ("Monday", "2026-12-21"), ("Wednesday", "2026-12-23")]:
            self.assertEqual(periods(date(2026, 12, 23), "Persian", name)["weeks"][0]["start"], start)

    def test_months_join_up_and_same_days_stay_inside_the_month(self):
        for calendar in ("Persian", "Gregorian"):
            result = periods(date(2026, 3, 31), calendar, "Saturday")["months"]
            for newer, older in zip(result, result[1:]):
                self.assertEqual(older["end"], newer["start"])
            self.assertLessEqual(result[1]["same_days_end"], result[1]["end"])

    def test_persian_months_of_this_year_and_next(self):
        lines = persian_months(date(2026, 12, 23)).splitlines()
        self.assertEqual(len(lines), 24)
        self.assertEqual(lines[8:10], ["- Azar 1405: starts 2026-11-22", "- Dey 1405: starts 2026-12-22"])
        self.assertEqual(lines[12], "- Farvardin 1406: starts 2027-03-21")

    def test_gaps(self):
        def find(since, *covered):
            return gaps(since, covered, periods(date(2026, 12, 23), "Persian", "Saturday"))
        # Two empty days are normal, and today is not over yet.
        self.assertEqual(find("2026-12-17", "2026-12-17", "2026-12-20"), [])
        self.assertEqual(find("2026-12-23"), [])
        # The five days before today, across the start of Dey.
        gap, = find("2026-12-17", "2026-12-17")
        self.assertEqual((gap["first"], gap["last"], gap["days"]), ("2026-12-18", "2026-12-22", 5))
        self.assertEqual(gap["touches"], ["this week", "last week", "Dey 1405", "Azar 1405"])
        # An entry today does not close the days before it. A rough entry closes the days it covers.
        self.assertEqual(len(find("2026-12-17", "2026-12-17", "2026-12-23")), 1)
        self.assertEqual(find("2026-12-17", "2026-12-17", "2026-12-18/2026-12-22"), [])
        # Days before the first entry follow the same rule.
        gap, = find("2026-11-22", "2026-12-20")
        self.assertEqual(gap["days"], 28)
        self.assertIn("Azar 1405, same days", gap["touches"])


if __name__ == "__main__":
    unittest.main()
