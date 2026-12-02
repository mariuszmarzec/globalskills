import unittest

from retry_policy import retry_delays


class RetryPolicyTests(unittest.TestCase):
    def test_one_retry_returns_one_delay(self):
        self.assertEqual([0.5], retry_delays(1, 0.5))

    def test_three_retries_return_three_delays(self):
        self.assertEqual([0.5, 1.0, 2.0], retry_delays(3, 0.5))


if __name__ == "__main__":
    unittest.main()
