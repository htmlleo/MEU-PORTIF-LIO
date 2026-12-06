import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "fox_boost.db"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS content (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            account_type TEXT NOT NULL,
            title TEXT NOT NULL,
            format TEXT NOT NULL DEFAULT 'Reel',
            notes TEXT DEFAULT ''
        )""")
        con.execute("""
        CREATE TABLE IF NOT EXISTS metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content_id INTEGER,
            date TEXT NOT NULL,
            account_type TEXT NOT NULL,
            title TEXT NOT NULL,
            format TEXT NOT NULL,
            views INTEGER DEFAULT 0,
            reach INTEGER DEFAULT 0,
            likes INTEGER DEFAULT 0,
            comments INTEGER DEFAULT 0,
            shares INTEGER DEFAULT 0,
            follows INTEGER DEFAULT 0,
            revenue REAL DEFAULT 0,
            source TEXT DEFAULT 'manual',
            FOREIGN KEY(content_id) REFERENCES content(id)
        )""")

def add_content(date, account_type, title, fmt, notes=""):
    with connect() as con:
        con.execute("INSERT INTO content(date,account_type,title,format,notes) VALUES(?,?,?,?,?)",
                    (date, account_type, title, fmt, notes))

def add_metric(row):
    with connect() as con:
        con.execute("""INSERT INTO metrics
        (content_id,date,account_type,title,format,views,reach,likes,comments,shares,follows,revenue,source)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""", row)

def all_metrics():
    with connect() as con:
        return con.execute("SELECT * FROM metrics ORDER BY date DESC, id DESC").fetchall()

def totals():
    with connect() as con:
        return con.execute("""
        SELECT COUNT(*) posts, COALESCE(SUM(views),0) views,
        COALESCE(SUM(reach),0) reach, COALESCE(SUM(likes),0) likes,
        COALESCE(SUM(comments),0) comments, COALESCE(SUM(shares),0) shares,
        COALESCE(SUM(follows),0) follows, COALESCE(SUM(revenue),0) revenue
        FROM metrics
        """).fetchone()

def top_content(limit=10):
    with connect() as con:
        return con.execute("""
        SELECT title, account_type, format, date, views, reach, likes, comments, shares, follows, revenue
        FROM metrics ORDER BY views DESC LIMIT ?
        """, (limit,)).fetchall()
