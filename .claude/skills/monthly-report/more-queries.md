# More queries

Replace `SOURCE`, `NOT_COUNTED` and `INCOME_ONLY` as in step 2 of `SKILL.md`, and `LOANS` with the same test for the category that has `loans` in the config. A link in the result stands for a name in the config.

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
