"""Full and restricted minimum-cut formulations for synthetic directed networks."""

from dataclasses import dataclass
from time import perf_counter

import gurobipy as gp
import networkx as nx
from gurobipy import GRB


@dataclass
class Result:
    objective: int
    removed: tuple
    flows: tuple
    history: list
    seconds: float


def responses(graph, removed=()):
    """Evaluate every follower on the same residual graph."""
    residual = nx.DiGraph()
    residual.add_nodes_from(graph)
    blocked = set(removed)
    residual.add_edges_from(e for e in graph.edges if e not in blocked)
    values = []
    for k in range(graph.graph["followers"]):
        for edge in residual.edges:
            residual.edges[edge]["capacity"] = graph.edges[edge]["capacity"][k]
        values.append(nx.maximum_flow_value(residual, graph.graph["source"],
                                            graph.graph["sink"]))
    return tuple(values)


def add_follower(model, graph, x, theta, k):
    """Add one follower's cut partition, crossing indicators and epigraph row."""
    pi = model.addVars(graph.nodes, vtype=GRB.BINARY, name=f"side_{k}")
    beta = model.addVars(graph.edges, vtype=GRB.BINARY, name=f"cross_{k}")
    model.addConstr(pi[graph.graph["source"]] == 0)
    model.addConstr(pi[graph.graph["sink"]] == 1)
    for u, v in graph.edges:
        model.addConstr(beta[u, v] + x.get((u, v), 0) >= pi[v] - pi[u])
    model.addConstr(theta >= gp.quicksum(graph.edges[e]["capacity"][k] * beta[e]
                                          for e in graph.edges))


def solve(graph, budget, *, direct=False, seconds=600):
    """Return a certified plan. A timeout never yields an unproven optimum."""
    if budget < 0 or seconds <= 0:
        raise ValueError("Expected a nonnegative budget and positive time limit")
    start = perf_counter()
    all_ids = range(graph.graph["followers"])
    history, active = [], set()
    best = float("inf")
    with gp.Model("interdiction") as m:
        m.Params.OutputFlag = 0
        m.Params.Threads = 2
        m.Params.MIPGap = 0
        costs = {e: graph.edges[e]["cost"] for e in graph.edges
                 if graph.edges[e]["cost"] is not None}
        x = m.addVars(list(costs), vtype=GRB.BINARY, name="remove")
        theta = m.addVar(name="worst_flow")
        m.setObjective(theta)
        m.addConstr(gp.quicksum(costs[e] * x[e] for e in costs) <= budget)
        if direct:
            for k in all_ids:
                add_follower(m, graph, x, theta, k)
                active.add(k)
        while True:
            remaining = seconds - (perf_counter() - start)
            if remaining <= 0:
                raise TimeoutError("Time limit reached before master solve")
            m.Params.TimeLimit = remaining
            m.optimize()
            if m.Status == GRB.TIME_LIMIT:
                raise TimeoutError("Master solve timed out")
            if m.Status != GRB.OPTIMAL:
                raise RuntimeError(f"Master status {m.Status}")
            lower = m.ObjBound
            removed = tuple(e for e in costs if x[e].X > 0.5)
            flows = responses(graph, removed)
            k = max(all_ids, key=flows.__getitem__)
            if flows[k] < best:
                best, plan, best_flows = flows[k], removed, flows
            history.append((len(active), round(lower, 6), best, k + 1))
            if lower > best + 1e-5:
                raise ArithmeticError("Lower bound exceeds feasible objective")
            if best - lower <= 1e-5:
                return Result(best, plan, best_flows, history, perf_counter() - start)
            if k in active:
                raise ArithmeticError("Active follower violates its master bound")
            add_follower(m, graph, x, theta, k)
            active.add(k)
