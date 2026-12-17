import unittest

from reconcile import find_unsettled, merchant_fee_cents


class FindUnsettledTests(unittest.TestCase):
    def test_requires_matching_payment_id_and_amount(self):
        payments = [
            {"payment_id": "exact", "amount_cents": 1000},
            {"payment_id": "mismatch", "amount_cents": 2500},
            {"payment_id": "missing", "amount_cents": 700},
        ]
        settlements = [
            {"payment_id": "exact", "amount_cents": 1000},
            {"payment_id": "mismatch", "amount_cents": 2400},
        ]

        self.assertEqual(find_unsettled(payments, settlements), ["mismatch", "missing"])

    def test_exact_row_settles_payment_even_if_same_id_has_mismatch(self):
        payments = [{"payment_id": "p1", "amount_cents": 1000}]
        settlements = [
            {"payment_id": "p1", "amount_cents": 900},
            {"payment_id": "p1", "amount_cents": 1000},
        ]

        self.assertEqual(find_unsettled(payments, settlements), [])

    def test_unsettled_ids_preserve_payment_order(self):
        payments = [
            {"payment_id": "third", "amount_cents": 300},
            {"payment_id": "first", "amount_cents": 100},
            {"payment_id": "settled", "amount_cents": 200},
            {"payment_id": "second", "amount_cents": 150},
        ]
        settlements = [{"payment_id": "settled", "amount_cents": 200}]

        self.assertEqual(find_unsettled(payments, settlements), ["third", "first", "second"])


class MerchantFeeTests(unittest.TestCase):
    def test_rounds_half_up_and_handles_decimal_rates(self):
        cases = [
            (250, "1", 3),
            (50, "1", 1),
            (1025, "2", 21),
            (4500, "0.5", 23),
            (3000, "1.15", 35),
            (5500, "0.7", 39),
            (1005, "2.9", 29),
            (12345, "3.49", 431),
        ]

        for amount_cents, rate_percent, expected_fee in cases:
            with self.subTest(amount_cents=amount_cents, rate_percent=rate_percent):
                self.assertEqual(
                    merchant_fee_cents(amount_cents, rate_percent),
                    expected_fee,
                )


if __name__ == "__main__":
    unittest.main()
