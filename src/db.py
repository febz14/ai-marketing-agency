import hashlib
import hmac
import os
import secrets
import sqlite3
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
DB = ROOT / "data" / "agency.db"


def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c


def hash_pw(password, salt=None):
    salt = salt or secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 200_000).hex()
    return f"{salt}${h}"


def check_pw(password, stored):
    salt = stored.split("$")[0]
    return hmac.compare_digest(hash_pw(password, salt), stored)


def init_db():
    with conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY, username TEXT UNIQUE,
            password_hash TEXT, role TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS campaigns(
            id INTEGER PRIMARY KEY, username TEXT, brief TEXT, n INTEGER,
            created TEXT, approved INTEGER, report TEXT)""")
        for name, role, var in [("admin", "admin", "ADMIN_PASSWORD"),
                                ("analyst", "analyst", "ANALYST_PASSWORD")]:
            pw = os.getenv(var)
            if not pw:
                raise RuntimeError(f"{var} is missing in the .env file.")
            c.execute("INSERT OR IGNORE INTO users(username, password_hash, role) VALUES(?,?,?)",
                      (name, hash_pw(pw), role))


def login(username, password):
    with conn() as c:
        row = c.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    if row and check_pw(password, row["password_hash"]):
        return row["role"]
    return None


def add_user(username, password, role):
    with conn() as c:
        c.execute("INSERT INTO users(username, password_hash, role) VALUES(?,?,?)",
                  (username, hash_pw(password), role))


def delete_user(username):
    with conn() as c:
        c.execute("DELETE FROM users WHERE username=? AND username NOT IN ('admin','analyst')",
                  (username,))


def list_users():
    with conn() as c:
        return [dict(r) for r in c.execute("SELECT id, username, role FROM users")]


def save_campaign(username, brief, n, approved, report):
    with conn() as c:
        c.execute("INSERT INTO campaigns(username, brief, n, created, approved, report) "
                  "VALUES(?,?,?,?,?,?)",
                  (username, brief, n, datetime.now().strftime("%Y-%m-%d %H:%M"),
                   int(approved), report))


def list_campaigns(username=None):
    with conn() as c:
        if username:
            rows = c.execute("SELECT * FROM campaigns WHERE username=? ORDER BY id DESC", (username,))
        else:
            rows = c.execute("SELECT * FROM campaigns ORDER BY id DESC")
        return [dict(r) for r in rows]


if __name__ == "__main__":
    init_db()
    print("users:", len(list_users()))
    print("admin login ok:", login("admin", os.getenv("ADMIN_PASSWORD")) == "admin")