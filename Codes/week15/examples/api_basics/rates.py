"""Week 15 session 1, the easier API: ask Frankfurter for the dollar-to-won rate on one day.

No key and no User-Agent needed; the question goes in the query (params=). The main
example is sec.py (SEC EDGAR); this one is for a first call, or a lab without EDGAR.

Run (inside the virtual environment):
    python3 rates.py
Frankfurter (https://frankfurter.dev) needs no key and has no quotas.
Exchange rates: Frankfurter (frankfurter.dev).
"""
import requests

URL = "https://api.frankfurter.dev/v2/rates"
DAY = "2026-11-05"          # the date of the classroom snapshot (data/prices.csv)
SAMSUNG_CLOSE = 71400       # 삼성전자 close on that day, in won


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
        r = requests.get(URL, params=query,
                         timeout=timeout)
        r.raise_for_status()
        rows = r.json()
    except requests.RequestException as error:
        name = type(error).__name__
        raise RateError(f"call failed: {name}")
    return check_rate(rows)


def main():
    """Print the day's rate and one close in dollars; 1 if there is no rate."""
    try:
        rate = fetch_rate(DAY)
    except RateError as error:
        print(f"No rate for {DAY}: {error}")
        return 1
    print(f"{DAY}: 1 USD = {rate:,.2f} KRW")
    print(f"삼성전자 {SAMSUNG_CLOSE:,} KRW = ${SAMSUNG_CLOSE / rate:,.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
