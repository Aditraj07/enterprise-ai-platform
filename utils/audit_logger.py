import sqlite3
from datetime import datetime

DB_PATH = "./audit_log.db"

def _get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with _get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                session_id TEXT,
                agent_name TEXT NOT NULL,
                action TEXT NOT NULL,
                input_data TEXT,
                output_data TEXT,
                doc_name TEXT,
                status TEXT DEFAULT 'success'
            )
        """)
        conn.commit()

def log_action(agent_name, action, input_data="", output_data="", doc_name="", session_id="", status="success"):
    init_db()
    with _get_conn() as conn:
        conn.execute("""
            INSERT INTO audit_log (timestamp, session_id, agent_name, action, input_data, output_data, doc_name, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (datetime.now().isoformat(), session_id, agent_name, action, str(input_data)[:2000], str(output_data)[:2000], doc_name, status))
        conn.commit()

def get_recent_logs(limit=50):
    init_db()
    with _get_conn() as conn:
        rows = conn.execute("SELECT * FROM audit_log ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [dict(row) for row in rows]
