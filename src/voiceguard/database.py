
import sqlite3
import json
from pathlib import Path
from contextlib import closing


DATABASE_PATH = Path("data/voiceguard.db")


def get_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=30
    )

    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA busy_timeout = 30000")

    return connection


def initialize_database():
    with closing(get_connection()) as connection:
        connection.execute("PRAGMA journal_mode = WAL")

        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS audit_reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    call_id TEXT NOT NULL UNIQUE,
                    status TEXT NOT NULL,
                    report_json TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)


def save_audit_report(report):
    save_audit_reports([report])


def save_audit_reports(reports):
    with closing(get_connection()) as connection:
        with connection:
            connection.executemany("""
                INSERT INTO audit_reports (
                    call_id, status, report_json
                )
                VALUES (?, ?, ?)
                ON CONFLICT(call_id) DO UPDATE SET
                    status = excluded.status,
                    report_json = excluded.report_json
            """, [
                (
                    report["call_id"],
                    report["status"],
                    json.dumps(report)
                )
                for report in reports
            ])


def get_audit_report(call_id):
    with closing(get_connection()) as connection:
        row = connection.execute("""
            SELECT report_json
            FROM audit_reports
            WHERE call_id = ?
        """, (call_id,)).fetchone()

    if row is None:
        return None

    return json.loads(row["report_json"])


def get_audit_reports(limit=20, offset=0):
    with closing(get_connection()) as connection:
        total = connection.execute("""
            SELECT COUNT(*) FROM audit_reports
        """).fetchone()[0]

        rows = connection.execute("""
            SELECT report_json
            FROM audit_reports
            ORDER BY id DESC
            LIMIT ? OFFSET ?
        """, (limit, offset)).fetchall()

    reports = [
        json.loads(row["report_json"])
        for row in rows
    ]

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "reports": reports
    }
