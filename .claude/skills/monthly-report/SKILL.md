---
name: monthly-report
description: Write the monthly money report, with what was spent, how it compares, and practical suggestions to improve. Use when the user asks for a monthly report, a summary of a month, or how to spend less or save more.
---

# Monthly report

Run `python3 scripts/periods.py` for the start and end of each month in the user's calendar. Use the month the user names. Otherwise use the current month, or the previous one during the first five days of a month.

1. Run the `check-data` skill for the month. Tell the user about problems that would change the totals before you show totals.
2. Get the numbers with SQL. Never add up amounts yourself. If Notion says the query allowance is used up, follow "The query allowance" in `CLAUDE.md`. In each query, replace:

   - `SOURCE` with `notion.expenses_source`
   - `NOT_COUNTED` with a test for the categories that have `not_counted`, by the 32-digit id in their `url`: `("Category" LIKE '%<id>%' OR "Category" LIKE '%<id>%')`. If there are none, write `0`.
   - `INCOME_ONLY` with the same test for the categories that have `income_only`.

   If Expenses has no `Rough` property, write `'__NO__'` instead of `"Rough"`.

   **Totals**, for the report month and the three before it. Write one `WHEN` line per month, newest first, with the `start` and `name` from the script. A Persian month starts inside a Gregorian one, so never group by the text of the date. The rows with category `ALL` are the totals of the month: spent, money in and not counted. A total with `rough` = 1 is "about".

   ```sql
   WITH e AS (
     SELECT "Category" AS category, CASE WHEN "Rough" = '__YES__' THEN 1 ELSE 0 END AS rough,
       CASE WHEN "date:Date:start" >= '2026-12-22' THEN 'Dey 1405'
         WHEN "date:Date:start" >= '2026-11-22' THEN 'Azar 1405' END AS month,
       CASE WHEN NOT_COUNTED THEN 'not counted'
         WHEN "Type" = 'Income' OR ("Type" = 'Refund' AND INCOME_ONLY) THEN 'money in'
         ELSE 'spent' END AS kind,
       CASE WHEN "Type" = 'Refund' OR ("Type" = 'Income' AND NOT_COUNTED) THEN -"Amount" ELSE "Amount" END AS amount
     FROM "SOURCE" WHERE "Type" IN ('Expense', 'Income', 'Refund') AND "Amount" > 0
       AND "date:Date:start" >= ? AND "date:Date:start" < ?
   )
   SELECT month, kind, 'ALL' AS category, SUM(amount) AS total, COUNT(*) AS n, MAX(rough) AS rough FROM e GROUP BY month, kind
   UNION ALL
   SELECT month, kind, category, SUM(amount), COUNT(*), MAX(rough) FROM e GROUP BY month, kind, category
   ORDER BY 1, 2, 4 DESC
   ```

   `category` comes back as a link. Replace it with the name from the config. A kind that is not in the result is 0. For "not counted", use the category rows and not `ALL`: one category must not hide another. Leave out a category that comes to 0, such as "Between wallets".

   If the month is not over, run it again for the month before, up to its `same_days_end`, and compare with that.

   **Days with entries**, from the start of the oldest month:

   ```sql
   SELECT substr("date:Date:start",1,10) AS day, MAX(CASE WHEN "Rough" = '__YES__' THEN substr("date:Date:end",1,10) END) AS last_day,
     (SELECT MIN(substr("date:Date:start",1,10)) FROM "SOURCE") AS first_entry
   FROM "SOURCE" WHERE "date:Date:start" >= ? GROUP BY 1 ORDER BY 1
   ```

   Give the days to `python3 scripts/periods.py gaps`: first the day you looked from, then each `day`, or `day/last_day` if there is a last day. It lists every gap and the periods it touches. A gap that ends the day before `first_entry` is the time before the first entry.

   **Largest entries, and small ones that repeat:**

   ```sql
   SELECT "Item", "Amount", "Category", "date:Date:start" AS day FROM "SOURCE"
   WHERE "Type" = 'Expense' AND NOT_COUNTED IS NOT 1 AND "date:Date:start" >= ? AND "date:Date:start" < ? ORDER BY "Amount" DESC LIMIT 5
   ```

   ```sql
   SELECT lower(trim("Item")) AS item, COUNT(*) AS n, SUM("Amount") AS total FROM "SOURCE"
   WHERE "Type" = 'Expense' AND NOT_COUNTED IS NOT 1 AND "date:Date:start" >= ? AND "date:Date:start" < ? GROUP BY 1 HAVING n >= 4 ORDER BY 3 DESC LIMIT 5
   ```

   Limits: `Monthly limit` in `notion.categories_view`.

   If the config has `tags`, also run "Spending by tag" from `more-queries.md` for the month.

3. Write the report. "Answers and reports" in the rules says how to word refunds, money that is not counted, rough amounts, gaps and the time before the first entry.
   - One sentence with the result: spent, received, left over, and the change from the month before. If either month touches a gap, name the gap and give no change.
   - The "Not counted" line, if there is one.
   - A table of categories: amount, share, change, and limit if there is one.
   - If there are tags, a short table of them: amount and share.
   - What stands out: the largest entries, repeated small ones, and limits that were passed.
   - Suggestions.

4. Every suggestion names a category or item from the data, the number behind it, and what changing it would save in a month. Leave out general advice. Do not recommend investments, loans or tax steps, and never suggest changing rent or loan payments. How many depends on the days with entries, from the second query:
   - fewer than 7 days: none. Say it is too early.
   - 7 days or more: one, and say it is an early one.
   - 14 days or more and at least 20 entries: up to three.
5. Save it as a child page of `notion.page` called "Report" and the month, such as "Report Dey 1405". If that page exists, update it. Give the user the link.
