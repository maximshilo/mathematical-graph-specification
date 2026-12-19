"""Layer occurrences and temporal views on a shared binary graph."""

from .advanced import domain, edges, vertices
from .model import Graph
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
