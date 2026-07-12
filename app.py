"""
Support Ticket & Help-Content Gap Tracker
------------------------------------------
A small Flask + SQLite app that mimics a simplified customer-support
workflow:

1. Agents log tickets (customer, channel, issue category, description).
2. Agents resolve tickets, which records resolution time.
3. The dashboard shows average resolution time per issue category.
4. The "Content Gaps" view flags issue categories that have tickets
   but NO matching FAQ/help article yet -- this is the piece that maps
   directly to "work closely with the technical content team to
   identify gaps in the help module."

Run with:
    pip install -r requirements.txt
    python app.py
Then open http://127.0.0.1:5000
"""

import sqlite3
from datetime import datetime
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for, flash

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "support_tracker.db"

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-in-production"


# ---------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create tables and seed a few FAQ categories if the DB is empty."""
    conn = get_db()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            channel TEXT NOT NULL,              -- voice / chat / email
            category TEXT NOT NULL,             -- e.g. "Login Issue"
            description TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'open', -- open / resolved
            created_at TEXT NOT NULL,
            resolved_at TEXT
        );

        CREATE TABLE IF NOT EXISTS faq_articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL
        );
        """
    )
    conn.commit()

    # Seed a couple of FAQ categories so the "gap" concept is visible
    # the first time the app runs.
    seeded = conn.execute("SELECT COUNT(*) AS c FROM faq_articles").fetchone()["c"]
    if seeded == 0:
        conn.executemany(
            "INSERT INTO faq_articles (category, title) VALUES (?, ?)",
            [
                ("Password Reset", "How to reset your password"),
                ("Billing Query", "Understanding your monthly invoice"),
            ],
        )
        conn.commit()
    conn.close()


# ---------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------
@app.route("/")
def dashboard():
    conn = get_db()

    total_tickets = conn.execute("SELECT COUNT(*) AS c FROM tickets").fetchone()["c"]
    open_tickets = conn.execute(
        "SELECT COUNT(*) AS c FROM tickets WHERE status = 'open'"
    ).fetchone()["c"]

    # Average resolution time (in hours) per category, resolved tickets only
    category_stats = conn.execute(
        """
        SELECT category,
               COUNT(*) AS ticket_count,
               AVG(
                 (julianday(resolved_at) - julianday(created_at)) * 24
               ) AS avg_hours
        FROM tickets
        WHERE status = 'resolved'
        GROUP BY category
        ORDER BY ticket_count DESC
        """
    ).fetchall()

    recent_tickets = conn.execute(
        "SELECT * FROM tickets ORDER BY created_at DESC LIMIT 8"
    ).fetchall()

    conn.close()
    return render_template(
        "dashboard.html",
        total_tickets=total_tickets,
        open_tickets=open_tickets,
        category_stats=category_stats,
        recent_tickets=recent_tickets,
    )


@app.route("/tickets")
def tickets():
    conn = get_db()
    all_tickets = conn.execute(
        "SELECT * FROM tickets ORDER BY created_at DESC"
    ).fetchall()
    conn.close()
    return render_template("tickets.html", tickets=all_tickets)


@app.route("/tickets/new", methods=["GET", "POST"])
def new_ticket():
    if request.method == "POST":
        conn = get_db()
        conn.execute(
            """
            INSERT INTO tickets (customer_name, channel, category, description, status, created_at)
            VALUES (?, ?, ?, ?, 'open', ?)
            """,
            (
                request.form["customer_name"],
                request.form["channel"],
                request.form["category"],
                request.form["description"],
                datetime.utcnow().isoformat(timespec="seconds"),
            ),
        )
        conn.commit()
        conn.close()
        flash("Ticket logged.", "success")
        return redirect(url_for("tickets"))

    return render_template("new_ticket.html")


@app.route("/tickets/<int:ticket_id>/resolve", methods=["POST"])
def resolve_ticket(ticket_id):
    conn = get_db()
    conn.execute(
        "UPDATE tickets SET status = 'resolved', resolved_at = ? WHERE id = ?",
        (datetime.utcnow().isoformat(timespec="seconds"), ticket_id),
    )
    conn.commit()
    conn.close()
    flash("Ticket marked resolved.", "success")
    return redirect(url_for("tickets"))


@app.route("/content-gaps")
def content_gaps():
    """
    A 'content gap' is an issue category that customers are opening
    tickets about but which has no FAQ/help article yet. Sorted by
    ticket volume so the highest-impact gaps surface first -- this is
    the report a support agent would hand to the content team.
    """
    conn = get_db()
    gaps = conn.execute(
        """
        SELECT t.category, COUNT(*) AS ticket_count
        FROM tickets t
        LEFT JOIN faq_articles f ON f.category = t.category
        WHERE f.id IS NULL
        GROUP BY t.category
        ORDER BY ticket_count DESC
        """
    ).fetchall()
    covered = conn.execute("SELECT * FROM faq_articles ORDER BY category").fetchall()
    conn.close()
    return render_template("content_gaps.html", gaps=gaps, covered=covered)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
