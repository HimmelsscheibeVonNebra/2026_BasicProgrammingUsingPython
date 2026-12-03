"""The only module that talks to the network: yearly revenue from SEC EDGAR,
and (lab B, the easier API) the USD/KRW rate from Frankfurter.

Moved from week 15 session 1 (examples/api_basics/sec.py) with one change: the contact in
the User-Agent header comes from the environment (SEC_USER_AGENT), not from the code.
EDGAR needs no key; at most 10 requests per second. Data: SEC EDGAR.
"""
import os

import requests

URL = ("https://data.sec.gov/api/xbrl/"
       "companyconcept/CIK{cik:010d}/"
       "ifrs-full/Revenue.json")
YEAR = 2024                 # the latest full year the SEC has for these stocks (2026-11)
# Korean stocks that also report to the SEC: stock code -> CIK
CIKS = {"030200": 892450,   # KT
        "017670": 1015650,  # SK텔레콤
        "005490": 889132}   # POSCO홀딩스


class SecError(Exception):
    """No usable value: bad call or bad answer."""


def agent():
    """The User-Agent header the SEC asks for."""
    contact = os.environ.get("SEC_USER_AGENT")
    if not contact:
        raise SecError("set SEC_USER_AGENT first")
    return {"User-Agent": contact}


def check_revenue(data, year):
    """The year's revenue in won, or SecError."""
    try:
        facts = data["units"]["KRW"]
    except (TypeError, KeyError):
        raise SecError("no KRW values found")
    if not isinstance(facts, list):
        raise SecError("KRW values must be a list")
    frame = f"CY{year}"
    found = [f for f in facts if isinstance(f, dict)
             and f.get("frame") == frame]
    if not found:
        raise SecError(f"no revenue for {year}")
    won = found[0].get("val")
    if type(won) is not int or won <= 0:
        raise SecError("revenue must be an int > 0")
    return won


def fetch_revenue(cik, year, timeout=10):
    """Yearly revenue in won; SecError if none."""
    url = URL.format(cik=cik)
    try:
        r = requests.get(url, headers=agent(),
                         timeout=timeout)
        r.raise_for_status()
        data = r.json()
    except requests.RequestException as error:
        name = type(error).__name__
        raise SecError(f"call failed: {name}")
    return check_revenue(data, year)


# Lab B with the easier API: session 1's rates.py, moved unchanged
# (URL renamed RATE_URL). Frankfurter needs no key and no User-Agent.
RATE_URL = "https://api.frankfurter.dev/v2/rates"


class RateError(Exception):
    """No usable rate: bad call or bad answer."""


def check_rate(rows):
    """The KRW rate in rows, or RateError."""
    if not isinstance(rows, list) or not rows:
        raise RateError("no rate in the answer")
    row = rows[0]
    if not isinstance(row, dict):
        raise RateError("a row must be an object")
    if row.get("quote") != "KRW":
        raise RateError("the rate is not in KRW")
    rate = row.get("rate")
    number = type(rate) in (int, float)
    if not number or rate <= 0:
        raise RateError("rate must be a number > 0")
    return rate


def fetch_rate(day, timeout=10):
    """Won per dollar on day; RateError if none."""
    query = {"base": "USD", "quotes": "KRW",
             "date": day}
    try:
        r = requests.get(RATE_URL, params=query,
                         timeout=timeout)
        r.raise_for_status()
        rows = r.json()
    except requests.RequestException as error:
        name = type(error).__name__
        raise RateError(f"call failed: {name}")
    return check_rate(rows)
