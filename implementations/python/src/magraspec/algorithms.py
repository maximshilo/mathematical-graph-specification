"""Linear graph checks over already selected scopes."""

from collections import deque

from .model import MAX_NUMBER, Graph


def applicable(graph: Graph, predicate: str) -> bool:
    if predicate == "connected":
        return True
    if predicate not in ("acyclic", "regular", "order"):
        raise ValueError("unsupported predicate")
    return all(e.directed == (predicate != "regular") for e in graph.edges)


def is_connected(graph: Graph) -> bool:
    if not graph.vertex_count:
        return False
    start = next(iter(graph.vertices))
    seen = {start}
    todo = [start]
    while todo:
        v = todo.pop()
        for edge in graph.incidences(v):
            u = edge.target if edge.source == v else edge.source
            if u not in seen:
                seen.add(u)
                todo.append(u)
    return len(seen) == graph.vertex_count


def is_regular(graph: Graph, degree: int) -> bool:
    if type(degree) is not int or not 0 <= degree <= MAX_NUMBER:
        raise ValueError("invalid degree")
    if not applicable(graph, "regular"):
        raise ValueError("regularity requires undirected edges")
    return all(graph.degree(v) == degree for v in graph.vertices)


def is_acyclic(graph: Graph) -> bool:
    if not applicable(graph, "acyclic"):
        raise ValueError("acyclicity requires directed edges")
    incoming = dict.fromkeys(graph.vertices, 0)
    for e in graph.edges:
        incoming[e.target] += 1
    ready = deque(v for v, k in incoming.items() if k == 0)
    count = 0
    while ready:
        v = ready.popleft()
        count += 1
        for e in graph.incidences(v):
            if e.source == v:
                incoming[e.target] -= 1
                if not incoming[e.target]:
                    ready.append(e.target)
    return count == graph.vertex_count


def verify_order(graph: Graph, order: list[str]) -> bool:
    if not applicable(graph, "order"):
        raise ValueError("order requires directed edges")
    positions = {v: i for i, v in enumerate(order)}
    return (
        len(order) == graph.vertex_count
        and graph.vertices.keys() == positions.keys()
        and all(positions[e.source] < positions[e.target] for e in graph.edges)
    )
