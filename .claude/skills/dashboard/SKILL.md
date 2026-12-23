---
name: dashboard
description: Publish or update the user's private money dashboard, a page that reads their Notion each time it opens. Use when the user asks for the dashboard, for its link, or to change or republish it.
---

# Dashboard

`dashboard/index.html` is the template and has no personal data. The published copy holds only Notion links and settings. It reads the amounts when it opens, with the viewer's own Notion access.

If the user only wants the link and `dashboard_slug` is set, get it with `get_artifact`.

To publish:

1. Run `python3 scripts/build_dashboard.py`. It writes `dashboard/build/index.html`.
2. Publish that file as `index.html` with `publish_files`: title "My money", or the name in `book` if there is one, icon "wallet". If `dashboard_slug` is set, pass it with the live `base_version`.
3. On the first publish, declare the connector with `declare_capabilities`, using the name in `notion.connector`:

   ```json
   {"mcp": {"servers": [{"server": "Notion", "tools": ["notion-query-data-sources"]}]}}
   ```

4. Save the slug as `dashboard_slug` in `config.local.json`, and give the user the link. The first time it opens, Claude asks them to allow Notion.

To see it with sample data, open `dashboard/index.html#demo` in a browser.
