# Personal AI accountant

Tell Claude what you spent. It keeps a clean record in your own Notion, answers questions about it, writes a monthly report, and shows a dashboard.

- **Log by typing, by voice or with a receipt photo:** "taxi 12, groceries 64, and I got my salary, 3,100"
- **Your own categories and settings:** "Add category Pets", "rename Fun to Entertainment", "start my week on Saturday". They live in two Notion tables, so you can also edit them there.
- **Persian and Gregorian calendars:** choose which one your months follow. Dates show in both.
- **Clean data:** on your computer, a script checks every entry before it is saved. A wrong category, a missing amount or a future date is stopped. An unusually large amount needs your OK.
- **True totals:** a refund lowers what you spent, and cash you take out or lend is not counted as spending. When days are missing, Claude and the dashboard say so.
- **Shared bills and debts:** say who had what. Only your share counts as spending. Your friends' shares wait in a list of who owes whom until they pay you back.
- **Wallets, if you want them:** Claude keeps the balance of each, such as Card and Cash. Count one again whenever you like, and Claude tells you how much the book had missed.
- **Tags, if you want them:** group entries across categories, such as Family, Friends or a trip. Claude takes the tag from your words, such as "dinner with Mom", and uses your default tag for everything else.
- **Rough amounts:** say "I spent about 200 this week, mostly on food". Claude saves what is still missing from that total and marks it as rough.
- **Ask anything:** "How much did I spend on eating out since October?"
- **Monthly report:** what changed, what stands out, and suggestions based on your own numbers.
- **Dashboard:** a private page that reads your Notion each time you open it.

This project is free. Claude and Notion have their own plans: see [Claude's](https://claude.com/pricing) and [Notion's](https://www.notion.com/pricing).

Your data stays in your Notion. This repository holds no personal data, and your settings file is ignored by git.

[See the website](https://mohammadsalim13.github.io/personal-ai-accountant/) or [try the dashboard with sample data](https://mohammadsalim13.github.io/personal-ai-accountant/demo/#demo).

## Set up

You need a computer once, for the setup. After that you can log from your phone too.

On the computer you need [Claude Code](https://claude.com/claude-code), Python 3.9 or later, and a Notion account.

1. In claude.ai, open Settings, then Connectors, and connect **Notion**.
2. Clone this repository and start Claude Code in it:

   ```sh
   git clone https://github.com/MohammadSalim13/personal-ai-accountant.git
   cd personal-ai-accountant
   claude
   ```

3. Type `/setup`. Claude asks for your currency, calendar, time zone and categories, then creates the databases, or links ones you already have.

**Already set up?** Get the new version with `git pull`, then type `/setup` again. It offers one update, asks before it adds anything, and changes no saved entry.

## Use

| Say | What happens |
|---|---|
| "Lunch 14, paid by card" | Saves the entry |
| "Change the last taxi to 15" | Fixes it |
| "I got 40 back for the shoes" | Finds the shoes and saves a refund, so you spent less on shopping |
| "Paid 92 by card. Ali's sandwich 25, Sara's 28, mine 30, and a soda for 9 we shared" | Saves 33 as your spending. Ali owes you 28 and Sara 31 |
| "Paid 90 for me, Ali and Sara" | Shares it equally |
| "Sara gave me 20", "Sara paid me back" | Lowers what Sara owes by 20, or to zero, and says what is left |
| "Forget what Ali owes me" | Counts it as your spending, and Ali owes nothing |
| "Move 100 from the card to cash" | Changes both wallets. It is not spending |
| "The card has 1,400 now" | Sets the balance from today, and says how much is unexplained |
| "Dinner with Mom 40" | Saves it under Eating out with your tag Family |
| "Tag everything Shiraz until the trip is over" | Uses that tag instead of your default one until you say so |
| "How much does Ali owe me?", "How much do I have a day until the 10th?", "What did Shiraz cost me?" | Tells you, from the entries you saved |
| "I took 100 out in cash", "I lent Ali 50" | Saves it without counting it as spending |
| "I spent about 200 this week, mostly on food" | Saves what is still missing from that total, as a rough amount |
| A photo of a receipt and "add this" | Saves the total, with the shop and date |
| "Set a limit of 300 for eating out" | Saves a monthly limit |
| "Add category Pets", "rename Fun to Entertainment" | Changes your categories, on old entries too |
| "Use wallets", "use tags", "make Cash my default wallet" | Turns them on or changes them |
| "Use the Persian calendar", "start my week on Saturday" | Changes your settings |
| `/monthly-report` | Writes the report and saves it in Notion |
| `/check-data` | Finds incomplete, wrong or repeated entries |
| `/dashboard` | Publishes your dashboard and gives you the link |

### On your phone

Setup writes the rules on your Notion page and ends with a short text. In the Claude app, make a project called "Money", paste the text into its instructions, and log in that project. This is needed once.

No script checks entries on the phone. Claude goes through the list on your Notion page instead, and can miss something. Say "check this month" now and then, on the phone or the computer. Splitting a bill, wallets and tags work there too, but the first wallet and the first tag are added on the computer.

### A second book, such as a shop

Keep a shop apart from your own money. Clone this repository again into another folder and run `/setup` there:

```sh
git clone https://github.com/MohammadSalim13/personal-ai-accountant.git my-shop
```

Setup asks for the book's name and what belongs in it. The shop then has its own Notion page, phone project and dashboard.

You can paste one mixed list into the shop's book. Claude saves the shop's entries and gives you the private ones back as text, to paste into your own book. One chat cannot save to both.

For an accountant, share only the shop's Notion page. Notion can also export the entries as CSV.

## How it works

| File | Purpose |
|---|---|
| `CLAUDE.md`, `RULES.md`, `rules/` | How the accountant behaves |
| `scripts/validate.py` | Checks each entry before it reaches Notion |
| `scripts/split.py` | Shares a bill so that the parts always add up |
| `scripts/periods.py` | Works out weeks and months in both calendars |
| `.claude/skills/` | Setup, preferences, report, data check and dashboard |
| `dashboard/index.html` | The dashboard template |
| `site/` | The website. A push to `main` publishes it with the sample dashboard |
| `config.example.json` | Settings and categories to start from |

On Notion's free plan, large questions can run into a limit on queries that refills within the hour. The dashboard never uses it, and saving entries rarely does.

Run the tests with `python3 -m unittest discover scripts`.
To see the dashboard with sample data, open `dashboard/index.html#demo` in a browser.
