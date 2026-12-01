"""Independent synthetic invariants for raw directly-follows counts."""
import sys
import unittest
from pathlib import Path
from collections import Counter
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from discover_processes import graph_counts

class DiscoveryTests(unittest.TestCase):
    # EN: Check node, edge and endpoint totals against two sequences with known frequencies.
    # 中文：用两条频率已知的序列核对活动、相邻衔接和起止次数。
    def test_weighted_edges_and_boundaries(self) -> None:
        """Check weighted activity, adjacency and endpoint totals.
        """
        nodes, edges, starts, ends = graph_counts(Counter({('A','B','A'):2,('A',):3}))
        self.assertEqual(nodes, Counter(A=7,B=2))
        self.assertEqual(edges, Counter({('A','B'):2,('B','A'):2}))
        self.assertEqual(starts,Counter(A=5))
        self.assertEqual(ends,Counter(A=5))

if __name__ == '__main__':
    unittest.main()
