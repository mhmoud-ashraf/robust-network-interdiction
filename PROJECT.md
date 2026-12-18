# Project brief: Maximum flow network interdiction with many followers

**IE 3056: Optimization Under Uncertainty · Final project · Spring 2025**

Adapted from the course report and presentation. The experiments use synthetic graphs.

[Repository overview](README.md) · [Worked notebook](example.ipynb) · [Mathematical model](MODEL.md)

## Research question

Can column-and-constraint generation (CCG) reach the same optimum as the full mixed-integer model without including every capacity scenario in the optimization model from the start?

A *follower* is a maximum-flow calculation under one capacity scenario. Scenarios share the same graph and the same first-stage decision. They are alternatives, not simultaneous users of the network. The robust objective uses the largest scenario flow, not the average.

## Algorithm outline

The **full model** includes every scenario from the start and solves one mixed-integer program. **CCG** solves a series of smaller models. Its key distinction is that *which scenarios are in the model* and *which scenarios are checked* are two different things:

1. Solve the restricted model to obtain a lower bound; omitting scenarios relaxes the full problem.
2. Check the candidate decision against **all** scenarios. Its objective provides a feasible upper bound; retain the best upper bound seen.
3. If the bounds agree, the objective is certified. Otherwise the restricted model needs another scenario block before the next solve.

The [model guide](MODEL.md#column-and-constraint-generation) gives the formal method. The [worked notebook](example.ipynb) shows how to read the bounds in a small synthetic example.

## What the experiments establish

- **Agreement on the reruns.** Both methods reached the same objective on 200 cases across the 42-node and 87-node families. The full model was faster on average in both families.
- **Smaller models are not the same as faster runs.** On the 40 cases with 12 followers, CCG kept an average of 2.7 followers in its final model. It still checked every scenario after each solve.
- **The larger runs are archival evidence.** Some CCG runs found better feasible solutions, but unequal elapsed times and unclosed bounds mean these runs do not establish an equal-time speedup or prove optimality.

See the [rerun data](results/comparison.csv), [bound histories](results/history.csv), and [archived results](results/archive.csv).
