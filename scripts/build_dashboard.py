#!/usr/bin/env python3
"""Write dashboard/build/index.html: the dashboard linked to the Notion views in config.local.json."""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
config = json.loads((ROOT / "config.local.json").read_text(encoding="utf-8"))
notion, book = config["notion"], config.get("book", "")
settings = {key: notion[key] for key in ("connector", "expenses_view", "categories_view", "settings_view")}
for key, value in settings.items():
    if not value:
        raise SystemExit(f"notion.{key} is empty in config.local.json. Run the setup skill first.")
page = (ROOT / "dashboard/index.html").read_text(encoding="utf-8")
# Parts that a book may not use. Without a link the page never asks Notion for them.
settings.update({key: notion[key] for key in ("people_view", "loans_view", "wallets_view", "tags_view") if notion.get(key)})
if book:  # a second book, such as a shop, carries its name so the two are not mixed up
    settings["book"] = book
    page = page.replace("<title>My money</title>", f"<title>{html.escape(book)}</title>", 1)
block = json.dumps(settings).replace("<", "\\u003c")
page, count = re.subn(
    r'(<script id="config" type="application/json">).*?(</script>)', lambda m: m[1] + block + m[2], page
)
if count != 1:
    raise SystemExit("dashboard/index.html must have exactly one config block.")
target = ROOT / "dashboard/build/index.html"
target.parent.mkdir(exist_ok=True)
target.write_text(page, encoding="utf-8")
print(target)
