---
name: setup
description: First-time setup of the personal accountant. Creates or links the Expenses, Categories and Settings databases in the user's Notion and writes config.local.json. Also brings an older book up to date and gives the text for the phone. Use when config.local.json is missing, or when the user asks to set up, update or reconnect Notion, to use the phone, or to keep a second book such as a shop.
---

# Setup

1. If `config.local.json` exists, read it, tell the user what it links to, and go to "Bring an older book up to date" below. Change only what they ask for. For categories and settings, use the `preferences` skill instead.
2. Check that the Notion tools work by calling `notion-get-self`. If they are missing, tell the user to add Notion in claude.ai under Settings, Connectors, and stop.
3. Ask the user, in one go:
   - whether the book is for their own money or for something else, such as a shop. For something else, ask for its name (`book`) and what belongs in it (`purpose`). Otherwise leave both empty.
   - currency, time zone, calendar (Persian or Gregorian) and first day of the week
   - how they say amounts, such as "250 means 250,000" (this becomes `amount_notes`)
   - the smallest amount that can be real (`smallest_amount`). A smaller one is refused, because it is usually in the wrong unit. Suggest one: 1,000 for toman, 10,000 for rial, 0.01 for USD or EUR.
   - an amount above which you should ask before saving (`ask_above`), for spending and income
   - whether to use wallets, such as Card and Cash, to see what is left in each: which ones, what each has now, and which one is the default. "Skip" is a fine answer.
   - whether to use tags, to group entries across categories. Suggest Me, Family, Friends and Learning, with Me as the default. An entry gets another one if the user names it, or says who or what it was for. They can choose other names, or no default. "Skip" is fine here too.
   - any change to the category list in `config.example.json`. For a shop, suggest this list instead: Sales (income only), Stock, Shop rent, Wages, Bills, Fees, Transport, Taken home (not counted), Cash withdrawal (not counted), Lent or borrowed (not counted), Other.
4. Search Notion for an expense database they already have. If there is one, ask whether to use it. If this is a second book, never use the databases of the first. It must end up with the properties in step 5. Add missing ones, and never rename, replace or remove a property without asking. If its Category is a select, explain that it becomes a link to the Categories table, note each entry's category first, and set the links afterwards.
5. Otherwise create a private page called "My Finance", or the name of the book, with these inline databases. Create them in this order, because Expenses links to the others:

   ```sql
   -- Categories
   CREATE TABLE ("Name" TITLE, "Monthly limit" NUMBER FORMAT 'number_with_commas', "Income only" CHECKBOX, "Not counted" CHECKBOX)
   -- Settings: exactly one row, named "My settings"
   CREATE TABLE ("Name" TITLE, "Currency" SELECT('USD', 'EUR', 'Toman', 'Rial'), "Calendar" SELECT('Persian', 'Gregorian'),
     "Week starts on" SELECT('Saturday', 'Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'),
     "Time zone" RICH_TEXT, "Smallest amount" NUMBER, "Ask above" NUMBER)
   -- People: friends who shared a bill, or customers with a debt. It starts empty.
   CREATE TABLE ("Name" TITLE)
   -- Expenses: put the ids of the Categories and People data sources in RELATION
   CREATE TABLE ("Item" TITLE, "Amount" NUMBER FORMAT 'number_with_commas', "Type" SELECT('Expense':red, 'Income':green, 'Refund':blue),
     "Category" RELATION('categories-data-source-id'), "Date" DATE, "Paid with" SELECT('Card', 'Cash', 'Transfer'), "Rough" CHECKBOX, "Note" RICH_TEXT,
     "Person" RELATION('people-data-source-id'))
   ```

   Then create one Categories row for each category, and the Settings row. Include the user's currency in the options.
6. If the calendar is Persian, add the property in `persian-date.md` to Expenses, so Notion shows both dates.
7. The Expenses database needs a table view called "All" with no filter and `SORT BY "Date" DESC`. The dashboard depends on that order. Create it if it is missing. Add a second one called "Loans", for the list of who owes whom: `FILTER "Category" = "<link of the category Lent or borrowed>"; SORT BY "Date" DESC`.
8. Copy `config.example.json` to `config.local.json`. Fill in the settings, the `url` of every category, and every field under `notion`: the page and Expenses database links, the `collection://` source of Expenses, Categories and People, the `view://` links of the "All" and "Loans" views, and the `view://` link of the default view of Categories, Settings and People. Those three must have no filter. In `categories`, only the one for loans has `"loans": true`. Leave `connector` as `Notion` unless the user's connector has another name.
9. If the user wants wallets or tags, add them now, as the `preferences` skill describes.
10. Write the rules on the Notion page as `phone.md` in this folder describes. Claude on the phone reads them there.
11. Check the result: run the `check-data` skill. Then offer to publish the dashboard with the `dashboard` skill.
12. End with the text for the phone from `phone.md`, ready to copy.

## Bring an older book up to date

Compare the book with this list. A missing checkbox means "no", so an older book keeps working without it. If anything is missing, offer all of it as one update: say what you would add, that no saved entry changes, and wait for a yes.

1. **Expenses:** add `Refund` to Type with `ALTER COLUMN "Type" SET SELECT(...)`. Fetch the current options first and list every one of them, because Notion removes an option that is left out. Then `ADD COLUMN "Rough" CHECKBOX`.
2. **Categories:** `ADD COLUMN "Not counted" CHECKBOX`. Add the rows "Cash withdrawal" and "Lent or borrowed" with the box checked. If the user already has a category that means the same, ask about that one instead: once its box is checked, its old entries leave the totals of past months too.
3. **People:** if the config has no `people` key, create the People database, `ADD COLUMN "Person" RELATION('people-data-source-id')` to Expenses, and the "Loans" view of step 7. Loans that are saved already show as "No name" until the user says whose they are.
4. **Config:** add the new categories, `"not_counted": true` where the box is checked, `"loans": true` on the category for loans, an empty `people`, the three links for People and "Loans" under `notion`, and empty `book` and `purpose`. If `smallest_amount` is lower than step 3 suggests, offer the suggestion, and change Settings in Notion too.
5. **Wallets and tags:** if the config has no `wallets` or no `tags` key, ask once if the user wants them, as in step 3. If yes, add them as the `preferences` skill describes. If no, put an empty list there in the config, so that nobody asks again.
6. **Notion page:** replace the rules and add the list of Persian months, as `phone.md` describes.
7. **Dashboard:** if `dashboard_slug` is set, publish it again with the `dashboard` skill.
8. End with the text for the phone from `phone.md`.

## A second book

A shop or another separate purse gets its own copy of everything: a second clone of the repository in another folder, with its own config, Notion page, phone project and dashboard. Run `/setup` there. Never point two clones at the same databases, and never save to the other book from this one: the validation script knows only its own config, so those rows would go in unchecked.
