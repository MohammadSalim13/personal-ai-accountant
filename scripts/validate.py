#!/usr/bin/env python3
"""PreToolUse hook: stops bad rows before they reach the Notion Expenses database.

Reads the tool call from stdin. A broken row is denied with the reason, an unusual
one is put to the user, and anything that is not an Expenses write passes untouched.
"""
import json
import math
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

CONFIG = Path(__file__).resolve().parent.parent / "config.local.json"
REQUIRED = ["Item", "Amount", "Type", "Category", "date:Date:start"]
OPTIONAL = ["Paid with", "Note", "Rough", "date:Date:end", "date:Date:is_datetime", "Person", "Wallet", "Tag"]
LINKS = {"Person": "people", "Wallet": "wallets", "Tag": "tags"}  # property: the list in the config with the pages it may link to


def notion_id(value):
    """The 32 hex digits of a Notion link or id, so its different spellings compare equal."""
    match = re.search(r"[0-9a-f]{32}", str(value or "").lower().replace("-", ""))
    return match.group() if match else None


def as_json(value):
    return json.loads(value) if isinstance(value, str) else value


def links(value):
    """The page links in a relation value, which can arrive as a list or as JSON text."""
    if isinstance(value, str):
        value = json.loads(value) if value.startswith("[") else [value]
    return value if isinstance(value, list) else [value]


def is_loan(row, config):
    """Whether the row is in the category that holds what friends and customers owe."""
    linked = {notion_id(link) for link in links(row.get("Category"))}
    return any(c.get("loans") and notion_id(c["url"]) in linked for c in config["categories"])


def check_row(row, config, today, partial=False):
    """Return (errors, warnings). partial is an update, which holds only the changed properties."""
    errors, warnings = [], []
    for name in REQUIRED:
        if (name in row or not partial) and row.get(name) in (None, "", [], "[]"):
            errors.append(f"{name} is missing")
    if not partial:
        errors += [f"unknown property {name!r}" for name in row if name not in REQUIRED + OPTIONAL]

    item = row.get("Item")
    if item and not re.search(r"[^\W\d_]", str(item)):
        errors.append(f"Item {item!r} has no words in it")

    amount = row.get("Amount")
    if amount not in (None, ""):
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or not math.isfinite(amount):
            errors.append(f"Amount {amount!r} must be a number, not text")
        elif amount <= 0:
            errors.append(f"Amount {amount} must be positive; use Type for income, expense or refund")
        elif amount < config["smallest_amount"]:
            errors.append(f"Amount {amount} is below {config['smallest_amount']} {config['currency']}: check the unit")
        elif amount > config["ask_above"]:
            warnings.append(f"{amount:,} {config['currency']} is a large amount")

    for name, allowed in [("Type", ["Expense", "Income", "Refund"]), ("Paid with", config["paid_with"]), ("Rough", ["__YES__", "__NO__"])]:
        if row.get(name) and row[name] not in allowed:
            errors.append(f"{name} {row[name]!r} is not one of: {', '.join(allowed)}")

    if row.get("Category"):
        linked = links(row["Category"])
        known = {notion_id(c["url"]): c for c in config["categories"]}
        if len(linked) != 1 or notion_id(linked[0]) not in known:
            names = ", ".join(c["name"] for c in config["categories"])
            errors.append(f"Category must be a list with one link from the Categories table ({names}). "
                          "If the category is new, bring config.local.json up to date first")
        elif row.get("Type") == "Expense" and known[notion_id(linked[0])].get("income_only"):
            errors.append(f"Category {known[notion_id(linked[0])]['name']} is only for Income or a Refund to a customer")

    for name, table in LINKS.items():
        if row.get(name) in (None, "", [], "[]"):
            continue
        linked, known = links(row[name]), {notion_id(entry["url"]) for entry in config.get(table) or []}
        if len(linked) != 1 or notion_id(linked[0]) not in known:
            errors.append(f"{name} must be a list with one link from {table!r} in config.local.json. If it is new, add it there first")
        elif name == "Person" and row.get("Category") and not is_loan(row, config):
            errors.append("Person belongs only in the category for loans. The user's own share of a bill has none")

    day, last = row.get("date:Date:start"), row.get("date:Date:end")
    for text in filter(None, (day, last)):
        try:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(text)):
                raise ValueError
            parsed = date.fromisoformat(text)
        except ValueError:
            errors.append(f"Date {text!r} must be a real day written YYYY-MM-DD")
        else:
            if parsed > today:
                errors.append(f"Date {text} is in the future; today is {today}")
            elif text == day and parsed < today - timedelta(days=config["confirm_older_than_days"]):
                warnings.append(f"{day} is a long time ago")
    if last and row.get("Rough") != "__YES__":
        errors.append("Date must be one day, not a range, unless the row is Rough")
    elif last and (not day or str(last) <= str(day)):
        errors.append(f"A range needs a start before its end, not {day} to {last}")
    return errors, warnings


def check_splits(rows, config):
    """The rows of one shared bill, marked "Split 920,000" in Note, must add up to it."""
    errors, bills = [], {}
    for row in rows:
        note, amount = re.match(r"\s*split\s+(\d[\d,]*(?:\.\d+)?)", str(row.get("Note") or ""), re.I), row.get("Amount")
        if not note or row.get("Type") != "Expense" or not isinstance(amount, (int, float)):
            continue
        bill = float(note[1].replace(",", ""))
        # Two equal bills on one day stay apart, because a bill is closed as soon as it is reached.
        parts = bills.setdefault((note[1], row.get("date:Date:start")), [])
        parts.append(row)
        total = round(sum(part["Amount"] for part in parts), 2)
        if len({notion_id(part.get("Tag")) for part in parts}) > 1:
            errors.append(f"The rows of the split of {note[1]} must have the same Tag")
        if total == bill:
            parts.clear()
        elif total > bill:
            errors.append(f"The rows of the split of {note[1]} add up to {total:,}. Keep the rows of one bill together")
            parts.clear()
    for (bill, _), parts in bills.items():
        # Without the user's own share here, the other rows can be saved already, so less is fine.
        if not all(is_loan(part, config) for part in parts):
            total = round(sum(part["Amount"] for part in parts), 2)
            errors.append(f"The rows of the split of {bill} add up to {total:,}. Save all its rows in one call. If someone else paid the bill, leave \"Split\" out of Note")
    return errors


def check_call(tool, args, config, today):
    """Return (errors, warnings) for a whole tool call."""
    if tool.endswith("update-page"):
        row = as_json(args.get("properties")) or {}
        if not set(row) & set(REQUIRED + OPTIONAL):
            return [], []
        return check_row(row, config, today, partial=True)

    parent = as_json(args.get("parent")) if str(args.get("parent", "")).startswith("{") else args.get("parent")
    targets = {notion_id(v) for v in parent.values()} if isinstance(parent, dict) else set()
    ours = {notion_id(config["notion"][key]) for key in ("expenses_source", "expenses_database")}
    if not (targets & ours) - {None}:
        return [], []

    rows = [page.get("properties") or {} for page in as_json(args.get("pages")) or []]
    errors, warnings, seen = check_splits(rows, config), [], set()
    for number, row in enumerate(rows, 1):
        label = f"Row {number} ({row.get('Item') or 'no item'}): "
        row_errors, row_warnings = check_row(row, config, today)
        key = (str(row.get("Item")).strip().lower(), row.get("Type"), row.get("Amount"), row.get("date:Date:start"), row.get("Note") or "", notion_id(row.get("Person")), notion_id(row.get("Wallet")))
        if key in seen:
            row_errors.append("same item, type, amount and date as another row here; if both are real, number them in Note: 1 of 2, 2 of 2")
        seen.add(key)
        errors += [label + text for text in row_errors]
        warnings += [label + text for text in row_warnings]
    return errors, warnings


def main():
    if not CONFIG.exists():
        return  # before setup there is no Expenses database to protect
    call = json.load(sys.stdin)
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    today = datetime.now(ZoneInfo(config["timezone"])).date()
    errors, warnings = check_call(call["tool_name"], call["tool_input"], config, today)
    if errors or warnings:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny" if errors else "ask",
            "permissionDecisionReason": "\n".join(errors or warnings),
        }}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # exit code 2 blocks the write; any other code would let it through
        print(f"validate.py could not check this write, so it was blocked: {error!r}", file=sys.stderr)
        sys.exit(2)
