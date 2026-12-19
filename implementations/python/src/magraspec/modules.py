"""Locally registered module versions and structural checks."""

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from functools import partial
from typing import Any

from . import algorithms
from .codec import Invalid
from .model import CONSTRAINTS, GEOMETRY, ORDER, Document, Graph


@dataclass(frozen=True)
class Check:
    path: str
    code: str
    evaluate: Callable[[], bool | None]
    cost: int = 1


@dataclass(frozen=True)
class Module:
    name: str
    version: str
    prepare: Callable[[Graph, Any, str], Iterable[Check]]
    dependencies: tuple[tuple[str, str], ...] = ()


def _geometry(graph: Graph, data: dict, path: str) -> list[Check]:
    for name in sorted(data["positions"]):
        if name not in graph.vertices:
            raise Invalid(
                "vertex", path + "/positions/" + name.replace("~", "~0").replace("/", "~1")
            )
    return []


def _evaluate(g: Graph, row: dict) -> bool:
    if "relation" in row:
        g = g.project(row["relation"])
    if "order" in row:
        return algorithms.verify_order(g, row["order"])
    if row["predicate"] == "regular":
        return algorithms.is_regular(g, int(row["degree"]))
    if row["predicate"] == "connected":
        return algorithms.is_connected(g)
    return algorithms.is_acyclic(g)


def _statements(graph: Graph, data: list, path: str) -> Iterable[Check]:
    stats: dict[str | None, tuple[int, bool, bool]] = {}
    for index, row in enumerate(data):
        target = path + "/" + str(index)
        scope = row.get("relation")
        if scope is not None and scope not in graph.relations:
            raise Invalid("relation", target + "/relation")
        for i, name in enumerate(row.get("order", [])):
            if name not in graph.vertices:
                raise Invalid("vertex", target + "/order/" + str(i))
        if scope not in stats:
            stats[scope] = graph.scope_stats(scope)
        size, arcs, links = stats[scope]
        predicate = row.get("predicate", "order")
        if (predicate == "regular" and arcs) or (predicate in ("acyclic", "order") and links):
            raise Invalid("domain", target)
        yield Check(
            target,
            row.get("kind", "order"),
            partial(_evaluate, graph, row),
            1 + graph.vertex_count + size + len(row.get("order", [])),
        )


STANDARD = (
    Module(CONSTRAINTS, "0.1", _statements),
    Module(GEOMETRY, "0.1", _geometry),
    Module(ORDER, "0.1", _statements),
)


class Registry:
    def __init__(self, profile: str = "Standard"):
        if profile not in ("Core", "Standard", "Advanced"):
            raise ValueError("unknown profile")
        self._modules = {(m.name, m.version): m for m in STANDARD if profile != "Core"}
        self.advanced = profile == "Advanced"
        if self.advanced:
            from .advanced import modules

            self._modules.update(((m.name, m.version), m) for m in modules())

    def register(self, module: Module) -> None:
        key = (module.name, module.version)
        if module.name.startswith("magraspec:") or key in self._modules:
            raise ValueError("reserved or duplicate module")
        self._modules[key] = module

    def resolve(self, doc: Document) -> dict[str, Module | None]:
        records = doc.modules
        selected = {k: self._modules.get((k, records[k]["version"])) for k in sorted(records)}
        issues = set()
        visiting: list[str] = []
        visited = set()

        def visit(k: str) -> None:
            module = selected[k]
            if module is None or k in visited:
                return
            if k in visiting:
                issues.update(visiting[visiting.index(k) :])
                return
            visiting.append(k)
            for dep, version in module.dependencies:
                if (
                    not selected.get(dep)
                    or records[dep]["version"] != version
                    or records[k]["required"]
                    and not records[dep]["required"]
                ):
                    issues.add(k)
                else:
                    visit(dep)
            visiting.pop()
            visited.add(k)

        for k in selected:
            visit(k)
        if issues:
            raise Invalid("dependency", "/modules/" + min(issues))
        return selected
