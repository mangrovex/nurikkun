import datetime

from odoo.tests.common import SavepointCase


class TestDatetimeExtract(SavepointCase):

    def test_100_datetime_extract_mixin(self):
        mw_get_date_from_format = \
            self.env['mw.datetime.extract.mixin'].mw_get_date_from_format

        self.assertEqual(mw_get_date_from_format('2022-05-15'),
                         datetime.datetime(2022, 5, 15).date())
        self.assertEqual(mw_get_date_from_format(123), False)

        mw_mining_date = self.env['mw.datetime.extract.mixin'].mw_mining_date

        self.assertEqual(mw_mining_date('2022-05-15'),
                         datetime.datetime(2022, 5, 15).date())
        self.assertEqual(mw_mining_date(datetime.datetime(2022, 5, 15).date()),
                         datetime.datetime(2022, 5, 15).date())
        self.assertEqual(mw_mining_date(datetime.datetime(2022, 5, 15)),
                         datetime.datetime(2022, 5, 15).date())
        self.assertEqual(mw_mining_date(123, silent=True), False)
        self.assertEqual(mw_mining_date('123', silent=True), False)

        with self.assertRaises(Exception):
            mw_mining_date(123)
        with self.assertRaises(Exception):
            mw_mining_date('123')

        mw_get_datetime_from_format = \
            self.env['mw.datetime.extract.mixin'].mw_get_datetime_from_format

        self.assertEqual(mw_get_datetime_from_format('2022-05-15 12:11:23'),
                         datetime.datetime(2022, 5, 15, 12, 11, 23))
        self.assertEqual(mw_get_datetime_from_format(123), False)

        mw_mining_datetime = \
            self.env['mw.datetime.extract.mixin'].mw_mining_datetime

        self.assertEqual(mw_mining_datetime('2022-05-15 12:11:23'),
                         datetime.datetime(2022, 5, 15, 12, 11, 23))
        self.assertEqual(
            mw_mining_datetime(datetime.datetime(2022, 5, 15).date()),
            datetime.datetime(2022, 5, 15))
        self.assertEqual(
            mw_mining_datetime(datetime.datetime(2022, 5, 15, 12, 11, 23)),
            datetime.datetime(2022, 5, 15, 12, 11, 23))
        self.assertEqual(mw_mining_datetime(123, silent=True), False)
        self.assertEqual(mw_mining_datetime('123', silent=True), False)

        with self.assertRaises(Exception):
            mw_mining_datetime(123)
        with self.assertRaises(Exception):
            mw_mining_datetime('123')
