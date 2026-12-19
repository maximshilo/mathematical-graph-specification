"""Predicates on submitted witnesses. No inference from failed certificates."""

from collections import deque
from collections.abc import Iterable
from functools import partial

from .advanced import domain, edges, project, scope_of, vertices
from .model import Graph
from .modules import Check


def _diameter(g: Graph, expected: int) -> bool:
    largest = -1
    for v in g.vertices:
        distance = {v: 0}
        queue = deque([v])
        while queue:
            u = queue.popleft()
            for edge in g.incidences(u):
                w = edge.target if edge.source == u else edge.source
                if w not in distance:
                    distance[w] = distance[u] + 1
                    queue.append(w)
        if len(distance) != g.vertex_count:
            return False
        largest = max(largest, max(distance.values()))
    return largest == expected


def _tree(g: Graph, row: dict) -> bool:
    names = row["vertices"]
    adj: dict[str, list[str]] = {v: [] for v in names}
    if not adj or len(adj) != len(names) or len(row["edges"]) != len(adj) - 1:
        return False
    if row["spanning"] and g.vertex_count != len(adj):
        return False
    for key in row["edges"]:
        e = g.edge(key)
        if e.source not in adj or e.target not in adj:
            return False
        adj[e.source].append(e.target)
        adj[e.target].append(e.source)
    todo = [names[0]]
    while todo:
        v = todo.pop()
        todo.extend(adj.pop(v, []))
    return not adj


def _verify(g: Graph, row: dict) -> bool:
    g = project(g, row)
    typ = row["type"]
    vs = row.get("vertices", [])
    names = row.get("edges", [])
    if typ in ("walk", "path", "cycle"):
        if len(vs) != len(names) + 1:
            return False
        for j, key in enumerate(names):
            e = g.edge(key)
            step = vs[j : j + 2]
            if step != [e.source, e.target] and (e.directed or step != [e.target, e.source]):
                return False
        if typ == "cycle":
            return bool(names) and vs[0] == vs[-1] and len(set(vs)) == len(names) == len(set(names))
        return typ == "walk" or len(set(vs)) == len(vs)
    if typ == "partition":
        members = [v for block in row["blocks"] for v in block]
        return len(members) == len(set(members)) == g.vertex_count
    if typ == "coloring":
        labels = row["colors"]
        return (
            len(labels) == g.vertex_count
            and len(set(labels.values())) <= row["bound"]
            and all(labels[e.source] != labels[e.target] for e in g.edges)
        )
    if typ == "clique":
        selected = set(vs)
        adjacent = {
            frozenset([e.source, e.target])
            for e in g.edges
            if e.source in selected and e.target in selected and e.source != e.target
        }
        return (
            len(vs) == len(selected)
            and len(vs) >= row["bound"]
            and 2 * len(adjacent) == len(vs) * (len(vs) - 1)
        )
    if typ == "matching":
        ends = set()
        for key in names:
            e = g.edge(key)
            ends.update([e.source, e.target])
        return len(ends) == 2 * len(names) and len(names) >= row["bound"]
    if typ == "cover":
        cover = set(vs)
        return len(cover) == len(vs) <= row["bound"] and all(
            e.source in cover or e.target in cover for e in g.edges
        )
    if typ == "tree":
        return _tree(g, row)
    if typ == "partial-order":
        pairs = {(a, b) for a, b in row["pairs"]}
        after: dict[str, set[str]] = {v: set() for v in g.vertices}
        for u, v in pairs:
            after[u].add(v)
        return (
            len(pairs) == len(row["pairs"])
            and all(u != v and after[v] <= after[u] for u, v in pairs)
            and all((e.source, e.target) in pairs for e in g.edges)
        )
    return _diameter(g, row["value"])


def structures(g: Graph, data: list, path: str) -> Iterable[Check]:
    stats: dict[str | None, tuple[int, bool, bool]] = {}
    for i, row in enumerate(data):
        p = f"{path}/{i}"
        r = scope_of(g, row, p)
        vs = row.get("vertices", [])
        keys = row.get("edges", [])
        vertices(g, vs, p)
        vertices(g, row.get("colors", {}), p)
        for block in row.get("blocks", []):
            vertices(g, block, p)
        for pair in row.get("pairs", []):
            vertices(g, pair, p)
        edges(g, keys, p, r)
        if r not in stats:
            stats[r] = g.scope_stats(r)
        _, arcs, links = stats[r]
        typ = row["type"]
        cost = (
            1
            + g.vertex_count
            + g.edge_count
            + len(vs)
            + len(keys)
            + sum(map(len, row.get("blocks", [])))
        )
        if typ == "partial-order":
            domain(not links, p)
            cost += len(row["pairs"]) * (1 + g.vertex_count)
        if typ in ("diameter", "clique", "matching", "cover", "tree", "coloring"):
            domain(not arcs, p)
        if typ == "diameter":
            cost *= 1 + g.vertex_count
        yield Check(p, row["kind"], partial(_verify, g, row), cost)
