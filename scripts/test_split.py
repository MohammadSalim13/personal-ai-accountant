"""Run with: python3 -m unittest discover scripts"""
import unittest
from random import Random

from split import split


class SplitTest(unittest.TestCase):
    def test_what_is_left_goes_to_everyone(self):
        self.assertEqual(split("920000", ["me=300000", "Ali=250000", "Sara=280000"]), {"me": 330000, "Ali": 280000, "Sara": 310000})

    def test_the_user_takes_the_rounding(self):
        self.assertEqual(split("920000", ["me", "Ali", "Sara"]), {"me": 306668, "Ali": 306666, "Sara": 306666})
        self.assertEqual(split("10", ["me", "Ali", "Sara"], cents=True), {"me": 3.34, "Ali": 3.33, "Sara": 3.33})
        self.assertEqual(split("100", ["Ali", "Sara", "Reza"]), {"Ali": 34, "Sara": 33, "Reza": 33})

    def test_a_part_that_only_some_shared(self):
        self.assertEqual(split("100", ["me=40", "Ali=10", "Sara=20", "Ali+Sara=30"]), {"me": 40, "Ali": 25, "Sara": 35})

    def test_it_always_adds_up(self):
        random = Random(1)
        for cents in (False, True):
            for _ in range(500):
                own = [random.randrange(100000) for _ in range(random.randrange(1, 7))]
                bill = sum(own) + random.randrange(1, 100000)
                text = [f"{n / 100:.2f}" if cents else str(n) for n in [bill, *own]]
                shares = split(text[0], [f"{'me' if not i else f'p{i}'}={amount}" for i, amount in enumerate(text[1:])], cents)
                self.assertEqual(round(sum(shares.values()) * (100 if cents else 1)), bill)
                self.assertTrue(all(share >= 0 for share in shares.values()))

    def test_what_cannot_be_split_is_refused(self):
        for total, parts in [("100", ["me=60", "Ali=50"]), ("0", ["me"]), ("100", []), ("x", ["me"]), ("100", ["me=-5", "Ali"]), ("100.5", ["me"]), ("100", ["me+"])]:
            with self.subTest((total, parts)), self.assertRaises(ValueError):
                split(total, parts)


if __name__ == "__main__":
    unittest.main()
