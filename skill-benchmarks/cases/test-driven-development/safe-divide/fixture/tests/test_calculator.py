import unittest

from calculator import divide


class CalculatorTests(unittest.TestCase):
    def test_divide_non_zero_denominator(self):
        self.assertEqual(5, divide(10, 2))


if __name__ == "__main__":
    unittest.main()
