"""Run with: python3 -m unittest discover scripts"""
import json
import unittest
from datetime import date
from pathlib import Path

from validate import check_call, check_row

CONFIG = json.loads((Path(__file__).parent.parent / "config.example.json").read_text())
CONFIG["notion"]["expenses_source"] = "collection://11111111-2222-3333-4444-555555555555"
CONFIG["notion"]["expenses_database"] = "https://app.notion.com/p/aaaaaaaabbbbccccddddeeeeeeeeeeee"
for number, category in enumerate(CONFIG["categories"]):
    category["url"] = f"https://app.notion.com/p/{number:032x}"
LINK = {c["name"]: [c["url"]] for c in CONFIG["categories"]}
TODAY = date(2026, 3, 15)
GOOD = {"Item": "Lunch", "Amount": 12.5, "Type": "Expense", "Category": LINK["Eating out"], "date:Date:start": "2026-03-15"}


def create(*rows, parent=None):
    parent = parent or {"data_source_id": "11111111-2222-3333-4444-555555555555"}
    return check_call("mcp__x__notion-create-pages", {"parent": parent, "pages": [{"properties": r} for r in rows]}, CONFIG, TODAY)


class ValidateTest(unittest.TestCase):
    def test_good_rows_pass(self):
        self.assertEqual(create(GOOD, {**GOOD, "Item": "ناهار", "Paid with": "Card"}), ([], []))

    def test_bad_values_are_errors(self):
        for change in [
            {"Item": ""}, {"Item": "250"}, {"Amount": None}, {"Amount": "12"}, {"Amount": -5}, {"Amount": 0},
            {"Amount": True}, {"Amount": 0.001}, {"Amount": float("nan")}, {"Type": "expense"}, {"Category": "Eating out"},
            {"Category": LINK["Salary"]}, {"Category": LINK["Fun"] + LINK["Bills"]}, {"Category": []},
            {"Category": ["https://app.notion.com/p/" + "f" * 32]}, {"Paid with": "Gold"}, {"date:Date:start": "2026-03-16"},
            {"date:Date:start": "15/03/2026"}, {"date:Date:start": "2026-02-30"},
            {"date:Date:start": "2026-03-15T10:00"}, {"date:Date:end": "2026-03-15"}, {"Price": 3},
        ]:
            with self.subTest(change):
                self.assertTrue(check_row({**GOOD, **change}, CONFIG, TODAY)[0])

    def test_category_link_spellings(self):
        link = LINK["Fun"][0]
        for value in [[link], json.dumps([link]), [link + "?pvs=204"], ["00000000-0000-0000-0000-000000000007"]]:
            with self.subTest(value):
                self.assertEqual(check_row({**GOOD, "Category": value}, CONFIG, TODAY), ([], []))

    def test_every_required_property_is_needed(self):
        for name in GOOD:
            with self.subTest(name):
                self.assertTrue(check_row({k: v for k, v in GOOD.items() if k != name}, CONFIG, TODAY)[0])

    def test_unusual_values_only_warn(self):
        for change in [{"Amount": 5000}, {"date:Date:start": "2025-03-15"}]:
            errors, warnings = check_row({**GOOD, **change}, CONFIG, TODAY)
            self.assertEqual((errors, len(warnings)), ([], 1))

    def test_large_income_and_refund_ask_too(self):
        for change in [{"Type": "Income", "Category": LINK["Salary"]}, {"Type": "Refund"}]:
            errors, warnings = check_row({**GOOD, **change, "Amount": 5000}, CONFIG, TODAY)
            self.assertEqual((errors, len(warnings)), ([], 1))

    def test_an_amount_in_the_wrong_unit_is_refused(self):
        toman = {**CONFIG, "currency": "Toman", "smallest_amount": 1000}
        self.assertTrue(check_row({**GOOD, "Amount": 120}, toman, TODAY)[0])
        self.assertFalse(check_row({**GOOD, "Amount": 120000}, {**toman, "ask_above": 10 ** 7}, TODAY)[0])

    def test_refund_goes_to_any_category(self):
        for name in ("Shopping", "Salary"):
            self.assertEqual(check_row({**GOOD, "Type": "Refund", "Category": LINK[name]}, CONFIG, TODAY), ([], []))
        self.assertTrue(check_row({**GOOD, "Type": "Refund", "Amount": -5}, CONFIG, TODAY)[0])

    def test_only_a_rough_row_covers_several_days(self):
        week = {**GOOD, "date:Date:start": "2026-03-10", "date:Date:end": "2026-03-15"}
        self.assertEqual(check_row({**week, "Rough": "__YES__"}, CONFIG, TODAY), ([], []))
        self.assertEqual(check_row({**GOOD, "Rough": "__YES__"}, CONFIG, TODAY), ([], []))
        for change in [
            {}, {"Rough": "__NO__"}, {"Rough": True}, {"Rough": "yes"},
            {"Rough": "__YES__", "date:Date:end": "2026-03-16"}, {"Rough": "__YES__", "date:Date:end": "2026-03-10"},
            {"Rough": "__YES__", "date:Date:end": "2026-03-09"}, {"Rough": "__YES__", "date:Date:end": "15 March"},
            {"Rough": "__YES__", "date:Date:start": "2026-03-15T10:00"},
        ]:
            with self.subTest(change):
                self.assertTrue(check_row({**week, **change}, CONFIG, TODAY)[0])

    def test_repeated_row_needs_a_note(self):
        self.assertTrue(create(GOOD, GOOD)[0])
        self.assertFalse(create({**GOOD, "Note": "1 of 2"}, {**GOOD, "Note": "2 of 2"})[0])
        self.assertFalse(create(GOOD, {**GOOD, "Type": "Refund"})[0])  # bought and returned on one day

    def test_every_way_to_name_the_database_is_checked(self):
        bad = {**GOOD, "Amount": -1}
        self.assertTrue(create(bad, parent={"database_id": "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"})[0])
        self.assertTrue(create(bad, parent='{"data_source_id": "collection://11111111-2222-3333-4444-555555555555"}')[0])

    def test_other_pages_are_left_alone(self):
        self.assertEqual(create({"title": "Report"}, parent={"page_id": "99999999222233334444555555555555"}), ([], []))

    def test_update_checks_only_what_changes(self):
        def update(properties):
            return check_call("mcp__x__notion-update-page", {"properties": properties}, CONFIG, TODAY)[0]
        self.assertFalse(update({"Amount": 15}))
        self.assertFalse(update({"title": "Report"}))
        self.assertTrue(update({"Amount": -15}))
        self.assertTrue(update({"Category": None}))
        self.assertFalse(update({"date:Date:end": None, "Rough": "__NO__"}))
        self.assertFalse(update({"date:Date:start": "2026-03-10", "date:Date:end": "2026-03-12", "Rough": "__YES__"}))
        self.assertTrue(update({"date:Date:start": "2026-03-10", "date:Date:end": "2026-03-12"}))
        self.assertTrue(update({"date:Date:end": "2026-03-12", "Rough": "__YES__"}))


if __name__ == "__main__":
    unittest.main()
