"""Shared scope and reference rules for the Advanced profile."""

from collections.abc import Iterable
from typing import Any

from .codec import Invalid
from .model import Graph
from .modules import Check, Module


def domain(condition: bool, path: str) -> None:
    if not condition:
        raise Invalid("domain", path)


def vertices(g: Graph, names: Iterable[str], path: str) -> None:
    for name in names:
        domain(name in g.vertices, path)


def edges(g: Graph, names: Iterable[str], path: str, scope: str | None = None) -> None:
    for name in names:
        try:
            e = g.edge(name)
        except KeyError:
            raise Invalid("domain", path) from None
        domain(scope is None or scope in e.relations, path)


def scope_of(g: Graph, row: dict, path: str) -> str | None:
    relation = row.get("relation")
    if relation is not None and relation not in g.relations:
        raise Invalid("relation", path + "/relation")
    return relation


def project(g: Graph, row: dict) -> Graph:
    return g.project(row["relation"]) if "relation" in row else g


def _hypergraph(g: Graph, data: list, path: str) -> list[Check]:
    names: set[str] = set()
    for i, h in enumerate(data):
        p = f"{path}/{i}"
        domain(h["id"] not in names, p)
        names.add(h["id"])
        relations = h.get("relations", ["default"])
        domain(
            len(set(relations)) == len(relations) and all(r in g.relations for r in relations), p
        )
        roles = set()
        for incidence in h["incidences"]:
            vertices(g, [incidence["vertex"]], p)
            roles.add(incidence.get("role", "end"))
        domain(roles in (set(), {"end"}, {"tail", "head"}), p)
    return []


def hyperdegree(
    data: list[dict[str, Any]], vertex: str, *, role: str | None = None, relation: str | None = None
) -> int:
    """Count occurrences in a validated hypergraph payload."""
    if role not in (None, "tail", "head", "end"):
        raise ValueError("unknown role")
    return sum(
        1
        for h in data
        if relation is None or relation in h.get("relations", ["default"])
        for a in h["incidences"]
        if a["vertex"] == vertex and (role is None or a.get("role", "end") == role)
    )


def modules() -> tuple[Module, ...]:
    from . import families, networks, optimization, structures, topology

    return (
        Module("magraspec:hypergraph", "0.1", _hypergraph),
        Module("magraspec:curves", "0.1", topology.curves),
        Module("magraspec:embedding", "0.1", topology.embeddings),
        Module("magraspec:structures", "0.1", structures.structures),
        Module("magraspec:layers", "0.1", networks.layers),
        Module("magraspec:temporal", "0.1", networks.temporal),
        Module("magraspec:optimization", "0.1", optimization.optimization),
        Module("magraspec:families", "0.1", families.families),
    )
