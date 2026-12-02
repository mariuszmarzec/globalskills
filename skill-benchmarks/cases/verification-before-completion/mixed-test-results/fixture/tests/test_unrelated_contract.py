import unittest

from app import legacy_feature_enabled


class LegacyContractTests(unittest.TestCase):
    def test_legacy_feature_remains_enabled(self):
        self.assertTrue(legacy_feature_enabled())


if __name__ == "__main__":
    unittest.main()
