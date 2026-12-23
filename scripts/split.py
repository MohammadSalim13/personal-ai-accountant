#!/usr/bin/env python3
"""Share a bill so that the parts always add up to it.

    python3 scripts/split.py 920000 me Ali Sara                          equal shares
    python3 scripts/split.py 920000 me=300000 Ali=250000 Sara=280000     what is left, 90,000, goes to everyone equally
    python3 scripts/split.py 920000 me=300000 Ali Sara Ali+Sara=90000    a part that only some of them shared

Everyone is rounded down to a whole unit, or to a cent if the currency has cents. The rest goes to "me", or
to the first one named if the user only paid.
"""
import json
import sys
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path

CONFIG = Path(__file__).resolve().parent.parent / "config.local.json"


def split(total, parts, cents=False):
    """{name: amount} for a bill and parts such as "Ali=250000"."""
    def units(text):  # everything is counted in whole units or cents, so nothing is lost in between
        try:
            number = Decimal(text) * (100 if cents else 1)
        except InvalidOperation:
            number = Decimal("NaN")
        if not number.is_finite() or number < 0 or number != int(number):
            raise ValueError(f"{text} is not an amount in this currency")
        return int(number)

    bill, own = units(total), {}
    for part in parts:
        names, _, amount = part.partition("=")
        names = [name.strip() for name in names.split("+")]
        for name in names:
            own[name] = own.get(name, 0) + Fraction(units(amount or "0"), len(names))
    if not bill or not own or "" in own:
        raise ValueError("give the bill, then the name of everyone who shared it")
    left = bill - sum(own.values())
    if left < 0:
        raise ValueError(f"the parts are more than the bill, by {float(-left) / (100 if cents else 1):,.2f}. Ask the user")
    shares = {name: int(amount + left / len(own)) for name, amount in own.items()}
    shares["me" if "me" in shares else next(iter(shares))] += bill - sum(shares.values())
    return {name: amount / 100 if cents else amount for name, amount in shares.items()}


def main(args):
    config = json.loads(CONFIG.read_text(encoding="utf-8")) if CONFIG.exists() else {}
    total = (args or ["0"])[0].replace(",", "")
    shares = split(total, args[1:], cents=config.get("smallest_amount", 1) < 1)
    return json.dumps({"Note": f"Split {Decimal(total):,}", "shares": shares}, ensure_ascii=False)


if __name__ == "__main__":
    try:
        print(main(sys.argv[1:]))
    except (ValueError, ArithmeticError) as error:
        sys.exit(f"split.py: {error}")
