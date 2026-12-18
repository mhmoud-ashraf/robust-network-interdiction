# Maximum flow network interdiction with many followers

*Project case study: when a smaller model is not faster*

**IE 3056: Optimization Under Uncertainty · Spring 2025**

This case study follows the problem, methodology, and experiments in the course report and presentation. The timing comparison below uses the repository’s later reruns; the original large-instance results are kept separate.

## Problem: one decision, many capacity scenarios

The classical model uses one set of capacities. This project studies a fixed synthetic graph with several capacity scenarios, called *followers*. Each follower computes its own maximum flow on the same remaining graph. The objective uses the largest of those flows, not their average.

## Method: full model versus scenario generation

The report starts with the max-flow/min-cut relationship to express all follower scenarios in one mixed-integer model. The project then asks whether **column-and-constraint generation (CCG)** can obtain the same objective while keeping fewer scenarios in the model. The full formulation includes every scenario up front; CCG uses a restricted model and checks its results against all scenarios. The [model guide](MODEL.md#column-and-constraint-generation) has the algorithm outline, and the [notebook](example.ipynb) shows a worked example.

## Results: CCG won more often, but lost on average

Both formulations reached the same objective in all 200 rerun cases.

| Synthetic graph family | Cases where CCG was faster | Average time saved when CCG won | Average time added when CCG lost |
| --- | ---: | ---: | ---: |
| 42 nodes | 48 of 80 | 5.4 ms | 16.1 ms |
| 87 nodes | 78 of 120 | 17.6 ms | 78.3 ms |

Calculated from the paired wall times in [the rerun data](results/comparison.csv). CCG was faster on most cases in both families. But its slower runs cost more time than its faster runs saved, so the full model had the lower **mean** runtime in both families. These are short solves from one benchmark run; the exact timing differences can vary by machine and solver version.

### What got smaller?

On the 40 cases with 12 capacity scenarios, CCG included an average of **2.7 of 12** in the final optimization model. It still evaluated each candidate across all scenarios. That distinction matters: the number of scenarios in the final model does not count the earlier solves or the scenario checks. The benchmark records total wall time, so it cannot isolate which of those costs explains each slower run.

## Limits and next experiment

The original large runs showed promising feasible solutions for CCG, but the two methods did not run for equal elapsed times and their bounds had not closed. A stronger follow-up would give both methods the same wall-clock budget and compare how their best feasible objectives and certified bounds improve over time. That would show whether one method finds a good solution earlier, proves its quality sooner, or both.

[Repository overview](README.md) · [Worked example](example.ipynb) · [Algorithm and formulation](MODEL.md) · [Archived large runs](results/archive.csv)
