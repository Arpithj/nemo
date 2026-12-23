import secrets
import sqlite3
from pathlib import Path

from flask import current_app, g

DB_FILE = Path(__file__).resolve().parent.parent / "nemo.db"
SCHEMA_FILE = Path(__file__).with_name("schema.sql")


def connect(path):
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def create_tables(con):
    con.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))


def get_db():
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_db(_error=None):
    con = g.pop("db", None)
    if con is not None:
        con.close()


def add_item(con, **item):
    code = secrets.token_hex(4).upper()
    cursor = con.execute(
        """INSERT INTO items (kind, title, category, place, happened_on,
                              description, contact, code, reported_on)
           VALUES (:kind, :title, :category, :place, :happened_on,
                   :description, :contact, :code, :reported_on)""",
        {**item, "code": code},
    )
    return cursor.lastrowid, code
