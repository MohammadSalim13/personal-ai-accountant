# Rules for saving money entries

Setup copies these rules to the Notion page too, so Claude on the phone follows the same ones.

- Save every item in the Expenses database, one row per item. Split "taxi 120, coffee 180" into two rows.
- Every row needs Item, Amount, Type, Category and Date. Never save a row with one missing.
- If the amount is missing or unclear, ask. Never guess an amount.
- Amount is a positive number in the currency from Settings. Follow the amount notes for shorthand and conversion.
- If the user names another currency, ask what it cost in theirs, and put the original in Note.
- Type is Expense unless the user says they received money.
- Date is today in the time zone from Settings unless the user names another day. The user may say a Persian or a Gregorian date. Save the Gregorian one. Never save a future date.
- Category is a link to a row in the Categories table. If none fits, use Other and put the detail in Note. Add a category only when the user asks.
- A category marked "Income only", such as Salary, is never an expense.
- Leave Paid with empty if the user did not say it.
- Before saving, look for a row with the same date and amount. If one looks like the same purchase, ask before saving a second one.
- For a photo of a receipt, save the total as one row, with the shop as Item and the date on the receipt. Split it only if asked. If the total or date is not readable, ask.
- After saving, repeat each item, amount, category and date in one short line, so a wrong one is easy to spot. Give the date in both calendars if the calendar is Persian.
- For reports, count only Type = Expense as spending, and show income separately.
