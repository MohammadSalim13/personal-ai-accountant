---
name: setup
description: First-time setup of the personal accountant. Creates or links the Expenses, Categories and Settings databases in the user's Notion and writes config.local.json. Use when config.local.json is missing, or when the user asks to set up or reconnect Notion.
---

# Setup

1. If `config.local.json` exists, read it, tell the user what it links to, and change only what they ask for. For categories and settings, use the `preferences` skill instead.
2. Check that the Notion tools work by calling `notion-get-self`. If they are missing, tell the user to add Notion in claude.ai under Settings, Connectors, and stop.
3. Ask the user, in one go:
   - currency, time zone, calendar (Persian or Gregorian) and first day of the week
   - how they say amounts, such as "250 means 250,000" (this becomes `amount_notes`)
   - an amount above which you should ask before saving (`ask_above`)
   - any change to the category list in `config.example.json`
4. Search Notion for an expense database they already have. If there is one, ask whether to use it. It must end up with the properties in step 5. Add missing ones, and never rename, replace or remove a property without asking. If its Category is a select, explain that it becomes a link to the Categories table, note each entry's category first, and set the links afterwards.
5. Otherwise create a private page called "My Finance" with these inline databases. Create them in this order, because Expenses links to Categories:

   ```sql
   -- Categories
   CREATE TABLE ("Name" TITLE, "Monthly limit" NUMBER FORMAT 'number_with_commas', "Income only" CHECKBOX)
   -- Settings: exactly one row, named "My settings"
   CREATE TABLE ("Name" TITLE, "Currency" SELECT('USD', 'EUR', 'Toman', 'Rial'), "Calendar" SELECT('Persian', 'Gregorian'),
     "Week starts on" SELECT('Saturday', 'Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'),
     "Time zone" RICH_TEXT, "Smallest amount" NUMBER, "Ask above" NUMBER)
   -- Expenses: put the id of the Categories data source in RELATION
   CREATE TABLE ("Item" TITLE, "Amount" NUMBER FORMAT 'number_with_commas', "Type" SELECT('Expense':red, 'Income':green),
     "Category" RELATION('categories-data-source-id'), "Date" DATE, "Paid with" SELECT('Card', 'Cash', 'Transfer'), "Note" RICH_TEXT)
   ```

   Then create one Categories row for each category, and the Settings row. Include the user's currency in the options.
6. If the calendar is Persian, add the property in `persian-date.md` to Expenses, so Notion shows both dates.
7. The Expenses database needs a table view called "All" with no filter and `SORT BY "Date" DESC`. The dashboard depends on that order. Create it if it is missing.
8. Copy `config.example.json` to `config.local.json`. Fill in the settings, the `url` of every category, and every field under `notion`: the page and Expenses database links, the `collection://` source of Expenses and Categories, the `view://` link of the "All" view, and the `view://` link of the default view of Categories and Settings. Those two views must have no filter. Leave `connector` as `Notion` unless the user's connector has another name.
9. Put the rules from `RULES.md` on the My Finance page under a heading "Rules for the assistant", with the real currency, time zone and amount notes filled in. Claude on the phone reads them there.
10. Check the result: run the `check-data` skill. Then offer to publish the dashboard with the `dashboard` skill.
