# From follower flows to a robust cut model

[Project overview](README.md) · [Implementation](solver.py)

## One decision, many responses

The directed graph has source $s$, sink $t$, and capacities $c^k_{uv}$ for each follower $k$. A binary decision $x_{uv}$ removes an arc for every follower, at cost $b_{uv}$. The total cost cannot exceed $B$. Protected arcs always have $x_{uv}=0$.

For a fixed plan, $F_k(x)$ is the maximum source-to-sink flow under residual capacities $c^k_{uv}(1-x_{uv})$. Followers are alternative scenarios. They do not compete for shared capacity.

$$
\min_{x}\ \max_{k\in K} F_k(x)
\qquad \text{subject to}\quad \sum_{(u,v)} b_{uv}x_{uv}\le B.
$$

## Full formulation

By max-flow/min-cut duality each follower can be represented by a cut. Let $\pi^k_v$ indicate membership on the sink side. A binary variable $\beta^k_{uv}$ counts a surviving arc that crosses from the source side to the sink side. Minimize $\theta$ subject to the shared budget, binary domains and these constraints for each follower.

$$
\begin{aligned}
\pi^k_s &=0,\qquad \pi^k_t=1,\\
\beta^k_{uv}+x_{uv} &\ge \pi^k_v-\pi^k_u && \forall (u,v),\\
\theta &\ge \sum_{(u,v)} c^k_{uv}\beta^k_{uv}.
\end{aligned}
$$

For a surviving arc directed across the cut, the right side is one, forcing its capacity to be counted. Removing the arc allows its contribution to fall to zero. Each follower may choose a different minimum cut, while all share the same removal plan.

## Column-and-constraint generation

1. Begin with the budget and a nonnegative objective variable. No follower is active.
2. Solve the restricted master. Omitting followers relaxes the full problem, giving a lower bound.
3. Remove the chosen arcs from a copy of the graph. NetworkX computes each remaining maximum flow. Their maximum gives a feasible upper bound. Keep the best plan so far.
4. Stop when the bounds agree within $10^{-5}$. Otherwise add the worst follower’s variables and constraints to the existing master and repeat.

An active follower cannot violate its own optimized cut block. Each nonterminal round therefore adds a new follower. With exact master solves, the algorithm needs at most $|K|+1$ master solves, counting the empty start.

| Example iteration | Active followers | Lower bound | Best upper bound | Worst follower ID |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 0 | 63 | 3 |
| 2 | 1 | 21 | 44 | 2 |
| 3 | 2 | 28 | 28 | 1 |

Follower 1 ties follower 3 at the last step. The bounds already agree, so adding another block is unnecessary. The ID reported for ties is the first maximizing follower.

## Timing and scope

The solver passes the remaining time allowance to each master solve. Model construction and individual NetworkX flow evaluations cannot be interrupted by Gurobi’s time limit. The default budget for solver work is 600 seconds per method. Recorded wall times include setup and follower evaluation. The historical full-model timings instead use solver runtime.

The synthetic benchmark studies discrete follower capacities, complete knowledge of the scenarios and one fixed removal decision. It does not model repeated decisions or changes to the graph over time.

## Selected references from the final report

- R. Wood (1993). *Deterministic network interdiction*. Mathematical and Computer Modelling, 17(2), 1–18.
- B. Zeng and L. Zhao (2013). *Solving two-stage robust optimization problems using a column-and-constraint generation method*. Operations Research Letters, 41(5), 457–461.
- N. O. Baycik (2022). *Machine learning based approaches to solve the maximum flow network interdiction problem*. Computers & Industrial Engineering, 167, 107873.
