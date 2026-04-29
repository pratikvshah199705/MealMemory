import sqlite3
from datetime import datetime

DB = "mealmemory.db"


def _conn():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init():
    with _conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS recipe_history (
                id         INTEGER PRIMARY KEY,
                name       TEXT NOT NULL,
                cuisine    TEXT,
                time_min   INTEGER,
                chosen_at  TEXT DEFAULT (datetime('now'))
            )
        """)


def save_recipe(name, cuisine, time_min):
    with _conn() as conn:
        conn.execute(
            "INSERT INTO recipe_history (name, cuisine, time_min) VALUES (?, ?, ?)",
            (name, cuisine, time_min),
        )


def get_recent(limit=10):
    with _conn() as conn:
        return [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM recipe_history ORDER BY chosen_at DESC LIMIT ?",
                (limit,),
            )
        ]


def build_preference_summary():
    recent = get_recent(10)
    if not recent:
        return ""
    cuisines = [r["cuisine"] for r in recent if r["cuisine"]]
    avg_time = sum(r["time_min"] for r in recent if r["time_min"]) // max(
        len([r for r in recent if r["time_min"]]), 1
    )
    names = [r["name"] for r in recent[:5]]
    summary = "User's recent recipe history: {}. ".format(", ".join(names))
    if cuisines:
        from collections import Counter
        top = Counter(cuisines).most_common(2)
        summary += "Preferred cuisines: {}. ".format(", ".join(c for c, _ in top))
    if avg_time:
        summary += "Average preferred cook time: {} minutes.".format(avg_time)
    return summary
