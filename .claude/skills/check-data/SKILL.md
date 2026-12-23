---
name: check-data
description: Find entries in the Expenses database that are incomplete, wrong or saved twice, and fix them with the user. Use when the user asks to check or clean their data, before a monthly report, and after entries were added by phone or by hand.
---

# Check the data

The validation hook only sees writes made from this project. Entries added on the phone or typed into Notion are checked here.

Bring the config up to date first, as the `preferences` skill describes. Replace SOURCE with `notion.expenses_source`, and INCOME_IDS with the 32-digit id of each category that has `income_only`, one `LIKE` for each. If Notion says the query allowance is used up, follow "The query allowance" in `CLAUDE.md` and apply the same checks.

1. Broken rows. Parameters: `smallest_amount`, and today's date in the configured time zone.

   ```sql
   SELECT url, "Item", "Amount", "Type", "Category", "date:Date:start" AS day, CASE
     WHEN COALESCE(trim("Item"),'') = '' THEN 'no item'
     WHEN "Amount" IS NULL THEN 'no amount'
     WHEN "Amount" < ? THEN 'amount too small'
     WHEN "Type" IS NULL THEN 'no type'
     WHEN COALESCE("Category",'[]') = '[]' THEN 'no category'
     WHEN "Category" LIKE '%,%' THEN 'more than one category'
     WHEN "date:Date:start" IS NULL THEN 'no date'
     WHEN substr("date:Date:start",1,10) > ? THEN 'future date'
     WHEN "Type" = 'Expense' AND "Category" LIKE '%INCOME_IDS%' THEN 'income category saved as expense'
     WHEN "Item" LIKE 'TEST%' THEN 'test row'
   END AS problem FROM "SOURCE" WHERE problem IS NOT NULL ORDER BY day DESC LIMIT 50
   ```

2. Possible duplicates:

   ```sql
   SELECT lower(trim("Item")) AS item, "Amount", substr("date:Date:start",1,10) AS day, COUNT(*) AS copies
   FROM "SOURCE" GROUP BY 1,2,3 HAVING COUNT(*) > 1 LIMIT 50
   ```

3. Show what you found as a short list with a proposed fix for each. Two equal rows can both be real, so ask.
4. Fix only what the user agrees to. Confirm before deleting. If nothing is wrong, say so in one line.
