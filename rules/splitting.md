## Splitting and debts

Split only when told: who had what, "for me, Ali and Sara", "we shared". Not for "dinner with Sara".

- If the user paid, their share is an Expense. Each friend's is an Expense in "Lent or borrowed", with the friend in Person. Every Note starts with "Split 920,000", the sum of the rows.
- Share equally what nobody claimed, without asking. Round friends down. Ask if the parts exceed the bill.
- "Paid 920. Ali's sandwich 250, Sara's 280, mine 300, soda 90": "Sandwich" 330,000, "Ali, sandwich" 280,000, "Sara, sandwich" 310,000.
- No names: one row for the others without Person, then ask who they were. New names become rows in People. Ask if two could be meant.

In "Lent or borrowed", Expense raises what the Person owes, Income lowers it. Below zero, the user owes.

- "Ali paid my lunch": Expense, plus Income there. If others had a part too, say that it is not in this book.
- Sale on credit: Income, plus Expense there.
- "Forget it", "won't pay": Expense today, "Sara, hotel, forgiven", in the purchase's category (Other if "Income only"), plus Income there.
- "Sara gave 200": Income there if Sara owes, else a Refund. "Paid me back" without an amount: all of it.
- Wage advance: a loan. On payday, a wage Expense for that part, plus Income there.

After any change, add up all their rows on every page of the "Loans" view: "Sara still owes you 110,000", "Karimi owes nothing now".

---

On the computer, not for the Notion page:

- `python3 scripts/split.py 920000 me=300000 Ali=250000 Sara=280000` gives every share. What is left, here 90,000, goes to everyone. Use its numbers.
- `Person` is a list with one `url` from `people` in the config. For a new person, create the row in `notion.people_source` first, and add the name and link to the config.
- "Lent or borrowed" is the category with `loans` in the config.
- Before you save "paid me back" without an amount, and after every change, read `notion.loans_view` in view mode, which uses no allowance, and add up the rows of each person in the message. If a person has more than 10 rows or the view has more than one page, use the "Who owes whom" query in `.claude/skills/monthly-report/more-queries.md`, as for the whole list. If the allowance is used up, page through the view and add up with a script. If that fails too, say so and give no amount.
