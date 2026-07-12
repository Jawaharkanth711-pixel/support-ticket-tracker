"""
Optional helper: populates the database with realistic sample tickets
so the dashboard and content-gap report aren't empty on first run.
Run once, after app.py has created the database:

    python app.py            # creates support_tracker.db (Ctrl+C after it starts)
    python seed_data.py      # adds sample tickets
"""

import sqlite3
from datetime import datetime, timedelta
import random

from app import DB_PATH, init_db

SAMPLE_TICKETS = [
    ("Anita Sharma", "voice", "Login Issue", "Customer unable to log in after password change.", 2.5),
    ("Ravi Kumar", "chat", "Login Issue", "OTP not received during login.", 1.0),
    ("Priya Menon", "email", "Billing Query", "Invoice shows an extra charge.", 6.0),
    ("Suresh Iyer", "voice", "App Crash", "App crashes when opening reports tab.", 4.0),
    ("Divya Rao", "chat", "App Crash", "App freezes on the dashboard screen.", None),  # still open
    ("Karthik N", "voice", "Password Reset", "Reset link expired before use.", 0.5),
    ("Meena S", "email", "Feature Request", "Asked about dark mode availability.", None),  # still open
    ("Arjun Das", "chat", "App Crash", "Crash on export to PDF.", 3.5),
    ("Lakshmi V", "voice", "Login Issue", "Account locked after multiple attempts.", 1.5),
]


def seed():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    now = datetime.utcnow()
    for customer, channel, category, description, resolve_after_hours in SAMPLE_TICKETS:
        created = now - timedelta(hours=random.randint(5, 72))
        resolved = None
        status = "open"
        if resolve_after_hours is not None:
            resolved = (created + timedelta(hours=resolve_after_hours)).isoformat(timespec="seconds")
            status = "resolved"

        conn.execute(
            """
            INSERT INTO tickets (customer_name, channel, category, description, status, created_at, resolved_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (customer, channel, category, description, status, created.isoformat(timespec="seconds"), resolved),
        )

    conn.commit()
    conn.close()
    print(f"Seeded {len(SAMPLE_TICKETS)} sample tickets.")


if __name__ == "__main__":
    seed()
