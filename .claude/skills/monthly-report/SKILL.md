---
name: monthly-report
description: Write the monthly money report, with what was spent, how it compares, and practical suggestions to improve. Use when the user asks for a monthly report, a summary of a month, or how to spend less or save more.
---

# Monthly report

Run `python3 scripts/periods.py` for the start and end of each month in the user's calendar. Use the month the user names. Otherwise use the current month, or the previous one during the first five days of a month.

1. Run the `check-data` skill for the month. Tell the user about problems that would change the totals before you show totals.
2. Get the numbers with SQL. Replace SOURCE with `notion.expenses_source`. Never add up amounts yourself. If Notion says the query allowance is used up, follow "The query allowance" in `CLAUDE.md`.

   Totals by month and category, for the report month and the three before it. Write one `WHEN` line per month, newest first, with the `start` and `name` from the script. A Persian month starts inside a Gregorian one, so never group by the text of the date.

   ```sql
   SELECT CASE WHEN "date:Date:start" >= '2026-12-22' THEN 'Dey 1405'
     WHEN "date:Date:start" >= '2026-11-22' THEN 'Azar 1405' END AS month,
     "Type", "Category", SUM("Amount") AS total, COUNT(*) AS n
   FROM "SOURCE" WHERE "date:Date:start" >= ? AND "date:Date:start" < ? GROUP BY 1,2,3 ORDER BY 1, 4 DESC
   ```

   `Category` comes back as a link. Replace it with the name from the config.

   If the month is not over, run it again for the month before, up to its `same_days_end`, and compare with that.

   Largest entries, and small ones that repeat:

   ```sql
   SELECT "Item", "Amount", "Category", "date:Date:start" AS day FROM "SOURCE"
   WHERE "Type" = 'Expense' AND "date:Date:start" >= ? AND "date:Date:start" < ? ORDER BY "Amount" DESC LIMIT 5
   ```

   ```sql
   SELECT lower(trim("Item")) AS item, COUNT(*) AS n, SUM("Amount") AS total FROM "SOURCE"
   WHERE "Type" = 'Expense' AND "date:Date:start" >= ? AND "date:Date:start" < ? GROUP BY 1 HAVING n >= 4 ORDER BY 3 DESC LIMIT 5
   ```

   Limits: `Monthly limit` in `notion.categories_view`.

3. Write the report:
   - One sentence with the result: spent, received, left over, and the change from the month before.
   - A table of categories: amount, share, change, and limit if there is one.
   - What stands out: the largest entries, repeated small ones, and limits that were passed.
   - Up to three suggestions.

4. Every suggestion names a category or item from the data, the number behind it, and what changing it would save in a month. Leave out general advice. Do not recommend investments, loans or tax steps. If there are fewer than 20 entries or 14 days of data, say it is too early for suggestions.
5. Save it as a child page of `notion.page` called "Report" and the month, such as "Report Dey 1405". If that page exists, update it. Give the user the link.
