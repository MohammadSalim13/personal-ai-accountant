---
name: preferences
description: Add, rename, remove or limit a category, add a wallet or say what is in it, add a tag, choose the default wallet or tag, start or end a trip, and change currency, calendar (Persian or Gregorian), first day of the week, time zone or the amount to ask above. Also brings config.local.json up to date with Notion. Use for requests such as "add category Pets", "rename Fun to Entertainment", "start my week on Saturday" or "use the Gregorian calendar".
---

# Preferences

Notion holds the preferences, so the phone, Claude Code and the dashboard share them. `config.local.json` is a copy that the validation script reads. Change Notion first, then the copy. When they differ, Notion is right.

## Categories

One row per category in `notion.categories_source`, read through `notion.categories_view`: `Name`, `Monthly limit`, `Income only`, `Not counted`. Entries link to these rows. In the config the two boxes are `income_only` and `not_counted`. A missing box or key means no.

- **Add:** first check that no category means the same thing. Create the row, then add its name, link and boxes to `categories` in the config. If it is for money that only moves, such as savings or cash, offer to check "Not counted": its entries are then in neither spending nor income.
- **Rename:** change `Name` on the row, then the name in the config. Every entry follows. Never create a second row for a rename.
- **Count or not:** checking or clearing "Not counted" on a category that has entries also changes the totals of past months. Say so and confirm first.
- **Limit:** set `Monthly limit`. Empty means no limit.
- **Remove:** count the entries that link to it. If there are any, ask which category they should move to, and move them. Confirm, delete the row, and remove it from the config.
- "Lent or borrowed", "Between wallets" and "Unexplained" have a part in the rules. Do not remove them. If one gets another name, use that name in the rules on the Notion page too.

## People

One row per friend or customer in `notion.people_source`, read through `notion.people_view`: `Name`. The config has them in `people`. Rename the row when a name changes. If one person has two rows, move the entries to one of them, confirm, and delete the other. Remove a person only when no entry links to them.

## Wallets

One row per wallet in `notion.wallets_source`, read through `notion.wallets_view`: `Name`, `Start amount`, `Start day`, `Default`. The config has the name, link and default of each in `wallets`. Exactly one has `Default` checked.

- **The first one:** this turns wallets on.
  1. Create the database next to the others: `CREATE TABLE ("Name" TITLE, "Start amount" NUMBER FORMAT 'number_with_commas', "Start day" DATE, "Default" CHECKBOX)`. Its default view must have no filter.
  2. `ADD COLUMN "Wallet" RELATION('wallets-data-source-id')` to Expenses. Saved entries stay without a wallet.
  3. Add the categories "Between wallets" and "Unexplained", with "Not counted" checked.
  4. Put `wallets`, `notion.wallets_source` and `notion.wallets_view` in the config.
  5. Add `rules/wallets.md` to the Notion page, as `phone.md` in the `setup` skill describes.
  6. If `dashboard_slug` is set, publish the dashboard again.
- **Add:** ask what the wallet has now. That is its `Start amount`, with today as `Start day`. The first one is the default. If the user adds one for cash, money from a cash machine is a move between wallets from then on, as "Wallets" in the rules says, no longer "Cash withdrawal".
- **What is in it now, rename, default:** change its row. For a new count, follow "Wallets" in the rules. A new default changes no saved entry.
- **Remove:** say what is still in it, and offer to move that to another wallet first. Its entries stay and count as before, but without a wallet. Confirm before you delete the row.

## Tags

One row per tag in `notion.tags_source`, read through `notion.tags_view`: `Name`, `Default`, `For now`. The config has the name, link and both boxes in `tags`, as `default` and `for_now`. Each box is checked on one tag at most.

- **The first one:** this turns tags on.
  1. Create the database next to the others: `CREATE TABLE ("Name" TITLE, "Default" CHECKBOX, "For now" CHECKBOX)`. Its default view must have no filter.
  2. `ADD COLUMN "Tag" RELATION('tags-data-source-id')` to Expenses. Saved entries stay without a tag.
  3. Put `tags`, `notion.tags_source` and `notion.tags_view` in the config.
  4. Add `rules/tags.md` to the Notion page, as `phone.md` in the `setup` skill describes.
  5. If `dashboard_slug` is set, publish the dashboard again.
- **Add or rename:** as for categories.
- **Default:** move the check to another tag, or clear it to switch the default off. No saved entry changes.
- **A trip:** check `For now` on its tag, and clear it when the trip is over. The default then comes back by itself.
- **Remove:** its entries stay, and count as "No tag". Offer to move them to another tag first, and confirm.

## Settings

The one row in `notion.settings_view`:

| Notion | Config |
|---|---|
| Currency | `currency` |
| Calendar | `calendar` |
| Week starts on | `week_starts_on` |
| Time zone | `timezone` |
| Smallest amount | `smallest_amount` |
| Ask above | `ask_above` |

To offer a currency that is not in the list yet, add the option to the Currency property and keep all existing options.

Every amount is saved in one currency. Before changing it, count the entries. If there are any, ask whether to convert them. Toman to rial is times 10. For any other pair, ask the user for the rate. Convert entries and monthly limits together, and change `smallest_amount`, `ask_above`, `amount_notes` and the amount rules on the Notion page to match. Then give the user the new text for the phone, from `phone.md` in the `setup` skill. If the user does not want to convert, do not change the currency: old and new amounts would be added up as if they were the same.

## Bring the config up to date

Read `notion.categories_view` and `notion.settings_view` in view mode, and correct `currency`, `calendar`, `week_starts_on`, `timezone`, `smallest_amount`, `ask_above` and `categories` in `config.local.json`. Do the same for `people`, `wallets` and `tags` from their views, if the config has a link to them. Say what changed, or nothing if nothing did.

In Farvardin, also replace "Persian months" on the Notion page, as `phone.md` in the `setup` skill describes.

If the categories have no `Not counted` property, the book is from an older version. Say once that `/setup` can bring it up to date, and carry on.
