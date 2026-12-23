---
name: preferences
description: Add, rename, remove or limit a category, and change currency, calendar (Persian or Gregorian), first day of the week, time zone or the amount to ask above. Also brings config.local.json up to date with Notion. Use for requests such as "add category Pets", "rename Fun to Entertainment", "start my week on Saturday" or "use the Gregorian calendar".
---

# Preferences

Notion holds the preferences, so the phone, Claude Code and the dashboard share them. `config.local.json` is a copy that the validation script reads. Change Notion first, then the copy. When they differ, Notion is right.

## Categories

One row per category in `notion.categories_source`, read through `notion.categories_view`: `Name`, `Monthly limit`, `Income only`. Entries link to these rows.

- **Add:** first check that no category means the same thing. Create the row, then add its name, link and `income_only` to `categories` in the config.
- **Rename:** change `Name` on the row, then the name in the config. Every entry follows. Never create a second row for a rename.
- **Limit:** set `Monthly limit`. Empty means no limit.
- **Remove:** count the entries that link to it. If there are any, ask which category they should move to, and move them. Confirm, delete the row, and remove it from the config.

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

Every amount is saved in one currency. Before changing it, count the entries. If there are any, ask whether to convert them. Toman to rial is times 10. For any other pair, ask the user for the rate. Convert entries and monthly limits together, and change `smallest_amount`, `ask_above`, `amount_notes` and the amount rules on the Notion page to match. If the user does not want to convert, do not change the currency: old and new amounts would be added up as if they were the same.

## Bring the config up to date

Read `notion.categories_view` and `notion.settings_view` in view mode, and correct `currency`, `calendar`, `week_starts_on`, `timezone`, `smallest_amount`, `ask_above` and `categories` in `config.local.json`. Say what changed, or nothing if nothing did.
