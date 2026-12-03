"""Lab B answer (session 1), the easier API: three rates from one call, as a table.

Copy into 15week/examples/api_basics and run: python3 rates_table.py
"""
import requests
from rates import URL

query = {"base": "USD",
         "quotes": "KRW,JPY,EUR",
         "date": "2026-11-05"}


def main():
    r = requests.get(URL, params=query, timeout=10)
    r.raise_for_status()
    print(f"{'date':<12}{'quote':<6}{'rate':>10}")
    for row in r.json():
        print(f"{row['date']:<12}{row['quote']:<6}"
              f"{row['rate']:>10,.2f}")


if __name__ == "__main__":
    main()
