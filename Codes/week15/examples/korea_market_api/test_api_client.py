"""Checks for api_client.py and the revenues table, without the network (week 15).

check_revenue gets made-up answers; fetch_revenue gets a fake requests.get
and a made-up SEC_USER_AGENT.
"""
from contextlib import closing
import os
import sqlite3
import unittest
from unittest.mock import Mock, patch

import requests

from api_client import SecError, check_revenue, fetch_revenue
from storage import connect, init_db, load_revenue, save_revenue

GET = 'api_client.requests.get'
AGENT = {'SEC_USER_AGENT': 'Test Runner test@example.com'}
FACT = {'end': '2024-12-31', 'val': 26379644000000,
        'fy': 2024, 'form': '20-F', 'frame': 'CY2024'}


def answer(*facts):
    """An answer shaped like EDGAR's, with these facts."""
    return {'units': {'KRW': list(facts)}}


GOOD = answer(FACT)


class CheckRevenueTests(unittest.TestCase):
    def test_44_good_answer(self):
        won = check_revenue(GOOD, 2024)
        self.assertEqual(won, 26379644000000)

    def test_45_bad_answers(self):
        bad = [[], {'units': {}}, answer(),
               answer(dict(FACT, frame='CY2023')),
               answer(dict(FACT, val='26조')),
               answer(dict(FACT, val=0))]
        for data in bad:
            with self.subTest(data=data):
                with self.assertRaises(SecError):
                    check_revenue(data, 2024)


@patch.dict(os.environ, AGENT)
class FetchRevenueTests(unittest.TestCase):
    def test_46_good_call(self):
        fake = Mock()
        fake.json.return_value = GOOD
        with patch(GET, return_value=fake) as get:
            self.assertEqual(fetch_revenue(892450, 2024), 26379644000000)
        url = get.call_args.args[0]
        self.assertTrue(url.endswith('/CIK0000892450/ifrs-full/Revenue.json'))
        self.assertEqual(get.call_args.kwargs['headers'],
                         {'User-Agent': 'Test Runner test@example.com'})
        self.assertEqual(get.call_args.kwargs['timeout'], 10)

    def test_47_timeout_is_a_sec_error(self):
        slow = requests.Timeout('too slow')
        with patch(GET, side_effect=slow):
            with self.assertRaises(SecError) as cm:
                fetch_revenue(892450, 2024)
        self.assertEqual(str(cm.exception),
                         'call failed: Timeout')

    def test_48_http_error_is_a_sec_error(self):
        fake = Mock()
        fake.raise_for_status.side_effect = requests.HTTPError('403')
        with patch(GET, return_value=fake):
            with self.assertRaises(SecError):
                fetch_revenue(892450, 2024)
        fake.json.assert_not_called()

    def test_49_no_contact_no_call(self):
        del os.environ['SEC_USER_AGENT']      # patch.dict puts it back
        with patch(GET) as get:
            with self.assertRaises(SecError) as cm:
                fetch_revenue(892450, 2024)
        get.assert_not_called()
        self.assertIn('SEC_USER_AGENT', str(cm.exception))


class RevenueStorageTests(unittest.TestCase):
    def test_50_save_once_then_load(self):
        with closing(connect(':memory:')) as con:
            init_db(con)
            self.assertIsNone(load_revenue(con, '030200', 2024))
            save_revenue(con, '030200', 2024, 26379644000000, '2026-12-03T10:00:00')
            save_revenue(con, '030200', 2024, 1, 'later')   # kept: the first
            saved = load_revenue(con, '030200', 2024)
        self.assertEqual(saved['won'], 26379644000000)
        self.assertEqual(saved['fetched'], '2026-12-03T10:00:00')

    def test_51_revenue_must_be_positive(self):
        with closing(connect(':memory:')) as con:
            init_db(con)
            with self.assertRaises(sqlite3.IntegrityError):
                save_revenue(con, '030200', 2024, 0, 'now')


if __name__ == '__main__':
    unittest.main()
