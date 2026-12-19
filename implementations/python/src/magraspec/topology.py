"""Orientable ribbon maps. Each loop has two independently addressable darts."""

from collections import Counter
from collections.abc import Iterable
from functools import partial

from .advanced import domain, edges, project, scope_of, vertices
from .model import Graph
from .modules import Check

Dart = tuple[str, int]


def curves(g: Graph, data: list, path: str) -> list[Check]:
    seen: set[str] = set()
    for i, row in enumerate(data):
        p = f"{path}/{i}"
        edges(g, [row["edge"]], p)
        domain(row["edge"] not in seen, p)
        seen.add(row["edge"])
    return []


def _canonical(face: list[Dart]) -> tuple[Dart, ...]:
    start = face.index(min(face))
    return tuple(face[start:] + face[:start])


def surface(g: Graph, rotation: dict) -> tuple[int, list[list[Dart]]]:
    """Return total genus and facial walks, excluding the empty walks of isolates."""
    if g.vertices.keys() != rotation.keys():
        raise ValueError("a rotation is needed at every vertex")
    origin: dict[Dart, str] = {}
    for e in g.edges:
        if e.id is None:
            raise ValueError("all edges must be named")
        a, b = sorted((e.source, e.target))
        origin[e.id, 0] = a
        origin[e.id, 1] = b
    succ: dict[Dart, Dart] = {}
    isolates = 0
    for v, items in rotation.items():
        ds = [(key, j) for key, j in items]
        if not ds:
            isolates += 1
        for i, d in enumerate(ds):
            if origin.get(d) != v or d in succ:
                raise ValueError("misplaced or duplicate dart")
            succ[d] = ds[(i + 1) % len(ds)]
    if len(succ) != len(origin):
        raise ValueError("incomplete rotation")
    unseen = set(g.vertices)
    components = 0
    while unseen:
        components += 1
        todo = [unseen.pop()]
        while todo:
            for key, side in rotation[todo.pop()]:
                other = origin[key, 1 - side]
                if other in unseen:
                    unseen.remove(other)
                    todo.append(other)
    faces: list[list[Dart]] = []
    pending = set(succ)
    for dart in succ:
        if dart not in pending:
            continue
        face: list[Dart] = []
        while dart in pending:
            pending.remove(dart)
            face.append(dart)
            dart = succ[dart[0], 1 - dart[1]]
        faces.append(face)
    return (2 * components - g.vertex_count + g.edge_count - len(faces) - isolates) // 2, faces


def _verify(g: Graph, row: dict) -> bool:
    try:
        genus, faces = surface(project(g, row), row["rotation"])
    except ValueError:
        return False
    if genus != row["genus"]:
        return False
    if "faces" not in row:
        return True
    provided = [[(e, i) for e, i in f] for f in row["faces"]]
    return Counter(map(_canonical, provided)) == Counter(map(_canonical, faces))


def embeddings(g: Graph, data: list, path: str) -> Iterable[Check]:
    for i, row in enumerate(data):
        p = f"{path}/{i}"
        r = scope_of(g, row, p)
        vertices(g, row["rotation"], p)
        size = 1 + g.vertex_count + g.edge_count
        for group in (row["rotation"].values(), row.get("faces", [])):
            for darts in group:
                edges(g, (e for e, _ in darts), p, r)
                size += len(darts)
        yield Check(p, row["kind"], partial(_verify, g, row), size)
