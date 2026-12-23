---
name: check-data
description: Find entries in the Expenses database that are incomplete, wrong or saved twice, and fix them with the user. Use when the user asks to check or clean their data, before a monthly report, and after entries were added by phone or by hand.
---

# Check the data

The validation hook only sees writes made from this project. Entries added on the phone or typed into Notion are checked here. On the phone, no query from this file is needed: "check this month" in the rules on the Notion page reads the rows instead.

Bring the config up to date first, as the `preferences` skill describes. Replace SOURCE with `notion.expenses_source`, and INCOME_IDS with the 32-digit id of each category that has `income_only`, one `LIKE` for each. Check the period the user names, or everything from the first entry. If Expenses has no `Rough` property, write `'__NO__'` instead of `"Rough"`. If Notion says the query allowance is used up, follow "The query allowance" in `CLAUDE.md` and apply the same checks.

1. Broken rows. Parameters: `smallest_amount`, then today's date in the configured time zone three times, then the start and end of the period. Rows without a date or with a future one always show.

   ```sql
   SELECT url, "Item", "Amount", "Type", "Category", "date:Date:start" AS day, CASE
     WHEN COALESCE(trim("Item"),'') = '' THEN 'no item'
     WHEN "Amount" IS NULL THEN 'no amount'
     WHEN "Amount" < ? THEN 'amount too small'
     WHEN "Type" IS NULL THEN 'no type'
     WHEN "Type" NOT IN ('Expense', 'Income', 'Refund') THEN 'unknown type'
     WHEN COALESCE("Category",'[]') = '[]' THEN 'no category'
     WHEN "Category" LIKE '%,%' THEN 'more than one category'
     WHEN "date:Date:start" IS NULL THEN 'no date'
     WHEN substr("date:Date:start",1,10) > ? OR substr("date:Date:end",1,10) > ? THEN 'future date'
     WHEN substr("date:Date:end",1,10) > substr("date:Date:start",1,10) AND COALESCE("Rough",'__NO__') <> '__YES__' THEN 'several days but not rough'
     WHEN "Type" = 'Expense' AND "Category" LIKE '%INCOME_IDS%' THEN 'income category saved as expense'
     WHEN "Item" LIKE 'TEST%' THEN 'test row'
   END AS problem FROM "SOURCE" WHERE problem IS NOT NULL
     AND ("date:Date:start" IS NULL OR "date:Date:start" > ? OR ("date:Date:start" >= ? AND "date:Date:start" < ?))
   ORDER BY day DESC LIMIT 50
   ```

2. Possible duplicates. Parameters: the start and end of the period. Equal purchases that were saved together say "1 of 3" in Note, so three copies of those are right and a fourth is not.

   ```sql
   SELECT lower(trim("Item")) AS item, "Type", "Amount", substr("date:Date:start",1,10) AS day, COUNT(*) AS copies
   FROM "SOURCE" WHERE "date:Date:start" >= ? AND "date:Date:start" < ? GROUP BY 1,2,3,4
   HAVING COUNT(*) > MAX(CASE WHEN "Note" GLOB '*[0-9] of [0-9]*' THEN CAST(substr("Note", instr("Note",' of ') + 4) AS INTEGER) ELSE 1 END) LIMIT 50
   ```

3. People, wallets and tags. Parameters: the start and end of the period. Skip this if the config has none of them, and leave out the lines for a property that it does not know. Replace LOANS with a test for the category that has `loans`, and BETWEEN_WALLETS with one for "Between wallets": `("Category" LIKE '%<id>%')`.

   ```sql
   SELECT url, "Item", "Amount", substr("date:Date:start",1,10) AS day, CASE
     WHEN "Person" LIKE '%,%' THEN 'more than one person'
     WHEN COALESCE("Person",'[]') <> '[]' AND LOANS IS NOT 1 THEN 'a person outside the category for loans'
     WHEN "Wallet" LIKE '%,%' THEN 'more than one wallet'
     WHEN "Tag" LIKE '%,%' THEN 'more than one tag'
     WHEN BETWEEN_WALLETS AND COALESCE("Wallet",'[]') = '[]' THEN 'moved without a wallet'
   END AS problem FROM "SOURCE" WHERE problem IS NOT NULL AND "date:Date:start" >= ? AND "date:Date:start" < ? ORDER BY day DESC LIMIT 50
   ```

   Bills whose rows do not add up to the amount in Note:

   ```sql
   WITH s AS (SELECT substr("date:Date:start",1,10) AS day, "Amount" AS amount, CAST(replace(substr(trim("Note"),7),',','') AS REAL) AS bill
     FROM "SOURCE" WHERE "Note" LIKE 'Split %' AND "Type" = 'Expense' AND "date:Date:start" >= ? AND "date:Date:start" < ?)
   SELECT day, bill, ROUND(SUM(amount),2) AS saved FROM s WHERE bill > 0
   GROUP BY 1,2 HAVING ABS(saved / bill - ROUND(saved / bill)) * bill > 0.004 OR saved < bill / 2 LIMIT 50
   ```

   Days when "Between wallets" does not come to zero, so one of the two rows is missing or wrong:

   ```sql
   SELECT substr("date:Date:start",1,10) AS day, ROUND(SUM(CASE WHEN "Type" = 'Expense' THEN -"Amount" ELSE "Amount" END),2) AS off
   FROM "SOURCE" WHERE BETWEEN_WALLETS AND "date:Date:start" >= ? AND "date:Date:start" < ? GROUP BY 1 HAVING off <> 0 LIMIT 50
   ```

4. Show what you found as a short list with a proposed fix for each, and ask which ones to fix. Two equal rows can both be real. If both are, number them in Note.
5. Fix only what the user agrees to. Confirm before deleting. If nothing is wrong, say so in one line.
