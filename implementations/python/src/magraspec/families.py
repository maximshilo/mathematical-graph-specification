"""Closed-form sizes before allocation. No evaluation of source expressions."""

from collections.abc import Iterable
from decimal import Decimal
from functools import partial

from .advanced import domain
from .codec import Invalid, LimitExceeded
from .model import MAX_NUMBER, Graph
from .modules import Check


def _index(x: object) -> int:
    if type(x) is int or (isinstance(x, Decimal) and x.is_finite() and x == x.to_integral_value()):
        if 0 <= x <= MAX_NUMBER:
            return int(x)
    raise ValueError("invalid family parameter")


def size(record: dict) -> tuple[int, int]:
    n = _index(record["n"])
    if record["family"] == "complete":
        return n, n * (n - 1) // 2
    if record["family"] == "cycle" and n >= 3:
        return n, n
    if record["family"] == "petersen" and 0 < 2 * _index(record["k"]) < n:
        return 2 * n, 3 * n
    raise ValueError("unsupported family or parameters")


def expand(record: dict, *, max_items: int) -> Graph:
    """Expand a validated family under a caller-supplied vertex plus edge cap."""
    count, links = size(record)
    if type(max_items) is not int or max_items < 0:
        raise ValueError("expected a nonnegative expansion budget")
    if count + links > max_items:
        raise LimitExceeded("family expansion exceeds item budget")
    labels = record.get("labels")
    if labels is None:
        labels = [str(i) for i in range(count)]
    if len(labels) != count:
        raise ValueError("incorrect label count")
    g = Graph(labels)
    n = int(record["n"])
    for i in range(n):
        if record["family"] == "complete":
            for j in range(i + 1, n):
                g.add_edge(labels[i], labels[j])
        else:
            g.add_edge(labels[i], labels[(i + 1) % n])
            if record["family"] == "petersen":
                g.add_edge(labels[i], labels[n + i])
                g.add_edge(labels[n + i], labels[n + (i + int(record["k"])) % n])
    return g


def _matches(g: Graph, row: dict) -> bool:
    if size(row) != (g.vertex_count, g.edge_count):
        return False
    return g == expand(row, max_items=g.vertex_count + g.edge_count)


def families(g: Graph, data: list, path: str) -> Iterable[Check]:
    for i, row in enumerate(data):
        p = f"{path}/{i}"
        try:
            count, links = size(row)
        except ValueError:
            raise Invalid("domain", p) from None
        if "labels" in row:
            domain(len(row["labels"]) == len(set(row["labels"])) == count, p)
        if "kind" in row:
            yield Check(
                p,
                row["kind"],
                partial(_matches, g, row),
                1 + count + links + g.vertex_count + g.edge_count,
            )
