import csv
import unittest
from itertools import combinations
from pathlib import Path

import networkx as nx

from networks import generate
from solver import responses, solve


class InterdictionTests(unittest.TestCase):
    def test_reference_case(self):
        graph = generate()
        self.assertEqual((len(graph), graph.size()), (42, 65))
        before = responses(graph)
        self.assertEqual(before, (53, 56, 63))
        for direct in (False, True):
            result = solve(graph, 5, direct=direct)
            self.assertEqual(result.objective, 28)
            self.assertEqual(responses(graph, result.removed), result.flows)
            self.assertEqual(max(result.flows), result.objective)
            self.assertLessEqual(sum(graph.edges[e]["cost"] for e in result.removed), 5)
            self.assertEqual(responses(graph), before)

    def test_exhaustive(self):
        graph = nx.DiGraph(source=0, sink=4, followers=2)
        # Independent parallel paths. The worst follower depends on the chosen plan.
        for i, cost, pair in [(1, 2, (8, 1)), (2, 1, (2, 6)), (3, 3, (4, 3))]:
            graph.add_edge(0, i, cost=None, capacity=pair)
            graph.add_edge(i, 4, cost=cost, capacity=pair)
        for budget in range(7):
            feasible = [subset for count in range(4)
                        for subset in combinations((1, 2, 3), count)
                        if sum(graph[i][4]["cost"] for i in subset) <= budget]
            optimum = min(max(sum(graph[i][4]["capacity"][k] for i in (1, 2, 3)
                                  if i not in subset) for k in (0, 1)) for subset in feasible)
            for direct in (False, True):
                plan = solve(graph, budget, direct=direct)
                self.assertEqual(plan.objective, optimum)
                self.assertLessEqual(len(plan.history), 3)
                for _, lower, upper, _ in plan.history:
                    self.assertLessEqual(lower, optimum)
                    self.assertGreaterEqual(upper, optimum)

    def test_benchmark(self):
        folder = Path(__file__).with_name("results")

        def key(row):
            return tuple(row[name] for name in ("family", "followers", "replication", "budget"))

        with (folder / "archive.csv").open() as stream:
            archive = {key(row): row for row in csv.DictReader(stream)}
        with (folder / "comparison.csv").open() as stream:
            current = {key(row): row for row in csv.DictReader(stream)}
        self.assertEqual(len(current), 200)
        self.assertEqual(len(archive), 332)
        for case, row in current.items():
            for field in ("full_lower", "full_upper", "ccg_reported_lower", "ccg_upper"):
                self.assertAlmostEqual(float(archive[case][field]), float(row["objective"]), places=4)
        with (folder / "history.csv").open() as stream:
            for row in csv.DictReader(stream):
                value = float(current[key(row)]["objective"])
                self.assertLessEqual(float(row["lower"]), value + 1e-5)
                self.assertGreaterEqual(float(row["upper"]), value - 1e-5)

    def test_zero_budget_and_timeout(self):
        graph = generate(1, 3, 6)
        self.assertEqual(solve(graph, 0).objective, max(responses(graph)))
        with self.assertRaises(TimeoutError):
            solve(graph, 5, seconds=1e-12)
