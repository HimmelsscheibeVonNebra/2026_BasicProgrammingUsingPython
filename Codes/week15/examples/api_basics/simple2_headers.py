"""Simple example 2: say who you are, then find one number in the JSON.

SEC EDGAR needs no key, but it wants your name and e-mail in the
User-Agent header (without it: 403). KT's revenue in 2024, in won.
Run: python3 simple2_headers.py
Prints:
    200
    KT Corporation
    2024 26,379,644,000,000
"""
import requests

url = ("https://data.sec.gov/api/xbrl/companyconcept/"
       "CIK0000892450/ifrs-full/Revenue.json")
headers = {"User-Agent": "Hong Gildong hgd@example.com"}   # put your own name and e-mail

r = requests.get(url, headers=headers, timeout=10)
print(r.status_code)

data = r.json()             # a dict
print(data["entityName"])

for fact in data["units"]["KRW"]:          # a list of dicts, one per year and report
    if fact.get("frame") == "CY2024":      # frame marks one value per year
        print(2024, f"{fact['val']:,}")
