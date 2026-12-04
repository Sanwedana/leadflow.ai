"""SQLite storage and simple, explainable lead prioritization."""

from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path
import re
import sqlite3
import os


DATABASE_NAME = Path(
    os.environ.get("LEADFLOW_DATABASE_PATH", Path(__file__).resolve().parent / "leads.db")
)


@contextmanager
def get_connection():
    connection = sqlite3.connect(DATABASE_NAME)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def create_database():
    """Create the leads table and safely add new columns to existing data."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT,
                query TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(leads)").fetchall()
        }
        if "lead_status" not in columns:
            connection.execute(
                "ALTER TABLE leads ADD COLUMN lead_status TEXT NOT NULL DEFAULT 'Warm'"
            )
        connection.execute(
            "UPDATE leads SET lead_status = 'Warm' "
            "WHERE lead_status IS NULL OR lead_status NOT IN ('Hot', 'Warm', 'Cold')"
        )


def classify_lead(query):
    """Classify buying intent from enquiry wording using transparent rules."""
    text = re.sub(r"\s+", " ", (query or "").lower())
    hot_signals = (
        r"\b(urgent|urgently|asap|immediately|ready to (buy|start|proceed)|"
        r"quote|quotation|pricing|purchase|book|schedule a demo|this week)\b"
    )
    cold_signals = (
        r"\b(just browsing|just looking|no rush|not ready|maybe later|"
        r"just researching|not interested|for next year)\b"
    )
    if re.search(hot_signals, text):
        return "Hot"
    if re.search(cold_signals, text):
        return "Cold"
    return "Warm"


def save_lead(name, email, phone="", query=""):
    status = classify_lead(query)
    with get_connection() as connection:
        connection.execute(
            """INSERT INTO leads (name, email, phone, query, lead_status)
               VALUES (?, ?, ?, ?, ?)""",
            (name, email, phone, query, status),
        )
    return status


def get_all_leads(limit=100):
    with get_connection() as connection:
        if limit is None:
            rows = connection.execute(
                "SELECT * FROM leads ORDER BY datetime(created_at) DESC, id DESC"
            ).fetchall()
        else:
            rows = connection.execute(
                "SELECT * FROM leads ORDER BY datetime(created_at) DESC, id DESC LIMIT ?",
                (max(1, int(limit)),),
            ).fetchall()
    return rows


def get_dashboard_stats():
    today = date.today()
    first_day = today - timedelta(days=6)
    labels = [(first_day + timedelta(days=offset)).strftime("%b %d") for offset in range(7)]
    activity = { (first_day + timedelta(days=offset)).isoformat(): 0 for offset in range(7) }

    with get_connection() as connection:
        total = connection.execute("SELECT COUNT(*) FROM leads").fetchone()[0]
        counts = {
            row["lead_status"]: row["count"]
            for row in connection.execute(
                "SELECT lead_status, COUNT(*) AS count FROM leads GROUP BY lead_status"
            ).fetchall()
        }
        daily_rows = connection.execute(
            """SELECT date(created_at) AS day, COUNT(*) AS count
               FROM leads WHERE date(created_at) >= ? GROUP BY date(created_at)""",
            (first_day.isoformat(),),
        ).fetchall()
        for row in daily_rows:
            if row["day"] in activity:
                activity[row["day"]] = row["count"]

    daily_counts = [activity[(first_day + timedelta(days=offset)).isoformat()] for offset in range(7)]
    return {
        "total": total,
        "new": sum(daily_counts),
        "hot": counts.get("Hot", 0),
        "warm": counts.get("Warm", 0),
        "cold": counts.get("Cold", 0),
        "labels": labels,
        "daily_counts": daily_counts,
    }
