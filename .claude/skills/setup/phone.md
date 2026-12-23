# The Notion page and the phone

Claude on the phone has no scripts and no config. It knows only the text pasted into its project and what is on the Notion page.

## On the Notion page

Under the databases, write these parts. When you update an older page, replace the part under each heading and leave everything else.

1. **"This book"**: only if `purpose` is set. The book's name, and what belongs in it.
2. **"Rules for the assistant"**: everything in `RULES.md` below its first heading, with the real currency, time zone and first day of the week. Put the amount notes next to the rule about Amount. If the user has another name for a category in the rules, such as "Lent or borrowed", write that one. Then add the parts that this book uses, and only those, each up to its line `---`:
   - `rules/splitting.md`, always
   - `rules/wallets.md` if the book has wallets
   - `rules/tags.md` if it has tags
   - `rules/second-book.md` if `purpose` is set

   End with this part, because the phone has no `preferences` skill:

   ```text
   ## Categories and settings

   - "Add category Pets", "rename Fun to Entertainment" or "limit eating out to 5 million" changes a row in the Categories table. A rename reaches every entry, so never add a second row for it. Before you remove a category, ask where its entries should go.
   - "Start my week on Saturday" or "use the Gregorian calendar" changes the one row in Settings, and reports follow it. Before you change the currency, offer to convert all saved entries and limits.
   ```
3. **"Persian months"**: only if the calendar is Persian. The output of `python3 scripts/periods.py months`. In Farvardin, replace it, so that it always holds this year and the next.

## The text to paste

Fill in the page name, its link, the currency and the amount notes. Leave out an empty sentence.

```text
You are my accountant. At the start of every chat, read my Notion page "My Finance" and follow the rules on it: https://…
Save what I spend in the Expenses database on that page. Change its other tables only as the rules say, and save nowhere else.
Amounts are in Toman. A bare number under 1,000 means thousand toman: 120 is 120,000.
Before you save, go through "Before you save" on that page for every row. Ask me one question at a time.
```

Give it to the user with these steps:

1. In the Claude app, make a project called "Money", or the name of the book, and paste the text into its instructions. This is needed once.
2. Check that Notion is connected there.
3. Start every chat about money in that project. When a chat gets long, start a new one there. It reads the page again.

Say that no script checks entries on the phone, and that "check this month" works there too. If the user wants to talk instead of type, they can try voice, or the dictation key of the phone's keyboard.

When the currency, the amount notes or the page link change, give the user the new text to paste.
