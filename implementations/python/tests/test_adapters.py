from decimal import Decimal

import pytest

from magraspec import Document, Graph
from magraspec.adapters import from_graphml, from_networkx, to_graphml, to_networkx


def sample():
    g = Graph(attrs={"owner": "a & b"})
    g.add_vertex("A", attrs={"quoted": "a < b\n\u03bb"})
    g.add_vertices("B", "C")
    g.add_edge("A", "B", id="e", attrs={"weight": Decimal("0.10000000000000001"), "key": True})
    g.add_edge("A", "B", attrs={"key": False})
    g.add_edge("A", "A", attrs={"capacity": 0})
    return g


def test_networkx():
    g = sample()
    assert from_networkx(to_networkx(g)).graph == g
    g.add_edge("A", "C", directed=True)
    with pytest.raises(ValueError, match="mixed"):
        to_networkx(g)


def test_graphml():
    g = sample()
    g.add_edge("B", "B", directed=True, id="loop")
    assert from_graphml(to_graphml(g)).graph == g
    with pytest.raises(ValueError, match="prohibited"):
        from_graphml(b"<!DOCTYPE test><test/>")
    with pytest.raises(ValueError, match="unsupported"):
        from_graphml(to_graphml(g).replace(b"</ns0:graph>", b"<ns0:hyperedge/></ns0:graph>"))
    with pytest.raises(ValueError, match="identifier"):
        to_graphml(Graph(["a b"]))


@pytest.mark.parametrize("convert", [to_graphml, to_networkx])
def test_loss(convert):
    doc = Document(sample(), metadata={"a": 1})
    doc.require("connected")
    doc.graph.add_relation("new")
    with pytest.raises(ValueError, match="discard"):
        convert(doc)
    with pytest.warns(UserWarning, match="memberships"):
        convert(doc, allow_lossy=True)


def test_independent_reader():
    from io import BytesIO

    import networkx as nx

    g = Graph(["a", "b", "c"], directed=True)
    g.add_edge("a", "b", weight=7)
    external = nx.read_graphml(BytesIO(to_graphml(g)))
    assert external.is_directed()
    assert set(external.nodes) == set(g.vertices)
    assert external["a"]["b"]["weight"] == 7
    assert from_graphml(
        b"".join(x.encode() for x in nx.generate_graphml(nx.DiGraph([("a", "b")])))
    ).graph == Graph(["a", "b"], [("a", "b")], directed=True)
