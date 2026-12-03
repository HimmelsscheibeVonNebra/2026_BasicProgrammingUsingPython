"""Simple example 3: a call that fails does not stop the program.

get_rate gives the rate, or None when anything goes wrong.
Run: python3 simple3_errors.py
Prints:
    1343.09
    failed: HTTPError
    None
    failed: ConnectionError
    None
"""
import requests

URL = "https://api.frankfurter.dev/v2/rates"


def get_rate(quote, url=URL):
    """Dollar to quote on 2026-11-05, or None if the call fails."""
    params = {"base": "USD", "quotes": quote, "date": "2026-11-05"}
    try:
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()                # 4xx or 5xx -> HTTPError
        return r.json()[0]["rate"]
    except requests.RequestException as error:
        print("failed:", type(error).__name__)
        return None


print(get_rate("KRW"))                     # works
print(get_rate("XYZ"))                     # no such currency: 422
print(get_rate("KRW", "https://api.frankfurter.invalid/v2/rates"))   # no such host
