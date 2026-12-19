"""Integral flow, cut and residual price certificates."""

from collections.abc import Iterable
from decimal import Decimal
from functools import partial

from .advanced import domain, edges, project, scope_of, vertices
from .model import Graph
from .modules import Check


def _integer(x: object) -> int | None:
    if type(x) is int or isinstance(x, Decimal) and x == x.to_integral_value():
        return int(x)
    return None


def _verify(g: Graph, row: dict) -> bool:
    g = project(g, row)
    objective = row["test"]
    source, sink = row["source"], row["sink"]
    cut = set(row.get("side", []))
    if "side" in row and (len(cut) != len(row["side"]) or source not in cut or sink in cut):
        return False
    prices = {v: int(p) for v, p in row.get("prices", {}).items()}
    if "prices" in row and len(prices) != g.vertex_count:
        return False
    net = dict.fromkeys(g.vertices, 0)
    total = capacity = 0
    valid = True
    for e in g.edges:
        u, v = e.source, e.target
        limit = _integer(e.attrs["capacity"])
        assert limit is not None
        if u in cut and v not in cut:
            capacity += limit
        if objective == "cut":
            continue
        flow = int(row["flow"].get(e.id, 0))
        valid &= 0 <= flow <= limit
        net[u] += flow
        net[v] -= flow
        if "prices" in row:
            cost = _integer(e.attrs["cost"])
            assert cost is not None
            total += cost * flow
            reduced = cost + prices[u] - prices[v]
            if flow < limit and reduced < 0 or flow > 0 and reduced > 0:
                return False
    value = row["value"]
    if objective == "cut":
        return capacity == value
    balanced = all(
        delta == (value if v == source else -value if v == sink else 0) for v, delta in net.items()
    )
    if objective == "balance":
        return balanced
    if not valid or not balanced:
        return False
    if objective == "maximum":
        return capacity == value
    if objective == "minimum-cost":
        return total == row["total"]
    return True


def optimization(g: Graph, data: list, path: str) -> Iterable[Check]:
    seen: set[tuple[str | None, bool]] = set()
    for i, row in enumerate(data):
        p = f"{path}/{i}"
        r = scope_of(g, row, p)
        vertices(g, [row["source"], row["sink"]], p)
        domain(row["source"] != row["sink"], p)
        edges(g, row.get("flow", {}), p, r)
        vertices(g, row.get("prices", {}), p)
        vertices(g, row.get("side", []), p)
        costs = row["test"] == "minimum-cost"
        if (r, costs) not in seen:
            for e in project(g, row).edges:
                domain(e.directed and e.id is not None, p)
                cap = _integer(e.attrs.get("capacity"))
                domain(cap is not None and cap >= 0, p)
                if costs:
                    domain(_integer(e.attrs.get("cost")) is not None, p)
            seen.add((r, costs))
        yield Check(
            p,
            row["kind"],
            partial(_verify, g, row),
            1 + g.vertex_count + g.edge_count + len(row.get("side", [])),
        )
