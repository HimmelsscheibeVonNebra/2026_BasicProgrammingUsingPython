"""Lab B answer (session 1): three companies, three years, one call per company.

Copy into 15week/examples/api_basics and run: python3 table.py
Every year comes back in one answer, so 3 calls make the table, not 9 (the SEC allows 10 a second).
"""
import requests
from sec import AGENT, URL, SecError, check_revenue

COMPANIES = {"KT": 892450, "SK Telecom": 1015650,
             "POSCO Holdings": 889132}
YEARS = (2022, 2023, 2024)


def main():
    head = "".join(f"{year:>7}" for year in YEARS)
    print(f"{'company':<16}{head}")
    for name, cik in COMPANIES.items():
        r = requests.get(URL.format(cik=cik),
                         headers=AGENT, timeout=10)
        r.raise_for_status()
        data = r.json()
        cells = ""
        for year in YEARS:
            try:
                won = check_revenue(data, year)
                cells += f"{won / 10**12:>7.1f}"
            except SecError:
                cells += f"{'-':>7}"
        print(f"{name:<16}{cells}")
    print("(trillion won)")


if __name__ == "__main__":
    main()
