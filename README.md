# Maximum flow network interdiction with many followers

**IE 3056 — Optimization Under Uncertainty · Final project · Spring 2025**

**What changes when a network has more than one capacity scenario?** The classical maximum-flow interdiction problem uses one set of capacities. This extension keeps the directed graph, source, and sink fixed, but gives the arcs different capacities in each scenario.

The model chooses one set of arcs to remove within a shared budget. Each **follower** is a separate maximum-flow calculation under one capacity scenario, using the same remaining arcs. The model minimizes the **largest remaining flow across scenarios**, not the average. In the worked example, the scenario flows are 28, 26, and 28, so the objective is 28.

This project compares a full mixed-integer formulation with column-and-constraint generation (CCG) on synthetic networks. The full model represents every follower from the start. CCG adds a follower only when its response shows that the current plan leaves more flow than the model predicts.

[Project brief](PROJECT.md) · [Mathematical model](MODEL.md) · [Interactive example](example.ipynb) · [Verified runs](results/comparison.csv) · [Original study](results/archive.csv)

## What the benchmarks show

**Both methods matched the original objectives in all 200 rerun cases.** The full model was faster on average in both rerun families, even though CCG often used fewer followers in the final master problem.

| Synthetic networks | Cases | Full model mean wall time | CCG mean wall time |
| --- | ---: | ---: | ---: |
| 42 nodes | 80 | 0.0176 s | 0.0208 s |
| 87 nodes | 120 | 0.0776 s | 0.0935 s |

These are averages from the [recorded reruns](results/comparison.csv), not a claim about performance on larger networks.

### How many followers does the solver need?

On the 87-node networks with 12 followers, CCG needed **2.7 followers on average** in its final master problem across 40 cases. It still evaluated every follower after each solve.

![The verified example closes its bounds at 28 after three iterations. In the archived large runs at budget 500, CCG recorded smaller feasible flows than the full model.](results/comparison.svg)

**Left panel.** In the 42-node example, the three followers initially send 53, 56 and 63 units. With a budget of five, CCG finds a plan leaving 28, 26 and 28 units. The lower and upper bounds meet at 28, proving optimality.

**Right panel.** These are historical feasible solutions on 28,252-node networks. Lower is better. The large runs had unequal elapsed times and open gaps. The bars show solution quality at termination and cannot establish an equal-time speed advantage.

## Run the project

Tested with Python 3.13, Gurobi 12.0.1 and NetworkX 3.4.2. The example and tests require a working Gurobi license. Larger runs can exceed a size-limited license. From the repository root on macOS or Linux, run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python benchmark.py
python -m unittest -v
```

The default command solves the worked example with both methods. No data download is required. For an interactive walkthrough, install JupyterLab in the same environment and open [example.ipynb](example.ipynb).

```bash
python benchmark.py --families 1 2 --output run
python plot.py
```

The benchmark writes new CSVs to `run/`. The plot command redraws the published chart from the checked-in files in `results/`. A solve that reaches its limit raises a timeout instead of reporting an unverified optimum.

## Experiments

| Family | Nodes | Followers | Matched cases | Evidence |
| ---: | ---: | --- | ---: | --- |
| 1 | 42 | 3, 5 | 80 | Rerun and checked |
| 2 | 87 | 5, 8, 12 | 120 | Rerun and checked |
| 3 | 582 | 10, 15, 20 | 120 | Original records |
| 4 | 14,502 | 50, 100, 200 | 6 | Original records |
| 5 | 28,252 | 200, 250, 500 | 6 | Original records |

Families 1–3 use ten replications per follower count and budgets of 5, 10, 20 and 30. The first five replications use unit removal costs and capacities from 1 to 20. The others draw both costs and capacities from 1 to 50. Arcs incident to the source or sink are protected. Families 4–5 use layer-specific ranges and one replication per follower count.

- [Comparison](results/comparison.csv) records the common optimum, wall time in seconds, CCG iterations and final active count. The full model was faster on average in both rerun families. A smaller master can require several solves.
- [Bound history](results/history.csv) records every iteration. The active count excludes the follower identified after that solve. Ties can produce different plans and histories.
- [Archive](results/archive.csv) pairs the original solver summaries by family, follower count, budget and replication. For the two large families, only budgets 500 and 1,000 appeared in both summaries. The raw elapsed times are retained. The original code checked the 600-second CCG limit between iterations, and one run lasted about 3,943 seconds. Its reported lower bounds were based on master objective values and may be unreliable if a master timed out.

## Implementation

[networks.py](networks.py) generates the layered graphs. [solver.py](solver.py) shares the cut formulation between methods, retains the best feasible plan and checks Gurobi status before using its bounds. [benchmark.py](benchmark.py) runs the comparisons. [test_solver.py](test_solver.py) includes exhaustive plan enumeration on a small graph with unequal removal costs.

This repository adapts the original project scripts and notebooks into a reproducible Python workflow. The project report, presentation, raw model exports and large graph files are omitted. See the [model guide](MODEL.md) for the derivation and references.
