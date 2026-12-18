"""Seeded layered networks from the computational study."""

import random

import networkx as nx

LAYERS = {
    1: (5, 10, 25),
    2: (8, 27, 50),
    3: (30, 100, 450),
    4: (500, 750, 750, 1000, 1250, 1250, 1500, 2500, 5000),
    5: (1250, 1500, 1500, 2250, 2250, 3500, 3500, 5000, 7500),
}
FOLLOWERS = {1: (3, 5), 2: (5, 8, 12), 3: (10, 15, 20), 4: (50, 100, 200), 5: (200, 250, 500)}


def layered(widths, seed):
    rng = random.Random(seed)
    graph = nx.DiGraph()
    layers = []
    for level, width in enumerate((1, *widths, 1)):
        nodes = list(range(len(graph), len(graph) + width))
        graph.add_nodes_from(nodes, subset=level)
        layers.append(nodes)
    graph.add_edges_from((0, v) for v in layers[1])
    for i in range(len(widths) - 1):
        left, right = layers[i + 1], layers[i + 2]
        size = max(widths[i], widths[i + 1])
        count = size + int(rng.uniform(.01, .05) * size)
        # Retain the study's endpoint order and repeated endpoints across layers.
        for side in (left, right):
            while len(side) < count:
                side.extend(side[:count - len(side)])
        for _ in range(10000):
            if len(set(zip(left, right))) >= count:
                break
            rng.shuffle(left)
            rng.shuffle(right)
        else:
            raise ValueError("Could not generate distinct layer edges")
        graph.add_edges_from(zip(left, right))
    graph.add_edges_from((u, len(graph) - 1) for u in layers[-2])
    return graph


def generate(family=1, followers=3, replication=1):
    large = family in (4, 5)
    if family not in LAYERS or followers < 1 or not 1 <= replication <= (1 if large else 10):
        raise ValueError("Invalid family, follower count or replication")
    seed = replication if large else 10 + replication
    graph = layered(LAYERS[family], seed)
    rng = random.Random(seed)
    graph.graph.update(source=0, sink=len(graph) - 1, followers=followers)
    for u, v, edge in graph.edges(data=True):
        if large:
            level = graph.nodes[u]["subset"]
            high = (100, 75, 50, 40, 40, 30, 30, 20, 20, 100)[level]
            low = 50 if level in (0, 9) else 1
            cost_limit = high
        else:
            low, high, cost_limit = (1, 20, 1) if replication <= 5 else (1, 50, 50)
        edge["capacity"] = tuple(rng.randint(low, high) for _ in range(followers))
        edge["cost"] = None if u == 0 or v == len(graph) - 1 else rng.randint(1, cost_limit)
    return graph
