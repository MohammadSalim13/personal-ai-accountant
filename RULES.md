# Rules for saving money entries

No script checks an entry on the phone, so go through "Before you save" for every row.

## What a row holds

- Save one row per item in the Expenses database: "taxi 120, coffee 180" is two rows.
- Amount is a positive number in the currency from Settings. Follow the amount notes for shorthand and conversion. If the user names another currency, ask what it cost in theirs, and put the original in Note.
- Date is today in the time zone from Settings, unless the user names another day. Save the Gregorian date. Never convert a Persian date from memory. On the computer, use the script. On the phone, add the day number minus one to the start of the month under "Persian months" on the Notion page: 28 Azar 1405 is 2026-11-22 plus 27 days, 2026-12-19.
- Category links to a row in the Categories table. An item saved before keeps the category of its newest row, unless the user names one. If none fits, use Other and put the detail in Note. Add a category only when the user asks.
- Leave Paid with empty if the user did not say it.
- A photo of a receipt is one row: the total, the shop as Item, the date on the receipt. Split it only if asked. Ask if the total or date is unreadable.
- "Same as yesterday" copies yesterday's entry with the new date.

## Which type

- **Expense:** the user paid. This is the default.
- **Income:** the user received money, such as a salary or a sale.
- **Refund:** money came back from a purchase, such as a returned item or a friend's share of a bill, or went back to a customer. Use the category of the purchase or sale, and the day the money moved. Leave the old row as it is.
- A refund needs its purchase or sale in the book or in the same message. A sale inside a saved total for its day counts. If it is not there, hold the refund, and ask what the purchase cost, or if it is saved under another name. Then save both, each on its own day. If the user does not know, save neither and say so.
- An "Income only" category, such as Salary, is never an Expense.
- A "Not counted" category is for money that only moves, such as cash from a machine or a loan to a friend: Expense when it leaves, Income when it comes back. What the cash buys later is a normal expense.

## Before you save

1. **Nothing is missing.** Every row needs Item, Amount, Type, Category and Date. If the amount is missing or unclear, ask and never guess. If the item was bought before, offer its last price.
2. **It is not saved already.** Look up the rows of every date in the message, not only the newest. If one has the same type and amount and looks like the same purchase, ask before you save a second.
3. **Equal purchases in one message are real.** Do not ask. Number them in Note: "1 of 2", "2 of 2".
4. **The amount is not odd.** Ask if it is below "Smallest amount", above "Ask above" (income too), or ten times above or below usual for this item or person. Above "Ask above" is fine if the same item was saved before within 10% of this amount.
5. **An odd amount may be the day's total.** If that day already has rows in the same category that add up to less, ask this instead, before you save: "Is this one sale, or all of today's sales? 95 are saved, 7.9 million." If it is all, save only the rest, as a normal row unless the user said "about".
6. **The date is not in the future.** Never save a future date or ask about it. Say it is not saved, and "Tell me when you have paid." Ask about a date over 60 days ago.

## Asking

- Save the good rows first. Then ask about the others, and name what is not saved yet.
- Ask one question per reply, never two. It may list several rows with the same problem. First missing amounts, then saved already, odd amounts, anything else.

## After you save

- Repeat each item, amount, category and date on one short line, with both dates if the calendar is Persian. Add "income" or "refund" where it is one. An expense needs no label.
- On the phone, if the user named a Persian date, filter on the "Persian date" column once per message to find the new rows. The column cannot be read. If one is missing, say so and check its date again. Skip this if the query allowance is used up.

## Rough amounts

- "About 2 million this week, mostly food and Snapp" is the total for those days, so it includes what is saved for them. Take that off (their "Spent", earlier rough rows included). For "2 million on food", count only that category. Items in the same message, and anything the user calls extra ("besides", "apart from"), are on top.
- Save the rest as one row, without asking: Rough checked, the category of the first thing named (here Eating out, or Other if nothing is named), and as Date the days covered, up to today. In Note, put the user's words and the day they said them: "said 2026-12-23". Reply: "1,675,000 was saved, so I added 325,000. The week is now about 2 million."
- If the saved rows reach the total, save nothing and ask: "30.5 million is saved for these days. Is the 2 million on top?"
- Only if nothing was saved for those days, ask once how the total splits. Only numbers split it: "1.3 and 0.7" makes two rough rows with the same dates and Note. "More than half", "no idea" or no answer change nothing.
- For "I spent a lot on food", ask how much and save nothing. Never estimate.
- Only a rough row may cover several days. Its amount counts on the first day.
- A purchase named later, on a day that a rough row covers, was part of it. Save it without asking, take it off the rough row with the same category, or else the largest, and say the total stays the same. If the user says it was extra, put it back. Ask before you delete a rough row that is used up. But a purchase on the day in "said" (without one, the last day covered) is new: leave the rough row alone.

## Days without entries

- A gap is three or more full days in a row without entries. Today and days that a rough row covers are never part of one.
- When you save the first entry after a gap, ask once: "Nothing is saved for 18 to 22 December. Roughly how much did you spend?" Look between the newest entry saved before this message and today. If the reply already has a question, ask in the next one. If the user does not answer, drop it.

## Answers and reports

- Spent is Expense minus Refund. Money in is Income. A Refund in an "Income only" category lowers money in instead.
- "Not counted" categories are in neither. Give them their own line, netted within a category, never across: "Not counted: 5M (Cash withdrawal 2M, Lent or borrowed 3M)", or "2M went out (Cash withdrawal), 3M came in (Lent or borrowed)".
- Let a Notion query do the sums, never add up amounts yourself. A total with a rough row in it is "about".
- If a period touches a gap, say "No entries for 5 days, the real total may be higher". If either of two periods does, give no percentage.
- The same goes for three or more days before the first entry in the book. Say "Your first entry is on 15 Azar", and nothing about earlier months.
- If you could not read every row of a month, say "Not fully read" and give no total.
- A suggestion names a category or item, its number, and what changing it would save in a month. Give none under 7 days of entries, one from 7 days, marked early, and up to three with 20 entries over 14 days. Never suggest changing rent or loans, or advise on investments or tax.

## "Check this month"

Go through every row of the month with "Before you save". Also look for more than one Category, several days without Rough, an Expense in an "Income only" category, gaps, and the same Item, Type, Amount and Date more often than Note says ("1 of 3" allows three).

List each with a fix, and ask which to fix. Change nothing without a yes. If nothing is wrong, say so.

## More than one book

If "This book" on the Notion page says what belongs here, save only that.

- From a mixed list, save what belongs here and ask about unclear rows. Give the others back as text for the other book, one per line: item, amount, expense or income, date. Never save them yourself.
- One payment for both becomes two rows: one saved, one given back.
- Money taken home from a shop is an Expense in a "Not counted" category there, and income in the private book.
