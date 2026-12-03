"""SQLite storage, CSV import and atomic HTML output; all I/O lives here."""
import csv
import os
from pathlib import Path
import sqlite3
import tempfile
from logic import FIELDS, parse_row

SCHEMA = Path(__file__).resolve().parent / "schema.sql"
INSERT = """
    INSERT INTO quotes
    VALUES (?, ?, ?, ?, ?, ?, ?)
"""
SAVE_REVENUE = """
    INSERT INTO revenues VALUES (?, ?, ?, ?)
    ON CONFLICT (code, year) DO NOTHING
"""
SAVE_RATE = """
    INSERT INTO rates VALUES (?, ?, ?)
    ON CONFLICT (date) DO NOTHING
"""


def connect(path):
    """Open the database (":memory:" in tests) with rows readable by name."""
    if str(path) != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    return con


def init_db(con):
    """Create the quotes table if it is missing. Safe to call every run."""
    con.executescript(SCHEMA.read_text(encoding="utf-8"))


def replace_quotes(con, quotes):
    """Replace the whole snapshot in one transaction: all rows or none.

    quotes are typed dicts from parse_row(). A constraint failure raises
    sqlite3.IntegrityError and leaves the previous rows in place.
    """
    rows = [tuple(q[f] for f in FIELDS) for q in quotes]
    with con:
        con.execute("DELETE FROM quotes")
        con.executemany(INSERT, rows)


def load_quotes(con, market="ALL"):
    """Return stored quotes as dicts, in code order. Empty table -> [].

    market "KOSPI" or "KOSDAQ" lets SQL fetch only that market (week 13 lab B).
    analyze() still applies the rule; this only reduces the rows fetched.
    """
    if market == "ALL":
        query, values = "SELECT * FROM quotes ORDER BY code", ()
    else:
        query = "SELECT * FROM quotes WHERE market = ? ORDER BY code"
        values = (market,)
    return [dict(row) for row in con.execute(query, values)]


def find_quote(con, code):
    """Return the stored quote with this code as a dict, or None (week 14)."""
    row = con.execute("SELECT * FROM quotes WHERE code = ?", (code,)).fetchone()
    return None if row is None else dict(row)


def insert_quote(con, quote):
    """Add one validated quote in one transaction.

    The same date and code twice: IntegrityError.
    """
    row = tuple(quote[f] for f in FIELDS)
    with con:
        con.execute(INSERT, row)


def delete_quote(con, code):
    """Delete the stored quote with this code; return rows deleted (week 14 lab B)."""
    with con:
        cursor = con.execute("DELETE FROM quotes WHERE code = ?", (code,))
    return cursor.rowcount


def save_revenue(con, code, year, won, fetched):
    """Keep one checked revenue per stock and year.

    A second save for the same pair is ignored.
    """
    row = (code, year, won, fetched)
    with con:
        con.execute(SAVE_REVENUE, row)


def load_revenue(con, code, year):
    """The stored revenue: a dict, or None."""
    sql = ("SELECT * FROM revenues"
           " WHERE code = ? AND year = ?")
    row = con.execute(sql, (code, year)).fetchone()
    return None if row is None else dict(row)


def save_rate(con, day, usd_krw, fetched):
    """Keep one checked rate per day (lab B, the easier API).

    A second save for the same day is ignored.
    """
    row = (day, usd_krw, fetched)
    with con:
        con.execute(SAVE_RATE, row)


def load_rate(con, day):
    """The day's stored rate: a dict, or None."""
    sql = "SELECT * FROM rates WHERE date = ?"
    row = con.execute(sql, (day,)).fetchone()
    return None if row is None else dict(row)


def read_csv(path):
    """Read UTF-8(-BOM) CSV; reject malformed header/rows with ValueError.

    Missing or unreadable files raise OSError. Header-only files return [].
    (This was load_quotes() in the week 11 MVP.)
    """
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != FIELDS:
            raise ValueError("CSV header must be " + ",".join(FIELDS))
        quotes = []
        for number, row in enumerate(reader, start=2):
            try:
                quotes.append(parse_row(row))
            except ValueError as error:
                raise ValueError(f"CSV row {number}: {error}") from error
    return quotes


def write_html(path, html):
    """Replace output only after a complete UTF-8 write; raise OSError on failure."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                         dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(html)
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
