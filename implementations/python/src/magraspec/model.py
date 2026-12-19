"""Finite attributed multigraphs. No serialization or adapter dependencies."""

from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from decimal import Decimal
from types import MappingProxyType
from typing import Any

MAX_NUMBER = 9007199254740991
Scalar = str | int | Decimal | bool | None
Attrs = Mapping[str, Scalar]
CONSTRAINTS = "magraspec:constraints"
ORDER = "magraspec:order"
GEOMETRY = "magraspec:geometry"


def identifier(value: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError("expected a nonempty string identifier")
    value.encode("utf8")
    return value


def _attrs(values: Attrs | None) -> Attrs:
    data = dict(values) if values is not None else {}
    for k, v in data.items():
        identifier(k)
        if isinstance(v, str):
            v.encode("utf8")
        elif isinstance(v, (int, Decimal)):
            if (
                isinstance(v, Decimal)
                and not v.is_finite()
                or (abs(v) if isinstance(v, int) else v.copy_abs()) > MAX_NUMBER
            ):
                raise ValueError("number outside MaGraSpec domain")
        elif v is not None:
            raise TypeError("use int or Decimal for numbers, not float")
    return MappingProxyType(data)


def _key(attrs: Attrs) -> tuple:
    # Python equates False with zero. MaGraSpec equates only numeric values.
    return tuple(sorted((k, isinstance(v, bool), v) for k, v in attrs.items()))


@dataclass(frozen=True, slots=True, eq=False)
class Edge:
    source: str
    target: str
    directed: bool
    id: str | None
    relations: frozenset[str]
    attrs: Attrs

    def key(self) -> tuple:
        ends = (self.source, self.target)
        return (
            ends if self.directed else tuple(sorted(ends)),
            self.directed,
            self.id,
            self.relations,
            _key(self.attrs),
        )


class Graph:
    """Mutable graph builder with separate namespace and incidence indices."""

    def __init__(
        self,
        vertices: Iterable[str] = (),
        edges: Iterable[tuple[str, str]] = (),
        *,
        directed: bool = False,
        attrs: Attrs | None = None,
    ):
        if type(directed) is not bool:
            raise TypeError("direction must be Boolean")
        self._directed = directed
        self._attrs = _attrs(attrs)
        self._vertices: dict[str, Attrs] = {}
        self._relations: dict[str, Attrs] = {"default": _attrs(None)}
        self._edges: dict[Edge, None] = {}
        self._names: dict[str, Edge] = {}
        self._members: dict[str, dict[Edge, None]] = {"default": {}}
        self._inc: dict[str, list[Edge]] = {}
        self._explicit_default = False
        self._frozen = False
        for v in vertices:
            self.add_vertex(v)
        for u, v in edges:
            self.add_edge(u, v)

    @property
    def vertices(self) -> Mapping[str, Attrs]:
        return MappingProxyType(self._vertices)

    @property
    def relations(self) -> Mapping[str, Attrs]:
        return MappingProxyType(self._relations)

    @property
    def attrs(self) -> Attrs:
        return self._attrs

    @property
    def edges(self) -> tuple[Edge, ...]:
        return tuple(self._edges)

    @property
    def vertex_count(self) -> int:
        return len(self._vertices)

    @property
    def edge_count(self) -> int:
        return len(self._edges)

    def _editable(self) -> None:
        if self._frozen:
            raise ValueError("read-only graph projection")

    def add_vertex(self, name: str, *, attrs: Attrs | None = None) -> None:
        self._editable()
        if identifier(name) in self._vertices:
            raise ValueError(f"duplicate vertex {name!r}")
        self._vertices[name] = _attrs(attrs)
        self._inc[name] = []

    def add_vertices(self, *names: str) -> None:
        for name in names:
            self.add_vertex(name)

    def add_relation(self, name: str, *, attrs: Attrs | None = None) -> None:
        self._editable()
        if identifier(name) in self._relations and (name != "default" or self._explicit_default):
            raise ValueError(f"duplicate relation {name!r}")
        self._relations[name] = _attrs(attrs)
        self._members.setdefault(name, {})
        if name == "default":
            self._explicit_default = True

    def add_edge(
        self,
        source: str,
        target: str,
        *,
        id: str | None = None,
        directed: bool | None = None,
        relations: Iterable[str] = ("default",),
        attrs: Attrs | None = None,
        weight: int | Decimal | None = None,
    ) -> Edge:
        self._editable()
        for end in (source, target):
            if identifier(end) not in self._vertices:
                raise ValueError(f"unknown vertex {end!r}")
        if id is not None and identifier(id) in self._names:
            raise ValueError(f"duplicate edge {id!r}")
        if directed is None:
            directed = self._directed
        if type(directed) is not bool or isinstance(relations, str):
            raise TypeError("invalid direction or memberships")
        names = tuple(identifier(n) for n in relations)
        if (
            not names
            or len(set(names)) != len(names)
            or any(n not in self._relations for n in names)
        ):
            raise ValueError("expected distinct declared relations")
        data = dict(attrs or {})
        if weight is not None:
            if "weight" in data:
                raise ValueError("duplicate weight")
            data["weight"] = weight
        if "weight" in data and type(data["weight"]) not in (int, Decimal):
            raise TypeError("weight must be numeric")
        edge = Edge(source, target, directed, id, frozenset(names), _attrs(data))
        self._insert(edge)
        return edge

    def _insert(self, e: Edge) -> None:
        self._edges[e] = None
        if e.id is not None:
            self._names[e.id] = e
        for r in e.relations:
            self._members[r][e] = None
        for v in (e.source, e.target):
            self._inc[v].append(e)

    def edge(self, name: str) -> Edge:
        return self._names[name]

    def remove_edge(self, edge: Edge | str) -> None:
        self._editable()
        e = self.edge(edge) if isinstance(edge, str) else edge
        del self._edges[e]
        if e.id is not None:
            del self._names[e.id]
        for r in e.relations:
            del self._members[r][e]
        for v in (e.source, e.target):
            self._inc[v].remove(e)

    def remove_vertex(self, name: str) -> None:
        self._editable()
        if self._inc[name]:
            raise ValueError("remove incident edges first")
        del self._vertices[name]
        del self._inc[name]

    def degree(self, name: str) -> int:
        return len(self._inc[name])

    def incidences(self, name: str) -> tuple[Edge, ...]:
        return tuple(self._inc[name])

    def scope_stats(self, relation: str | None) -> tuple[int, bool, bool]:
        edges = self._edges if relation is None else self._members[relation]
        return len(edges), any(e.directed for e in edges), any(not e.directed for e in edges)

    def project(self, relation: str) -> "Graph":
        """Read-only snapshot. Shared edges keep their original identities."""
        selected = self._members[relation]
        g = Graph(attrs=self.attrs)
        g._vertices = self._vertices.copy()
        g._inc = {v: [] for v in g.vertices}
        g._relations = self._relations.copy()
        g._members = {n: {} for n in g._relations}
        for e in selected:
            g._insert(e)
        g._frozen = True
        return g

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Graph):
            return NotImplemented

        def signature(g: Graph) -> tuple:
            return (
                _key(g.attrs),
                {v: _key(a) for v, a in g.vertices.items()},
                {r: _key(a) for r, a in g.relations.items()},
                Counter(e.key() for e in g._edges),
            )

        return signature(self) == signature(other)


@dataclass(eq=False)
class Document:
    graph: Graph = field(default_factory=Graph)
    metadata: dict[str, Any] = field(default_factory=dict)
    modules: dict[str, Any] = field(default_factory=dict)
    _opaque_snapshot: str | None = field(default=None, init=False, repr=False)

    def _records(self, key: str) -> list:
        record = self.modules.setdefault(key, {"version": "0.1", "required": True, "data": []})
        if record["version"] != "0.1":
            raise ValueError("different module version already present")
        return record["data"]

    def _statement(self, kind: str, predicate: str, **parameters: Any) -> None:
        self._records(CONSTRAINTS).append(dict(kind=kind, predicate=predicate, **parameters))

    def require(self, predicate: str, **parameters: Any) -> None:
        self._statement("require", predicate, **parameters)

    def claim(self, predicate: str, **parameters: Any) -> None:
        self._statement("claim", predicate, **parameters)

    def add_topological_order(
        self, vertices: Iterable[str], *, relation: str | None = None
    ) -> None:
        row: dict[str, Any] = {"order": list(vertices)}
        if relation is not None:
            row["relation"] = relation
        self._records(ORDER).append(row)
