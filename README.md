# Support Ticket & Help-Content Gap Tracker

A small full-stack web app that models a simplified customer-support
workflow: logging tickets, tracking resolution time, and — the
distinctive part — automatically flagging **help-content gaps**:
issue categories customers keep contacting support about that have
**no matching FAQ/help article yet**.

Built with **Python, Flask, and SQLite**.

## Why this project

Most "support" projects online are chatbots or generic CRUD apps.
This one is built around the actual day-to-day of a support role:

- Log a ticket the way an agent would during/after a call, chat, or email.
- Resolve it, and the app tracks resolution time automatically.
- The dashboard shows average resolution time **per issue category**,
  the same kind of metric a team lead reviews weekly.
- The **Content Gap Report** cross-references ticket categories
  against the existing FAQ library and ranks uncovered categories by
  ticket volume — this is the report a support agent would hand to a
  content/documentation team so they know what to write next.

## Features

| Page | What it does |
|---|---|
| `/` Dashboard | Total & open ticket counts, average resolution time by category, recent ticket feed |
| `/tickets` | Full ticket list with a one-click "Resolve" action |
| `/tickets/new` | Form to log a new ticket (customer, channel, category, description) |
| `/content-gaps` | Ranks issue categories with no FAQ article, plus a list of existing FAQ coverage |

## Project structure

```
support_tracker/
├── app.py                # Flask routes + SQLite queries
├── seed_data.py          # Optional: populates demo data
├── requirements.txt
├── templates/
│   ├── base.html          # Shared layout + nav
│   ├── dashboard.html
│   ├── tickets.html
│   ├── new_ticket.html
│   └── content_gaps.html
└── static/
    └── style.css
```

## How it works (technical notes)

- **Database**: two tables in SQLite — `tickets` (id, customer_name,
  channel, category, description, status, created_at, resolved_at)
  and `faq_articles` (id, category, title). No ORM is used; raw SQL
  via `sqlite3` keeps the queries transparent.
- **Resolution time** is computed in SQL with
  `(julianday(resolved_at) - julianday(created_at)) * 24`, averaged
  per category with `GROUP BY`.
- **Gap detection** is a `LEFT JOIN` from `tickets` to `faq_articles`
  on `category`, filtered to `WHERE f.id IS NULL` — categories with
  tickets but no matching FAQ row. This is the same pattern used for
  "find orders with no matching shipment" type reports in real
  systems.
- No JavaScript framework — server-rendered Jinja2 templates, kept
  intentionally simple so every part of the app is easy to explain
  line by line in an interview.

## Running it locally

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python app.py                   # first run creates support_tracker.db
# Ctrl+C, then optionally:
python seed_data.py             # adds ~9 sample tickets so the dashboard isn't empty

python app.py
# open http://127.0.0.1:5000
```

## Possible extensions

- Add agent login and assign tickets per agent
- Auto-suggest an existing FAQ article when a ticket category matches one
- Export the content-gap report as CSV for the content team
- Add a simple SLA timer that flags tickets open > 24 hours

## Author

Jawahar Kanth J — B.Tech IT, Mailam Engineering College
