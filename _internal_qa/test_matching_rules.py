"""Regression checks for strict precedence, timestamp ties and repeated clearances."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'hypotheses'))
from matching_rules import AFTER, BEFORE, CONSIGN, PO, GR, IR, CLEAR, CG, score


def trace(steps: list[tuple[str, int]], category: str = BEFORE) -> list[dict[str, str]]:
    """Create a small event trace for the matching-rule unit tests.
    
    Args:
        steps: Activity/day-number pairs in the desired source row order.
        category: Purchasing category applied to every generated row.
    Returns:
        Source-shaped events in January 2018 with identical amounts of 100.
    """
    return [{'case:Item Category': category, 'concept:name': activity,
             'time:timestamp': f'2018-01-{day:02d}T00:00:00+00:00',
             'Cumulative net worth (EUR)': '100'}
            for activity, day in steps]


class MatchingTests(unittest.TestCase):
    def test_amount_values_do_not_change_count_and_timing_results(self) -> None:
        """Check that matching uses receipt counts and timing independently of amounts."""
        for steps in ([(PO, 1), (GR, 2), (IR, 3), (CLEAR, 4)],
                      [(PO, 1), (GR, 2), (IR, 3), (CG, 4), (CLEAR, 5)]):
            rows = trace(steps)
            expected = score(rows)
            for row, amount in zip(rows, ('1000', '20', '300', '0', '17')):
                row['Cumulative net worth (EUR)'] = amount
            self.assertEqual(score(rows), expected)
            for row in rows:
                row.pop('Cumulative net worth (EUR)')
            self.assertEqual(score(rows), expected)

    def test_year_scope_requires_every_event_and_observable_closure(self) -> None:
        """Check whole-case year boundaries independently of closure and matching."""
        rows = trace([(PO, 1), (GR, 2), (IR, 3), (CLEAR, 4)])
        rows[-1]['time:timestamp'] = '2019-12-31T23:59:59+00:00'
        self.assertEqual(score(rows)['selection'], 'included')
        #  A later non-posting activity still belongs to the original case.
        for timestamp in ('2017-12-31T23:59:59+00:00', '2020-01-01T00:00:00+00:00'):
            extra = {**rows[0], 'concept:name': 'Change Delivery Indicator',
                     'time:timestamp': timestamp}
            self.assertEqual(score(rows + [extra])['selection'], 'outside_year_range')
        self.assertEqual(score(rows[:-1])['selection'], 'missing_milestone')
        self.assertEqual(score(trace([(PO, 1), (IR, 2), (CLEAR, 3)]))['selection'], 'included')
        offset = {**rows[-1], 'time:timestamp': '2020-01-01T00:30:00+01:00'}
        self.assertEqual(score(rows[:-1] + [offset])['selection'], 'included')

    #  Equal timestamps must not introduce an artificial business order.
    def test_equal_timestamps_pass_in_either_row_order(self) -> None:
        """Check that simultaneous events pass regardless of source row order.
        """
        for activities in [(PO, GR, IR, CLEAR), (CLEAR, IR, GR, PO)]:
            result = score(trace([(activity, 1) for activity in activities], AFTER))
            self.assertEqual(result['selection'], 'included')
            self.assertEqual(result['matching_failure'], 0)

    def test_later_clearance_does_not_erase_earlier_violation(self) -> None:
        """Check that a later clearance preserves an earlier timing failure.
        """
        result = score(trace([(PO, 1), (IR, 2), (CLEAR, 3), (GR, 4), (CLEAR, 5)]))
        self.assertEqual(result['count_failure'], 0)
        self.assertEqual(result['timing_failed_rules'], 'T3_clear_before_gr')
        self.assertEqual(result['matching_failure'], 1)

    def test_early_invoice_depends_on_category(self) -> None:
        """Check that invoice-first behavior uses the category-specific rule.
        """
        steps = [(PO, 1), (IR, 2), (GR, 3), (CLEAR, 4)]
        self.assertEqual(score(trace(steps, BEFORE))['matching_failure'], 0)
        self.assertIn('T5_ir_before_gr', score(trace(steps, AFTER))['failed_rules'])

    def test_receipts_before_po_are_flagged(self) -> None:
        """Check that receipts before PO creation trigger T1 and T2.
        """
        result = score(trace([(GR, 1), (IR, 1), (PO, 2), (CLEAR, 3)]))
        self.assertEqual(set(result['timing_failed_rules'].split('|')),
                         {'T1_gr_before_po', 'T2_ir_before_po'})

    def test_each_clearance_requires_both_first_receipts(self) -> None:
        """Check that an early clearance triggers both missing-prerequisite timing rules.
        """
        result = score(trace([(PO, 1), (CLEAR, 2), (GR, 3), (IR, 4), (CLEAR, 5)]))
        self.assertEqual(set(result['timing_failed_rules'].split('|')),
                         {'T3_clear_before_gr', 'T4_clear_before_ir'})

    def test_uncertain_closure_retains_observed_timing_failure(self) -> None:
        """Check that an excluded trace retains its observed timing failure.
        """
        result = score(trace([(PO, 1), (IR, 2), (CLEAR, 3), (GR, 4)]))
        self.assertEqual(result['selection'], 'posting_after_milestone')
        self.assertEqual(result['timing_failure'], 1)

    def test_missing_receipt_is_a_count_failure(self) -> None:
        """Check that an absent receipt fails counts without inventing a timestamp.
        """
        result = score(trace([(PO, 1), (IR, 2), (CLEAR, 3)]))
        self.assertEqual(result['timing_failure'], 0)
        self.assertEqual(result['count_failure'], 1)

    def test_consignment_only_checks_po_gr_order(self) -> None:
        """Check the consignment-specific precedence rule.
        """
        result = score(trace([(GR, 1), (PO, 2), (GR, 3)], CONSIGN))
        self.assertEqual(result['timing_failed_rules'], 'T1_gr_before_po')

    def test_simultaneous_cancellation_is_evaluated_without_timing_failure(self) -> None:
        """Check that a tied cancellation affects counts without failing timing.
        """
        result = score(trace([(PO, 1), (GR, 2), (IR, 2), (CG, 3), (CLEAR, 3)]))
        self.assertEqual(result['selection'], 'included')
        self.assertEqual(result['timing_failure'], 0)
        self.assertEqual(result['count_failure'], 1)


if __name__ == '__main__':
    unittest.main()
