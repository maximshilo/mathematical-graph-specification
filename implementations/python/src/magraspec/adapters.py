"""Explicitly bounded interchange. No implicit merging of edges or vertices."""

import re
import warnings
from decimal import Decimal, InvalidOperation
from typing import Any
from xml.etree import ElementTree as ET

from .codec import Limits
from .model import Attrs, Document, Graph, Scalar

NS = "{http://graphml.graphdrawing.org/xmlns}"
EDGE_ID = "_magraspec_id"


def _export(value: Document | Graph, allow_lossy: bool) -> Graph:
    doc = Document(value) if isinstance(value, Graph) else value
    losses = []
    if doc.modules:
        losses.append("modules: " + ", ".join(sorted(doc.modules)))
    if doc.metadata:
        losses.append("document metadata")
    g = doc.graph
    if len(g.relations) > 1 or g.relations["default"]:
        losses.append("relations, memberships and relation attributes")
    if losses:
        message = "export would discard " + ", ".join(losses)
        if not allow_lossy:
            raise ValueError(message)
        warnings.warn(message, UserWarning, stacklevel=3)
    return g


def to_networkx(value: Document | Graph, *, allow_lossy: bool = False) -> Any:
    import networkx as nx

    g = _export(value, allow_lossy)
    _, arcs, links = g.scope_stats(None)
    if arcs and links:
        raise ValueError("NetworkX cannot represent mixed direction")
    out = nx.MultiDiGraph() if arcs else nx.MultiGraph()
    out.graph.update(g.attrs)
    for v, a in g.vertices.items():
        out.add_node(v)
        out.nodes[v].update(a)
    for e in g.edges:
        if EDGE_ID in e.attrs:
            raise ValueError(f"reserved NetworkX attribute {EDGE_ID}")
        k = out.add_edge(e.source, e.target)
        attrs = out[e.source][e.target][k]
        attrs.update(e.attrs)
        if e.id is not None:
            attrs[EDGE_ID] = e.id
    return out


def from_networkx(value: Any) -> Document:
    g = Graph(directed=value.is_directed(), attrs=value.graph)
    for v, attrs in value.nodes(data=True):
        g.add_vertex(v, attrs=attrs)
    for u, v, data in value.edges(data=True):
        attrs = dict(data)
        if EDGE_ID in attrs and not isinstance(attrs[EDGE_ID], str):
            raise ValueError("explicit edge IDs must be strings")
        name = attrs.pop(EDGE_ID, None)
        g.add_edge(u, v, id=name, attrs=attrs)
    return Document(g)


def _id(name: str) -> str:
    if not re.fullmatch(r"[a-zA-Z0-9_.:-]+", name):
        raise ValueError(f"outside supported GraphML identifier subset: {name!r}")
    return name


def _xml(text: str) -> str:
    if re.search("[\x00-\x08\x0b-\x0d\x0e-\x1f\ufffe\uffff]", text):
        raise ValueError("unsupported XML character")
    return text


def to_graphml(value: Document | Graph, *, allow_lossy: bool = False) -> bytes:
    g = _export(value, allow_lossy)
    root = ET.Element(NS + "graphml")
    _, arcs, links = g.scope_stats(None)
    graph = ET.Element(NS + "graph", edgedefault="directed" if arcs and not links else "undirected")
    keys: dict[tuple[str, str], tuple[str, str]] = {}

    def emit(node: ET.Element, scope: str, attrs: Attrs) -> None:
        for key, val in attrs.items():
            if isinstance(val, bool):
                kind, text = "boolean", str(val).lower()
            elif isinstance(val, int):
                kind, text = "long", str(val)
            elif isinstance(val, Decimal):
                kind, text = "double", str(val)
            elif isinstance(val, str):
                kind, text = "string", _xml(val)
            else:
                raise ValueError("GraphML does not support null attributes")
            if (scope, key) not in keys:
                kid = "d" + str(len(keys))
                ET.SubElement(
                    root,
                    NS + "key",
                    {"id": kid, "for": scope, "attr.name": _xml(key), "attr.type": kind},
                )
                keys[scope, key] = kid, kind
            kid, original = keys[scope, key]
            if original != kind:
                raise ValueError(f"conflicting GraphML types for {key!r}")
            ET.SubElement(node, NS + "data", key=kid).text = text

    emit(graph, "graph", g.attrs)
    for v, a in g.vertices.items():
        emit(ET.SubElement(graph, NS + "node", id=_id(v)), "node", a)
    for e in g.edges:
        node = ET.SubElement(
            graph, NS + "edge", source=e.source, target=e.target, directed=str(e.directed).lower()
        )
        if e.id is not None:
            node.set("id", _id(e.id))
        emit(node, "edge", e.attrs)
    root.append(graph)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def _parse(kind: str, text: str) -> Scalar:
    if kind == "string":
        return text
    text = text.strip()
    if kind == "boolean":
        if text in ("true", "1"):
            return True
        if text in ("false", "0"):
            return False
    elif kind in ("long", "int") and re.fullmatch(r"[+-]?[0-9]+", text):
        return int(text)
    elif kind in ("double", "float") and re.fullmatch(
        r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", text
    ):
        return Decimal(text)
    raise ValueError(f"unsupported GraphML value of type {kind}")


def from_graphml(raw: bytes, *, limits: Limits | None = None) -> Document:
    from defusedxml import ElementTree as SafeET
    from defusedxml.common import DefusedXmlException

    budget = limits or Limits()
    if len(raw) > budget.max_bytes:
        raise ValueError("XML byte limit")
    try:
        root = SafeET.fromstring(raw, forbid_dtd=True)
    except (DefusedXmlException, ET.ParseError, LookupError) as exc:
        raise ValueError("invalid or prohibited XML") from exc
    if root.tag != NS + "graphml" or len(root.findall(NS + "graph")) != 1:
        raise ValueError("expected one GraphML graph")
    keys: dict[str, tuple[str, str, str]] = {}
    container = root.find(NS + "graph")
    allowed = {
        "graphml": {"key", "graph"},
        "key": set(),
        "graph": {"data", "node", "edge"},
        "node": {"data"},
        "edge": {"data"},
        "data": set(),
    }
    fields = {
        "graphml": {"{http://www.w3.org/2001/XMLSchema-instance}schemaLocation"},
        "key": {"id", "for", "attr.name", "attr.type"},
        "graph": {"id", "edgedefault"},
        "node": {"id"},
        "edge": {"id", "source", "target", "directed"},
        "data": {"key"},
    }
    for i, node in enumerate(root.iter()):
        kind = node.tag.removeprefix(NS)
        if i >= budget.max_items:
            raise ValueError("XML item limit")
        if set(node.attrib) - fields[kind] or any(
            c.tag not in {NS + k for k in allowed[kind]} for c in node
        ):
            raise ValueError(f"unsupported GraphML feature in {kind}")
        if (kind != "data" and (node.text or "").strip()) or (node.tail or "").strip():
            raise ValueError("unexpected GraphML text")
        if kind == "key":
            key = node.attrib["id"]
            if key in keys:
                raise ValueError("duplicate GraphML key")
            keys[key] = (node.get("for", "all"), node.attrib["attr.name"], node.attrib["attr.type"])

    def attrs_of(node: Any) -> dict[str, Scalar]:
        attrs: dict[str, Scalar] = {}
        for field in node.findall(NS + "data"):
            scope, key, t = keys[field.attrib["key"]]
            if key in attrs or scope not in ("all", node.tag.removeprefix(NS)):
                raise ValueError("invalid GraphML key use")
            txt = field.text or ""
            if t != "string" and len(txt) > budget.max_number:
                raise ValueError("XML numeric limit")
            try:
                attrs[key] = _parse(t, txt)
            except InvalidOperation as exc:
                raise ValueError("invalid number") from exc
        return attrs

    default = container.attrib["edgedefault"]
    if default not in ("directed", "undirected"):
        raise ValueError("invalid edge default")
    g = Graph(directed=default == "directed", attrs=attrs_of(container))
    for node in container.findall(NS + "node"):
        g.add_vertex(_id(node.attrib["id"]), attrs=attrs_of(node))
    for edge in container.findall(NS + "edge"):
        direction = (
            _parse("boolean", edge.attrib["directed"]) if "directed" in edge.attrib else None
        )
        assert direction is None or isinstance(direction, bool)
        name = edge.get("id")
        g.add_edge(
            edge.attrib["source"],
            edge.attrib["target"],
            id=_id(name) if name is not None else None,
            directed=direction,
            attrs=attrs_of(edge),
        )
    return Document(g)
