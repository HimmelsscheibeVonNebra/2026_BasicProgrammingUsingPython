"""Week 15 session 1: ask SEC EDGAR for one company's yearly revenue.

Run (inside the virtual environment):
    python3 sec.py
EDGAR (https://www.sec.gov/search-filings/edgar-application-programming-interfaces) needs no key,
but every request must say who is asking: put your own name and e-mail in AGENT.
At most 10 requests per second. Data: SEC EDGAR.
KT (KOSPI 030200) also reports to the SEC; its CIK, the SEC's company number, is 892450.
"""
import requests

URL = ("https://data.sec.gov/api/xbrl/"
       "companyconcept/CIK{cik:010d}/"
       "ifrs-full/Revenue.json")
AGENT = {"User-Agent": "Hong Gildong hgd@example.com"}   # your name and e-mail
KT = 892450
YEAR = 2024                 # the latest full year the SEC has for KT (2026-11)


class SecError(Exception):
    """No usable value: bad call or bad answer."""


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
        r = requests.get(url, headers=AGENT,
                         timeout=timeout)
        r.raise_for_status()
        data = r.json()
    except requests.RequestException as error:
        name = type(error).__name__
        raise SecError(f"call failed: {name}")
    return check_revenue(data, year)


def main():
    """Print KT's revenue for YEAR; 1 if there is none."""
    try:
        won = fetch_revenue(KT, YEAR)
    except SecError as error:
        print(f"No revenue for {YEAR}: {error}")
        return 1
    print(f"KT {YEAR} revenue: {won:,} KRW")
    print(f"= {won / 10**12:.1f} trillion won")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
