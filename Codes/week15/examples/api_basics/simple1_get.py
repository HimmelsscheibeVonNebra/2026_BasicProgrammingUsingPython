"""Simple example 1: ask an API one question.

Frankfurter needs no key. One dollar in won on 2026-11-05.
Run: python3 simple1_get.py
Prints:
    200
    [{'date': '2026-11-05', 'base': 'USD', 'quote': 'KRW', 'rate': 1343.09}]
    1343.09
"""
import requests

url = "https://api.frankfurter.dev/v2/rates"
params = {"base": "USD", "quotes": "KRW", "date": "2026-11-05"}

r = requests.get(url, params=params, timeout=10)
print(r.status_code)        # 200 means it worked

data = r.json()             # JSON text -> a list with one dict
print(data)
print(data[0]["rate"])
