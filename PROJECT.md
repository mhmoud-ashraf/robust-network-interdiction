# When a smaller optimization model is not faster

**IE 3056: Optimization Under Uncertainty · Spring 2025**

I used this course project to test a practical trade-off: is it better to give a solver every scenario up front, or to start with a smaller model and add scenarios as needed? I compared a full mixed-integer model with column-and-constraint generation (CCG) on synthetic maximum-flow benchmarks. Both methods found the same objective in all 200 rerun cases.

## CCG won more often, but lost on average

| Synthetic graph family | Cases where CCG was faster | Average time saved when CCG won | Average time added when CCG lost |
| --- | ---: | ---: | ---: |
| 42 nodes | 48 of 80 | 5.4 ms | 16.1 ms |
| 87 nodes | 78 of 120 | 17.6 ms | 78.3 ms |

Calculated from the paired wall times in [the rerun data](results/comparison.csv). CCG was faster on most cases in both families. But its slower runs cost more time than its faster runs saved, so the full model had the lower **mean** runtime in both families. These are short solves from one benchmark run; the exact timing differences can vary by machine and solver version.

## What got smaller?

On the 40 cases with 12 capacity scenarios, CCG included an average of **2.7 of 12** in the final optimization model. It still evaluated each candidate across all scenarios. That distinction matters: the number of scenarios in the final model does not count the earlier solves or the scenario checks. The benchmark records total wall time, so it cannot isolate which of those costs explains each slower run.

## What I would test next

The original large runs showed promising feasible solutions for CCG, but the two methods did not run for equal elapsed times and their bounds had not closed. A stronger follow-up would give both methods the same wall-clock budget and compare how their best feasible objectives and certified bounds improve over time. That would show whether one method finds a good solution earlier, proves its quality sooner, or both.

[Repository overview](README.md) · [Worked example](example.ipynb) · [Algorithm and formulation](MODEL.md) · [Archived large runs](results/archive.csv)
