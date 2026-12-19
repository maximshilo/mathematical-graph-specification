"""Strict JSON decoding, shape checks and conversion to the abstract model."""

import json
import math
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from functools import lru_cache
from importlib.resources import files
from typing import Any

from jsonschema import Draft202012Validator, validators

from .model import Document, Graph


@dataclass(frozen=True)
class Limits:
    max_bytes: int = 16 * 1024 * 1024
    max_depth: int = 64
    max_items: int = 1_000_000
    max_number: int = 1024
    max_exponent: int = 10000
    max_work: int = 10_000_000
    seconds: float = 30

    def __post_init__(self):
        if not math.isfinite(self.seconds) or any(x < 0 for x in vars(self).values()):
            raise ValueError("limits must be nonnegative")


class LimitExceeded(Exception):
    """Configured budget exhausted."""


class Invalid(ValueError):
    def __init__(self, code: str, path: str = ""):
        self.code = code
        self.path = path
        super().__init__(f"{code} at {path or '<root>'}")


def resource(name: str) -> dict:
    return json.loads((files("magraspec") / "resources" / name).read_bytes())


@lru_cache
def _schema(name: str = "magraspec-0.1.schema.json") -> Any:
    # JSON Schema's integer includes integral decimals such as 2.0.
    checker = Draft202012Validator.TYPE_CHECKER.redefine(
        "integer",
        lambda _, x: type(x) is int or isinstance(x, Decimal) and x == x.to_integral_value(),
    )
    cls = validators.extend(Draft202012Validator, type_checker=checker)
    return cls(resource(name))


def _scan(text: str, limits: Limits) -> None:
    # Guard depth before recursive decoding, ignoring brackets inside strings.
    depth = 0
    quoted = escaped = False
    for c in text:
        if quoted:
            if escaped:
                escaped = False
            elif c == "\\":
                escaped = True
            elif c == '"':
                quoted = False
        elif c == '"':
            quoted = True
        elif c in "[{":
            depth += 1
            if depth > limits.max_depth:
                raise LimitExceeded
        elif c in "]}":
            depth -= 1


def _parse(raw: bytes | str, limits: Limits) -> Any:
    if len(raw) > limits.max_bytes:
        raise LimitExceeded
    duplicate = False

    def mapping(items: list) -> dict:
        nonlocal duplicate
        d = dict(items)
        duplicate |= len(d) != len(items)
        for key, _ in items:
            key.encode("utf8")
        return d

    def number(token: str) -> int | Decimal:
        if len(token) > limits.max_number:
            raise LimitExceeded
        exponent = token.lower().partition("e")[2]
        if exponent and abs(int(exponent)) > limits.max_exponent:
            raise LimitExceeded
        if not exponent and "." not in token:
            return int(token)
        return Decimal(token)

    def reject(token: str) -> None:
        raise Invalid("syntax")

    try:
        text = raw.decode("utf8") if isinstance(raw, bytes) else raw
        if len(text.encode("utf8")) > limits.max_bytes:
            raise LimitExceeded
        _scan(text, limits)
        d = json.loads(
            text,
            object_pairs_hook=mapping,
            parse_int=number,
            parse_float=number,
            parse_constant=reject,
        )
        # Validate every decoded string, including overwritten duplicate members.
        if "\\u" in text:
            for literal in re.finditer(r'"(?:[^"\\]|\\.)*"', text):
                if "\\u" in literal[0]:
                    json.loads(literal[0]).encode("utf8")
    except (ValueError, InvalidOperation) as exc:
        raise Invalid("syntax") from exc
    if duplicate:
        raise Invalid("duplicate-key")
    return d


def _count(d: Any, limits: Limits) -> int:
    stack = [d]
    count = 0
    while stack:
        v = stack.pop()
        count += 1
        if count > limits.max_items:
            raise LimitExceeded
        if isinstance(v, list):
            stack.extend(v)
        elif isinstance(v, dict):
            stack.extend(v.values())
    return count


def decode(raw: bytes | str, limits: Limits, *, advanced: bool = False) -> dict:
    d = _parse(raw, limits)
    ver = d.get("magraspec") if isinstance(d, dict) else None
    if (
        isinstance(ver, str)
        and ver != "0.1"
        and re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", ver)
    ):
        raise Invalid("version", "/magraspec")
    _count(d, limits)
    if not _schema().is_valid(d) or (
        advanced and not _schema("advanced-0.1.schema.json").is_valid(d)
    ):
        raise Invalid("schema")
    return d


def construct(data: dict) -> Document:
    graph = Graph(directed=data.get("directed", False), attrs=data.get("attrs"))
    for group in ("vertices", "relations", "edges"):
        seen = set()
        for i, row in enumerate(data.get(group, [])):
            obj = row if isinstance(row, dict) else {}
            name = row if isinstance(row, str) else obj.get("id")
            if name is None:
                continue
            if name in seen:
                raise Invalid("duplicate-id", f"/{group}/{i}" + ("/id" if obj else ""))
            seen.add(name)
            if group == "vertices":
                graph.add_vertex(name, attrs=obj.get("attrs"))
            elif group == "relations":
                graph.add_relation(name, attrs=obj.get("attrs"))
    for i, row in enumerate(data["edges"]):
        path = f"/edges/{i}/"
        pair = isinstance(row, list)
        obj = {"from": row[0], "to": row[1]} if pair else row
        for j, key in enumerate(("from", "to")):
            if obj[key] not in graph.vertices:
                raise Invalid("vertex", path + (str(j) if pair else key))
        names = obj.get("relations", ["default"])
        for j, r in enumerate(names):
            if r not in graph.relations:
                raise Invalid("relation", path + "relations/" + str(j))
        graph.add_edge(
            obj["from"],
            obj["to"],
            id=obj.get("id"),
            directed=obj.get("directed"),
            relations=names,
            attrs=obj.get("attrs"),
        )
    return Document(graph, data.get("metadata", {}), data.get("modules", {}))


def encode(value: Any) -> str:
    """Deterministic, exact numeric output without floating-point conversion."""
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError("nonfinite decimal")
        if not value:
            return "0"
        sign, digits, exp = value.as_tuple()
        assert isinstance(exp, int)
        coeff = "".join(map(str, digits)).rstrip("0")
        exp += len(digits) - len(coeff)
        prefix = "-" if sign else ""
        if 0 <= exp <= 16:
            return prefix + coeff + "0" * exp
        if -64 <= exp < 0:
            coeff = coeff.zfill(1 - exp)
            return prefix + coeff[:exp] + "." + coeff[exp:]
        return prefix + coeff + "e" + str(exp)
    if isinstance(value, list):
        return "[" + ",".join(map(encode, value)) + "]"
    if isinstance(value, dict):
        if not all(isinstance(k, str) for k in value):
            raise TypeError("map keys must be strings")
        return "{" + ",".join(encode(k) + ":" + encode(value[k]) for k in sorted(value)) + "}"
    if not isinstance(value, (str, bool, int, type(None))):
        raise TypeError("use Decimal for fractions")
    return json.dumps(value, ensure_ascii=False)


def representation(doc: Document) -> dict:
    g = doc.graph

    def named(items: Any) -> list:
        return [k if not items[k] else {"id": k, "attrs": dict(items[k])} for k in sorted(items)]

    edges: list[Any] = []
    for edge in g.edges:
        u, v = edge.source, edge.target
        if not edge.directed:
            u, v = sorted((u, v))
        item: dict[str, Any] = {"from": u, "to": v}
        if edge.directed:
            item["directed"] = True
        if edge.id is not None:
            item["id"] = edge.id
        if edge.relations != {"default"}:
            item["relations"] = sorted(edge.relations)
        if edge.attrs:
            item["attrs"] = dict(edge.attrs)
        edges.append([u, v] if len(item) == 2 else item)
    result: dict[str, Any] = {
        "magraspec": "0.1",
        "vertices": named(g.vertices),
        "edges": sorted(edges, key=encode),
    }
    relations = {r: a for r, a in g.relations.items() if r != "default" or a}
    if relations:
        result["relations"] = named(relations)
    if g.attrs:
        result["attrs"] = dict(g.attrs)
    if doc.metadata:
        result["metadata"] = doc.metadata
    if doc.modules:
        result["modules"] = doc.modules
    return result
