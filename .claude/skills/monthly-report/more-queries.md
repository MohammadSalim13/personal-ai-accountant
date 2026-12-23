# More queries

Replace `SOURCE`, `NOT_COUNTED` and `INCOME_ONLY` as in step 2 of `SKILL.md`, and `LOANS` with the same test for the category that has `loans` in the config. A link in the result stands for a name in the config.

## Spending by tag

The same "spent" as in "Totals", for the period in the two parameters. The rows of a category add up to that category, and those with category `ALL` to all spending. For a trip, leave out the dates and add `AND "Tag" LIKE '%<id>%'`.

```sql
WITH e AS (
  SELECT "Category" AS category, COALESCE(NULLIF("Tag", '[]'), 'No tag') AS tag, CASE WHEN "Rough" = '__YES__' THEN 1 ELSE 0 END AS rough,
    CASE WHEN "Type" = 'Refund' THEN -"Amount" ELSE "Amount" END AS amount
  FROM "SOURCE" WHERE ("Type" = 'Expense' OR ("Type" = 'Refund' AND INCOME_ONLY IS NOT 1)) AND NOT_COUNTED IS NOT 1 AND "Amount" > 0
    AND "date:Date:start" >= ? AND "date:Date:start" < ?
)
SELECT 'ALL' AS category, tag, ROUND(SUM(amount), 2) AS total, COUNT(*) AS n, MAX(rough) AS rough FROM e GROUP BY tag
UNION ALL
SELECT category, tag, ROUND(SUM(amount), 2), COUNT(*), MAX(rough) FROM e GROUP BY category, tag
ORDER BY 1, 3 DESC
```

## Wallet balances

Read the wallets in `notion.wallets_view`, and write one line in `w` for each: its name, the 32-digit id in its link, `Start amount` and `Start day`. Money that only moved counts here too. A balance with `rough` = 1, or with a gap since `counted`, is "about".

```sql
WITH w(name, id, start_amount, counted) AS (
  SELECT 'Card', '<id>', 1400000, '2026-12-23'
  UNION ALL SELECT 'Cash', '<id>', 300000, '2026-12-01'
)
SELECT w.name, w.counted, ROUND(w.start_amount + COALESCE(SUM(CASE
    WHEN "Type" = 'Expense' OR ("Type" = 'Refund' AND INCOME_ONLY) THEN -"Amount" ELSE "Amount" END), 0), 2) AS balance,
  MAX(CASE WHEN "Rough" = '__YES__' THEN 1 ELSE 0 END) AS rough
FROM w LEFT JOIN "SOURCE" ON "Wallet" LIKE '%' || w.id || '%' AND "date:Date:start" >= w.counted
  AND "Type" IN ('Expense', 'Income', 'Refund') AND "Amount" > 0
GROUP BY w.id, w.name, w.counted, w.start_amount
```

## Who owes whom

Over the whole book, not one month. Above 0, the person owes the user. Below 0, the user owes them. A row without a person is "No name". Someone who is not in the result is settled.

```sql
SELECT COALESCE(NULLIF("Person", '[]'), 'No name') AS person,
  ROUND(SUM(CASE WHEN "Type" = 'Expense' THEN "Amount" ELSE -"Amount" END), 2) AS owes,
  MAX(CASE WHEN "Type" = 'Expense' THEN "date:Date:start" END) AS last_lent,
  MAX(CASE WHEN "Type" <> 'Expense' THEN "date:Date:start" END) AS last_paid,
  MAX(CASE WHEN "Rough" = '__YES__' THEN 1 ELSE 0 END) AS rough
FROM "SOURCE" WHERE LOANS AND "Type" IN ('Expense', 'Income', 'Refund') AND "Amount" > 0
GROUP BY 1 HAVING owes <> 0 ORDER BY owes DESC
```
