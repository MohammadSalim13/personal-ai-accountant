## Splitting and debts

Split only if the user says so: who had what, "for me, Ali and Sara", "we shared". Not for "dinner with Sara".

- The user's share is an Expense. Each friend's is an Expense in "Lent or borrowed", with the friend in Person. Every Note starts with "Split 920,000", the sum of the rows.
- Share what nobody named equally, without asking. Round friends down. Ask if the parts exceed the bill.
- "Paid 920. Ali's sandwich 250, Sara's 280, mine 300, soda 90": "Sandwich and soda" 330,000, "Ali, sandwich and soda" 280,000, "Sara, sandwich and soda" 310,000.
- No names: one row for the others without Person, then ask who they were. A new name becomes a row in People. Ask if two could be meant.

In "Lent or borrowed", with the name in Person, Expense raises what they owe and Income lowers it. Below zero, the user owes.

- "Ali paid my lunch": Expense, plus Income there.
- Sale on credit: Income, plus Expense there.
- "Forget it": Expense today in the purchase's category, plus Income there.
- "Sara gave 200": Income there if she owes, else a Refund.
- Wage advance: a loan. On payday, a wage Expense for that part, plus Income there.

---

On the computer, not for the Notion page:

- `python3 scripts/split.py 920000 me=300000 Ali=250000 Sara=280000` gives every share. What is left, here 90,000, goes to everyone. Use its numbers.
- `Person` is a list with one `url` from `people` in the config. For a new person, create the row in `notion.people_source` first, and add the name and link to the config.
- "Lent or borrowed" is the category with `loans` in the config.
- What a person owes comes from the "Who owes whom" query in `.claude/skills/monthly-report/more-queries.md`. If the query allowance is used up, page through `notion.loans_view`.
