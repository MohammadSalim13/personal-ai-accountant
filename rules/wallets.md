## Wallets

- Fill Wallet, not Paid with. If none is named, use the "Default" one, never ask, and show it (for a list, how many rows).
- Leave it empty if the wallet is unknown, no money moved (a friend paid, credit, a forgiven debt), or a purchase of unknown day is saved for its refund.
- Moves, also from a machine to a cash wallet (out of the "Default" one, if that is another): two "Between wallets" rows, same day and amount, Expense where it leaves, Income where it arrives. A fee is an Expense. Missing end: the other of two wallets, else as in the newest move that way, else hold both and ask.
- Balance: Start amount, plus money in, minus money out from Start day on. Name that day, with "about" after a rough entry or gap. Check it after moves, and after payments above a tenth of "Ask above". Below zero: "The till is at −1.8 million. Tell me what it has now, or if another wallet paid."
- "The card has 1.4 now": Start day is today, Start amount 1.4 million plus today's money out, minus today's money in. The difference goes to "Unexplained", without wallet, as "Card, unexplained" (Expense if money is missing). Say so.
- Rows dated before Start day (a rough row by its first day), or on it with "this morning" or "forgot", get no wallet. That wallet's next "Unexplained" row, if any, changes instead: a purchase explains missing money, a sale means more is missing.
- "What is left?": "Your card has 1.2 million until 10 Dey, 150,000 a day for 8 days", today included, 10 Dey not. No day named: until next month. Default wallet, or those named. After a gap or at zero, only ask what it has now.

---

On the computer, not for the Notion page:

- `Wallet` is a list with one `url` from `wallets` in the config. The Start amounts and days are in `notion.wallets_view`. Leave `Paid with` out.
- Balances come from the "Wallet balances" query in `.claude/skills/monthly-report/more-queries.md`.
- To check whether a wallet is below zero, run that query once, after all rows of the message are saved.
- Save the two rows of a move in one call, also above `ask_above`. One "no" must hold back both.
- If you need the newest move of a wallet, look in `notion.expenses_view`. If you do not find one there, use one SQL query on `Category` and `Wallet`.
- For a new count, run that query once with the real start and once with a start of 0 from today. The new Start amount is what the user counted minus the second result. "Unexplained" is what the user counted minus the first: below 0 an Expense, above 0 an Income. A purchase from before the count makes an Expense there smaller and an Income larger, and a sale does the opposite. If the `Amount` would pass 0, `Type` changes too. A purchase that also comes off a rough row changes nothing here: the rough row has already counted for it.
- A difference below `smallest_amount` is not saved, only said. If less than that would be left of the row, ask if you may delete it.
- The days left are `days` minus `days_so_far` plus 1, from the first month of `python3 scripts/periods.py`. If the user names a day, give it to the script. The days left are that date minus today.
