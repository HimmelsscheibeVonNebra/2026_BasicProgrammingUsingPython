"""Web-layer checks with Flask's test client (no server, no browser, no network).

Needs Flask: run inside the virtual environment, python3 -m unittest.
Every test gets a fresh temporary market.db filled from data/prices.csv,
and a fake API: app.fetch_revenue is patched to answer KT's 2024 revenue (week 15).
Lab solution: app.fetch_rate (Frankfurter) is faked as well, so no test needs the network.
"""
from contextlib import closing
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from api_client import SecError
from app import app
from main import BASE
from storage import connect, init_db, read_csv, replace_quotes

PRICES = BASE / 'data/prices.csv'
KAKAO = {'date': '2026-11-05', 'code': '035720',
         'name': '카카오', 'market': 'KOSPI',
         'previous_close': '40000', 'close': '41000',
         'volume': '800000'}


class AppTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        db = Path(self.folder.name) / 'market.db'
        with closing(connect(db)) as con:
            init_db(con)
            rows = read_csv(PRICES)
            replace_quotes(con, rows)
        app.config.update(TESTING=True, DATABASE=db)
        self.client = app.test_client()
        fake = patch('app.fetch_revenue',
                     return_value=26379644000000)
        self.fetch = fake.start()
        self.addCleanup(fake.stop)
        rate = patch('app.fetch_rate',           # lab C: the easier API, faked too
                     return_value=1343.09)
        self.rate = rate.start()
        self.addCleanup(rate.stop)

    def tearDown(self):
        app.config['DATABASE'] = BASE / 'data/market.db'
        self.folder.cleanup()

    def stored(self):
        """Number of rows in the test database."""
        with closing(connect(app.config['DATABASE'])) as con:
            sql = 'SELECT COUNT(*) FROM quotes'
            return con.execute(sql).fetchone()[0]

    # Read pages (session 1).
    def test_22_index_lists_every_stock(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        page = response.get_data(as_text=True)
        self.assertEqual(page.count('<tr>') - 1, 5)          # minus the header row
        self.assertIn('종목 5개', page)
        self.assertIn('71,400', page)
        self.assertLess(page.index('에코프로비엠'), page.index('SK하이닉스'))   # sorted by change

    def test_23_stock_page(self):
        response = self.client.get('/stock/005930')
        self.assertEqual(response.status_code, 200)
        page = response.get_data(as_text=True)
        self.assertIn('삼성전자', page)
        self.assertIn('+2.00%', page)

    def test_24_unknown_stock_is_404(self):
        response = self.client.get('/stock/999999')
        self.assertEqual(response.status_code, 404)
        self.assertIn('999999', response.get_data(as_text=True))

    def test_25_names_are_escaped(self):
        with closing(connect(app.config['DATABASE'])) as con:
            quotes = read_csv(BASE / 'data/prices.csv')
            quotes[0]['name'] = '<script>alert(1)</script>'
            replace_quotes(con, quotes)
        page = self.client.get('/').get_data(as_text=True)
        self.assertNotIn('<script>alert', page)
        self.assertIn('&lt;script&gt;', page)

    def test_26_empty_database(self):
        with closing(connect(app.config['DATABASE'])) as con:
            replace_quotes(con, [])
        page = self.client.get('/').get_data(as_text=True)
        self.assertIn('표시할 종목이 없습니다', page)
        self.assertIn('데이터 없음', page)

    # Session 1 lab B and C, now part of the app.
    def test_27_market_filter(self):
        page = self.client.get('/?market=KOSPI').get_data(as_text=True)
        self.assertEqual(page.count('<tr>') - 1, 3)
        self.assertNotIn('에코프로비엠', page)

    def test_28_unknown_market_is_400(self):
        response = self.client.get('/?market=NASDAQ')
        self.assertEqual(response.status_code, 400)

    def test_29_links_bold_the_current_market(self):
        page = self.client.get('/?market=KOSDAQ').get_data(as_text=True)
        self.assertIn('<strong>KOSDAQ</strong>', page)
        self.assertIn('href="/?market=KOSPI"', page)

    # The add form (session 2).
    def test_30_add_form_page(self):
        res = self.client.get('/add')
        self.assertEqual(res.status_code, 200)
        self.assertIn('<form method="post"', res.text)
        self.assertIn('<option>KOSDAQ</option>', res.text)

    def test_31_add_saves_and_redirects(self):
        res = self.client.post('/add', data=KAKAO)
        self.assertEqual(res.status_code, 302)
        self.assertEqual(res.headers['Location'],
                         '/stock/035720')
        page = self.client.get('/').text
        self.assertIn('종목 6개', page)

    def test_32_bad_value_saves_nothing(self):
        bad = dict(KAKAO, close='41,000')
        res = self.client.post('/add', data=bad)
        self.assertEqual(res.status_code, 400)
        reason = 'close must be a whole number'
        self.assertIn(reason, res.text)
        self.assertIn('value="41,000"', res.text)
        self.assertEqual(self.stored(), 5)

    def test_33_duplicate_code_is_refused(self):
        same = dict(KAKAO, code='005930')
        res = self.client.post('/add', data=same)
        self.assertEqual(res.status_code, 400)
        self.assertIn('duplicate code', res.text)
        self.assertEqual(self.stored(), 5)

    def test_34_other_date_is_refused(self):
        later = dict(KAKAO, date='2026-11-06')
        res = self.client.post('/add', data=later)
        self.assertEqual(res.status_code, 400)
        self.assertIn('one date', res.text)
        self.assertEqual(self.stored(), 5)

    def test_35_missing_field_is_refused(self):
        short = {k: v for k, v in KAKAO.items() if k != 'volume'}
        res = self.client.post('/add', data=short)
        self.assertEqual(res.status_code, 400)
        self.assertEqual(self.stored(), 5)

    def test_36_typed_values_are_escaped(self):
        odd = dict(KAKAO, name='"><b>x</b>', close='x')
        res = self.client.post('/add', data=odd)
        self.assertIn('value="&#34;&gt;&lt;b&gt;x&lt;/b&gt;"', res.text)

    # The delete button (week 14 session 2 lab B and C).
    def test_37_delete_redirects_and_removes(self):
        res = self.client.post('/stock/005930/delete')
        self.assertEqual(res.status_code, 302)
        self.assertEqual(res.headers['Location'], '/')
        self.assertEqual(self.stored(), 4)
        self.assertEqual(self.client.get('/stock/005930').status_code, 404)

    def test_38_delete_unknown_is_404(self):
        res = self.client.post('/stock/999999/delete')
        self.assertEqual(res.status_code, 404)
        self.assertEqual(self.stored(), 5)

    def test_39_delete_needs_post(self):
        res = self.client.get('/stock/005930/delete')
        self.assertEqual(res.status_code, 405)
        self.assertEqual(self.stored(), 5)

    # Revenue from the SEC on the stock page (week 15).
    def test_40_stock_page_shows_revenue(self):
        page = self.client.get('/stock/030200').text
        self.assertIn('2024년 매출', page)
        self.assertIn('263,796억 원', page)     # 26,379,644,000,000 won
        self.fetch.assert_called_once_with(892450, 2024, timeout=3)

    def test_41_asked_once_and_only_for_sec_stocks(self):
        self.client.get('/stock/030200')
        self.client.get('/stock/030200')
        page = self.client.get('/stock/005930').text     # not at the SEC
        self.assertEqual(self.fetch.call_count, 1)
        self.assertNotIn('억 원', page)
        self.assertNotIn('가져오지 못했습니다', page)

    def test_42_api_down_page_still_works(self):
        down = SecError('call failed')
        self.fetch.side_effect = down
        res = self.client.get('/stock/030200')
        self.assertEqual(res.status_code, 200)
        self.assertIn('가져오지 못했습니다', res.text)
        self.assertIn('50,000', res.text)
        self.assertNotIn('억 원', res.text)

    def test_43_saved_revenue_survives_outage(self):
        self.client.get('/stock/030200')     # saves it
        self.fetch.side_effect = SecError('call failed')
        page = self.client.get('/stock/030200').text
        self.assertIn('263,796억 원', page)


if __name__ == '__main__':
    unittest.main()
