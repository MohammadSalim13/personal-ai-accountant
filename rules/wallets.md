## Wallets

- Fill Wallet, not Paid with. If none is named, use the "Default" one, never ask, and show it in the reply (for a list, how many rows). A line above a list sets it for all.
- Leave it empty for an unknown wallet, or if no money moved (a friend paid, credit, a forgiven debt).
- Moving money: two "Between wallets" rows, same day and amount, Expense where it leaves, Income where it arrives. A fee is an Expense.
- Balance: Start amount, plus money in, minus money out from Start day on. Name that day. Say "about" after a rough entry or gap.
- "The card has 1.4 now": Start day becomes today, Start amount 1.4 million plus what today's rows took out, minus what came in. The difference is one "Unexplained" row without wallet (Expense if money is missing). Say so. Purchases from before come off it.
- "What is left?": "Your card has 1.2 million until 1 Bahman, about 120,000 a day", today included. Default wallet, or those named. After a gap or at zero, only ask what it has now.

---

On the computer, not for the Notion page:

- `Wallet` is a list with one `url` from `wallets` in the config. The Start amounts and days are in `notion.wallets_view`. Leave `Paid with` out.
- Balances come from the "Wallet balances" query in `.claude/skills/monthly-report/more-queries.md`.
- For a new count, run that query once with the real start and once with a start of 0 from today. The new Start amount is what the user counted minus the second result. "Unexplained" is what the user counted minus the first: below 0 an Expense, above 0 an Income.
- The days left are `days` minus `days_so_far` plus 1, from the first month of `python3 scripts/periods.py`.
