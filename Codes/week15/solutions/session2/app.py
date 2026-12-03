"""Week 15 session 2 lab solution (copy over examples/korea_market_api), the easier API:
the stock page also shows the close in dollars (Frankfurter), cached like the revenue.

Web app: the week 14 pages plus yearly revenue from SEC EDGAR.

Starts from the week 14 session 2 lab solution (the delete button). Rules stay in logic.py;
api_client.py is the only module that talks to the network. In data/prices.csv, KT (030200),
which also reports to the SEC, takes NAVER's place; the counts stay the same.
Run (from this folder, inside the virtual environment):
    python3 main.py --import-csv data/prices.csv     # once: fill data/market.db
    cp .env.example .env                             # then put your name and e-mail in .env
    flask --app app run --debug                      # http://127.0.0.1:5000/stock/030200
"""
from contextlib import closing
from datetime import datetime
from pathlib import Path
import sqlite3
from flask import Flask, redirect, render_template, request, url_for
from api_client import (CIKS, YEAR, RateError, SecError, fetch_rate,
                        fetch_revenue)
from logic import MARKETS, analyze, change_pct, parse_row, summarize
from storage import (connect, delete_quote, find_quote, init_db,
                     insert_quote, load_quotes, load_rate, load_revenue,
                     save_rate, save_revenue)

BASE = Path(__file__).resolve().parent
app = Flask(__name__)
app.config["DATABASE"] = BASE / "data/market.db"
NO_DATA = "데이터 없음"
REFUSED = (ValueError, sqlite3.IntegrityError)   # bad input: 400, nothing saved


def open_db():
    """One connection per request: open it here, close it in the view."""
    con = connect(app.config["DATABASE"])
    init_db(con)
    return con


def now():
    """Local time to the second: when a value was fetched."""
    return datetime.now().isoformat(timespec="seconds")


def revenue_for(con, code, year=YEAR):
    """SQLite first, then the SEC, else None."""
    cik = CIKS.get(code)
    if cik is None:
        return None               # not at the SEC
    saved = load_revenue(con, code, year)
    if saved is not None:
        return saved              # stored: no call
    try:
        won = fetch_revenue(cik, year, timeout=3)
    except SecError as error:
        app.logger.warning("no revenue: %s", error)
        return None               # page says why
    save_revenue(con, code, year, won, now())
    return load_revenue(con, code, year)


def rate_for(con, day):
    """Lab B: the day's rate, SQLite first, then Frankfurter; None if neither."""
    saved = load_rate(con, day)
    if saved is not None:
        return saved              # stored: no call
    try:
        usd_krw = fetch_rate(day, timeout=3)
    except RateError as error:
        app.logger.warning("no rate: %s", error)
        return None               # won only
    save_rate(con, day, usd_krw, now())
    return load_rate(con, day)


# Ranking page: ?market= chooses the market; unknown -> 400 (week 14 lab B).
@app.route("/")
def index():
    market = request.args.get("market", "ALL")
    if market not in MARKETS:
        return f"Unknown market: {market}", 400
    with closing(open_db()) as con:
        quotes = load_quotes(con, market)
    rows = analyze(quotes, market)
    day = quotes[0]["date"] if quotes else NO_DATA
    return render_template(
        "index.html", rows=rows, market=market,
        summary=summarize(rows), day=day, markets=MARKETS)


@app.route("/stock/<code>")
def stock(code):
    """Detail page for one stock; 404 when the code is not stored."""
    with closing(open_db()) as con:
        quote = find_quote(con, code)
        revenue = rate = None
        if quote is not None:
            revenue = revenue_for(con, code)
            rate = rate_for(con, quote["date"])   # lab B
    if quote is None:
        return render_template("not_found.html", code=code), 404
    change = change_pct(quote["previous_close"], quote["close"])
    return render_template(
        "stock.html", quote=quote, change=change,
        revenue=revenue, at_sec=code in CIKS, rate=rate)


def add_page(form, error=None):
    """The add form, filled with what the reader typed."""
    return render_template("add.html", form=form, error=error,
                           markets=MARKETS[1:])


# Add form. GET shows it; POST checks, saves, redirects.
@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "GET":
        return add_page({})
    form = request.form.to_dict()
    try:
        quote = parse_row(form)
        with closing(open_db()) as con:
            stored = load_quotes(con)
            analyze(stored + [quote], "ALL")
            insert_quote(con, quote)
    except REFUSED as error:
        return add_page(form, error), 400
    page = url_for("stock", code=quote["code"])
    return redirect(page)


# A POST form on the stock page deletes the row, then redirects (week 14 lab B).
@app.route("/stock/<code>/delete", methods=["POST"])
def delete(code):
    with closing(open_db()) as con:
        deleted = delete_quote(con, code)
    if not deleted:
        return render_template("not_found.html", code=code), 404
    return redirect(url_for("index"))
