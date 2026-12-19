import networkx as nx
from hypothesis import given, settings
from hypothesis import strategies as st

import magraspec as m


@settings(max_examples=100, deadline=None)
@given(
    st.lists(st.tuples(st.sampled_from("abcdef"), st.sampled_from("abcdef")), max_size=35),
    st.booleans(),
)
def test_graph_laws(edges, directed):
    g = m.Graph("abcdef", directed=directed)
    g.add_relation("subset")
    nxg = nx.MultiDiGraph() if directed else nx.MultiGraph()
    nxg.add_nodes_from(g.vertices)
    for i, (u, v) in enumerate(edges):
        g.add_edge(u, v, relations=["subset", "default"] if i % 2 else ["default"])
        nxg.add_edge(u, v)
    assert sum(g.degree(v) for v in g.vertices) == 2 * len(edges)
    assert g.project("subset").vertices == g.vertices
    assert g.project("subset").edge_count == len(edges) // 2
    if directed:
        assert m.algorithms.is_acyclic(g) == nx.is_directed_acyclic_graph(nxg)
        assert m.algorithms.is_connected(g) == nx.is_weakly_connected(nxg)
    else:
        assert m.algorithms.is_connected(g) == nx.is_connected(nxg)
        assert m.algorithms.is_regular(g, g.degree("a")) == (
            len(set(dict(nxg.degree).values())) == 1
        )
    text = m.dumps(g)
    assert m.loads(text).graph == g
    assert m.normalize(text) == text
