import sqlite3
from config import DATABASE_PATH

def get_connection():
    return sqlite3.connect(DATABASE_PATH, check_same_thread=False)

def init_db():
    with get_connection() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_name TEXT,
            source_filename TEXT,
            fit_score REAL,
            evidence_coverage REAL,
            payload TEXT
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS sent_emails (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_name TEXT,
            recipient TEXT,
            subject TEXT,
            sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")

def save_evaluations(evaluations):
    with get_connection() as con:
        for ev in evaluations:
            con.execute("DELETE FROM evaluations WHERE source_filename = ?", (ev.source_filename,))
            con.execute(
                "INSERT INTO evaluations(candidate_name,source_filename,fit_score,evidence_coverage,payload) VALUES(?,?,?,?,?)",
                (ev.candidate_name, ev.source_filename, ev.fit_score, ev.evidence_coverage, ev.model_dump_json())
            )

def load_evaluations():
    from models.evaluation import CandidateEvaluation
    with get_connection() as con:
        rows = con.execute("SELECT payload FROM evaluations ORDER BY fit_score DESC").fetchall()
    return [CandidateEvaluation.model_validate_json(row[0]) for row in rows]

def delete_evaluation(source_filename: str):
    with get_connection() as con:
        con.execute("DELETE FROM evaluations WHERE source_filename = ?", (source_filename,))

def clear_evaluations():
    with get_connection() as con:
        con.execute("DELETE FROM evaluations")

def log_sent_email(candidate_name: str, recipient: str, subject: str):
    with get_connection() as con:
        con.execute(
            "INSERT INTO sent_emails(candidate_name, recipient, subject) VALUES(?,?,?)",
            (candidate_name, recipient, subject),
        )

def load_sent_emails():
    with get_connection() as con:
        return con.execute(
            "SELECT candidate_name, recipient, subject, sent_at FROM sent_emails ORDER BY id DESC"
        ).fetchall()