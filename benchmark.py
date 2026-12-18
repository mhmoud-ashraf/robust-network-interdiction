"""Reproduce one case or benchmark selected families."""

import argparse
import csv
from pathlib import Path

from networks import FOLLOWERS, generate
from solver import responses, solve


def compare(family, followers, replication, budget):
    graph = generate(family, followers, replication)
    full = solve(graph, budget, direct=True)
    ccg = solve(graph, budget)
    if full.objective != ccg.objective:
        raise ArithmeticError("Objectives disagree")
    return graph, full, ccg


def benchmark(families, folder):
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "comparison.csv").open("w", newline="") as summary, \
            (folder / "history.csv").open("w", newline="") as trace:
        rows = csv.writer(summary, lineterminator="\n")
        bounds = csv.writer(trace, lineterminator="\n")
        keys = ["family", "followers", "replication", "budget"]
        rows.writerow(keys + ["objective", "direct_s", "ccg_s", "iterations", "active"])
        bounds.writerow(keys + ["iteration", "active", "lower", "upper", "worst_follower"])
        for family in families:
            for count in FOLLOWERS[family]:
                for rep in range(1, 11):
                    for budget in (5, 10, 20, 30):
                        case = [family, count, rep, budget]
                        _, full, ccg = compare(*case)
                        rows.writerow(case + [full.objective, round(full.seconds, 6),
                                             round(ccg.seconds, 6), len(ccg.history),
                                             ccg.history[-1][0]])
                        for i, row in enumerate(ccg.history, 1):
                            bounds.writerow(case + [i, *row])
                print(f"Verified family {family}, {count} followers", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--families", nargs="+", type=int, choices=[1, 2, 3])
    parser.add_argument("--output", type=Path, default=Path("run"))
    args = parser.parse_args()
    if args.families:
        benchmark(args.families, args.output)
    else:
        graph, full, ccg = compare(1, 3, 1, 5)
        print("Flows before and after:", responses(graph), ccg.flows)
        print("Removed arcs:", ccg.removed)
        print("Common optimum:", full.objective)
        print("Active count, lower bound, upper bound, worst follower")
        for row in ccg.history:
            print(*row)
