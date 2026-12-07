import sqlite3
import json
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent.parent / "privacy_guard.db"


def init_db():
    """Create the scan table and add breach columns to older project databases."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            identifier TEXT,
            risk_score INTEGER,
            risk_level TEXT,
            findings TEXT,
            recommendations TEXT,
            created_at TEXT,
            breach_status TEXT DEFAULT 'not_checked',
            breach_count INTEGER DEFAULT 0,
            breach_names TEXT DEFAULT '[]'
        )
    """)

    # Migrate an existing scans table created by the earlier prototype.
    existing_columns = {
        row[1] for row in conn.execute("PRAGMA table_info(scans)").fetchall()
    }
    migrations = [
        ("breach_status", "TEXT DEFAULT 'not_checked'"),
        ("breach_count", "INTEGER DEFAULT 0"),
        ("breach_names", "TEXT DEFAULT '[]'"),
    ]
    for column_name, column_definition in migrations:
        if column_name not in existing_columns:
            conn.execute(
                "ALTER TABLE scans ADD COLUMN " + column_name + " " + column_definition
            )

    conn.commit()
    conn.close()


def save_scan(identifier, result):
    breach = result.get("breach_check", {}) or {}
    breach_names = breach.get("breaches", []) or []

    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.execute("""
        INSERT INTO scans (
            identifier, risk_score, risk_level, findings,
            recommendations, created_at, breach_status,
            breach_count, breach_names
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        identifier,
        int(result.get("score", 0)),
        result.get("level", "LOW"),
        json.dumps(result.get("findings", [])),
        json.dumps(result.get("recommendations", [])),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        breach.get("status", "not_checked"),
        len(breach_names),
        json.dumps(breach_names),
    ))

    scan_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return scan_id


def get_recent_scans():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM scans ORDER BY id DESC LIMIT 20"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]
