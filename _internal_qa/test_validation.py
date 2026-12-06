"""Boundary tests for source field equivalence."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from validate_data import equivalent, stamp


class ValidationTests(unittest.TestCase):
    #  Check that two clock readings with different UTC offsets identify the same instant.
    def test_time_zone_equivalence(self) -> None:
        """Check that different UTC offsets can identify the same instant.
        """
        self.assertTrue(equivalent('time:timestamp', '2018-01-01T00:00:00Z', '2017-12-31 18:00:00-06:00'))

    #Treat leading zeros as part of an item number.
    def test_identifier_leading_zero_is_significant(self) -> None:
        """Check that item identifiers retain their leading zeros.
        """
        self.assertFalse(equivalent('case:Item', '00001', '1'))

    #  Accept formatting differences while detecting genuinely different amounts.
    def test_decimal_equivalence_and_difference(self) -> None:
        """Check equal numeric formats and genuinely different amounts.
        """
        self.assertTrue(equivalent('Cumulative net worth (EUR)', '0.10', '0.1'))
        self.assertFalse(equivalent('Cumulative net worth (EUR)', '0.10', '0.11'))

    # Reject timestamps without a time zone to avoid guessing their order across zones.
    def test_missing_time_zone_rejected(self) -> None:
        """Check that a timezone-free timestamp is rejected.
        """
        with self.assertRaises(ValueError):
            stamp('2018-01-01 00:00:00')

if __name__ == '__main__':
    unittest.main()
