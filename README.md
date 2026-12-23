# Personal AI accountant

Tell Claude what you spent. It keeps a clean record in your own Notion, answers questions about it, writes a monthly report, and shows a dashboard.

- **Log by typing, by voice or with a receipt photo:** "taxi 12, groceries 64, and I got my salary, 3,100"
- **Your own categories and settings:** "Add category Pets", "rename Fun to Entertainment", "start my week on Saturday". They live in two Notion tables, so you can also edit them there.
- **Persian and Gregorian calendars:** choose which one your months follow. Dates show in both.
- **Clean data:** a script checks every entry before it is saved. A wrong category, a missing amount or a future date is stopped. An unusually large amount needs your OK.
- **Ask anything:** "How much did I spend on eating out since October?"
- **Monthly report:** what changed, what stands out, and suggestions based on your own numbers.
- **Dashboard:** a private page that reads your Notion each time you open it.

Your data stays in your Notion. This repository holds no personal data, and your settings file is ignored by git.

[See the website](https://mohammadsalim13.github.io/personal-ai-accountant/) or [try the dashboard with sample data](https://mohammadsalim13.github.io/personal-ai-accountant/demo/#demo).

## Set up

You need [Claude Code](https://claude.com/claude-code), Python 3.9 or later, and a Notion account.

1. In claude.ai, open Settings, then Connectors, and connect **Notion**.
2. Clone this repository and start Claude Code in it:

   ```sh
   git clone https://github.com/MohammadSalim13/personal-ai-accountant.git
   cd personal-ai-accountant
   claude
   ```

3. Type `/setup`. Claude asks for your currency, calendar, time zone and categories, then creates the databases, or links ones you already have.

## Use

| Say | What happens |
|---|---|
| "Lunch 14, paid by card" | Saves the entry |
| "Change the last taxi to 15" | Fixes it |
| A photo of a receipt and "add this" | Saves the total, with the shop and date |
| "Set a limit of 300 for eating out" | Saves a monthly limit |
| "Add category Pets", "rename Fun to Entertainment" | Changes your categories, on old entries too |
| "Use the Persian calendar", "start my week on Saturday" | Changes your settings |
| `/monthly-report` | Writes the report and saves it in Notion |
| `/check-data` | Finds incomplete, wrong or repeated entries |
| `/dashboard` | Publishes your dashboard and gives you the link |

### On your phone

Setup puts the same rules on your Notion page. In the Claude app, with Notion connected, say: "Follow the rules on my My Finance page and add lunch, 14." The checking script does not run there, so run `/check-data` now and then.

## How it works

| File | Purpose |
|---|---|
| `CLAUDE.md`, `RULES.md` | How the accountant behaves |
| `scripts/validate.py` | Checks each entry before it reaches Notion |
| `scripts/periods.py` | Works out weeks and months in both calendars |
| `.claude/skills/` | Setup, preferences, report, data check and dashboard |
| `dashboard/index.html` | The dashboard template |
| `site/` | The website. A push to `main` publishes it with the sample dashboard |
| `config.example.json` | Settings and categories to start from |

On Notion's free plan, large questions can run into a limit on queries that refills within the hour. Saving entries and the dashboard do not use it.

Run the tests with `python3 -m unittest discover scripts`.
To see the dashboard with sample data, open `dashboard/index.html#demo` in a browser.
