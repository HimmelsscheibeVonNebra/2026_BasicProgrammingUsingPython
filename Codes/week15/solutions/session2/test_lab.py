"""Lab checks for week 15 session 2, the easier API (B and C). Copy the solution over
examples/korea_market_api, then python3 -m unittest (51 + 3 tests)."""
import unittest

from api_client import RateError
import test_app      # not "from test_app import AppTests": unittest would run those tests twice


class LabTests(unittest.TestCase):
    setUp = test_app.AppTests.setUp          # temporary market.db, fake SEC, fake rate

    def test_b_stock_page_shows_dollars(self):
        page = self.client.get('/stock/005930').text
        self.assertIn('종가 $53.16', page)        # 71,400 / 1,343.09
        self.rate.assert_called_once_with('2026-11-05', timeout=3)

    def test_c_stock_page_without_api(self):
        self.rate.side_effect = RateError('call failed: ConnectionError')
        res = self.client.get('/stock/005930')
        self.assertEqual(res.status_code, 200)
        self.assertIn('원화만 표시', res.text)

    def test_c_one_call_for_two_pages(self):
        self.client.get('/stock/005930')
        self.client.get('/stock/030200')
        self.assertEqual(self.rate.call_count, 1)


if __name__ == '__main__':
    unittest.main()
