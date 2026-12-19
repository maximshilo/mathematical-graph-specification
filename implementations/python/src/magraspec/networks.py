"""Layer occurrences and temporal views on a shared binary graph."""

from .advanced import domain, edges, vertices
from .model import MAX_NUMBER, Graph
from .modules import Check


def layers(g: Graph, data: list, path: str) -> list[Check]:
    ids: set[str] = set()
    for i, row in enumerate(data):
        p = f"{path}/{i}"
        domain(row["id"] not in ids, p)
        ids.add(row["id"])
        labels = set(row["layers"])
        domain(len(labels) == len(row["layers"]), p)
        entities: dict[tuple[str, str], str] = {}
        used: set[tuple[str, str]] = set()
        for o in row["occurrences"]:
            layer, v, key = o["layer"], o["vertex"], o["entity"]
            vertices(g, [v], p)
            domain(layer in labels and (v, layer) not in entities and (key, layer) not in used, p)
            entities[v, layer] = key
            used.add((key, layer))
        bindings: set[tuple[str, str, str]] = set()
        for link in row["links"]:
            name, a, b = link["edge"], link["fromLayer"], link["toLayer"]
            edges(g, [name], p)
            e = g.edge(name)
            u, v = (e.source, e.target) if e.directed else sorted((e.source, e.target))
            domain((u, a) in entities and (v, b) in entities, p)
            if u == v and not e.directed:
                a, b = sorted((a, b))
            domain((name, a, b) not in bindings, p)
            bindings.add((name, a, b))
            domain((a == b) == (link["type"] == "intra"), p)
            if link["type"] == "transfer":
                domain(entities[u, a] == entities[v, b], p)
    return []


def layer_edges(view: dict, layer: str) -> set[str]:
    """All edges touching a layer in one validated view, including transfers."""
    if layer not in view["layers"]:
        raise KeyError(layer)
    return {link["edge"] for link in view["links"] if layer in (link["fromLayer"], link["toLayer"])}


def temporal(g: Graph, data: list, path: str) -> list[Check]:
    names = set()
    for i, row in enumerate(data):
        p = f"{path}/{i}"
        domain(row["id"] not in names, p)
        names.add(row["id"])
        scheduled = set()
        for s in row["schedules"]:
            key = s["edge"]
            edges(g, [key], p)
            domain(key not in scheduled, p)
            scheduled.add(key)
            previous = None
            for start, end in s["intervals"]:
                domain(start < end and (previous is None or previous <= start), p)
                previous = end
            events = s["events"]
            domain(all(a["at"] <= b["at"] for a, b in zip(events, events[1:], strict=False)), p)
    return []


def snapshot(g: Graph, timeline: dict, tick: int, *, only: set[str] | None = None) -> Graph:
    """Project at one integer tick of a validated timeline. Optionally intersect with named edges."""
    if type(tick) is not int or abs(tick) > MAX_NUMBER:
        raise ValueError("invalid tick")
    inactive = {
        s["edge"]
        for s in timeline["schedules"]
        if not any(a <= tick < b for a, b in s["intervals"])
        and not any(e["at"] == tick for e in s["events"])
    }
    out = Graph(attrs=g.attrs)
    for v, attrs in g.vertices.items():
        out.add_vertex(v, attrs=attrs)
    for name, attrs in g.relations.items():
        out.add_relation(name, attrs=attrs)
    for edge in g.edges:
        if edge.id not in inactive and (only is None or edge.id in only):
            out.add_edge(
                edge.source,
                edge.target,
                id=edge.id,
                directed=edge.directed,
                attrs=edge.attrs,
                relations=edge.relations,
            )
    return out
