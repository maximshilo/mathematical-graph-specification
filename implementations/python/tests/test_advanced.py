import json
from pathlib import Path

import pytest

import magraspec as m
from magraspec import advanced

EX = Path(__file__).resolve().parents[3] / "examples/advanced"


def sample(name):
    return json.loads((EX / (name + ".magraspec")).read_bytes())


def check(data, **options):
    return m.validate(json.dumps(data), profile="Advanced", **options)


def test_incidence_multiplicity():
    doc = sample("multicast")
    data = doc["modules"]["magraspec:hypergraph"]["data"]
    assert advanced.hyperdegree(data, "R", role="head") == 2
    assert advanced.hyperdegree(data, "R") == 3
    assert advanced.hyperdegree(data, "R", relation="other") == 0
    assert m.loads(json.dumps(doc), profile="Advanced").graph.degree("R") == 1
    data[1]["incidences"] = [{"vertex": "S"}] * 3
    assert check(doc).document == "valid"
    data[0]["incidences"].append({"vertex": "S"})
    assert check(doc).results[0].code == "domain"
    with pytest.raises(ValueError):
        advanced.hyperdegree(data, "R", role="unknown")


def test_faces():
    from magraspec.topology import surface

    doc = sample("cube")
    g = m.loads(json.dumps(doc), profile="Advanced").graph
    row = doc["modules"]["magraspec:embedding"]["data"][0]
    genus, faces = surface(g, row["rotation"])
    assert genus == 0 and len(faces) == 6 and all(len(f) == 4 for f in faces)
    row["faces"] = [f[1:] + f[:1] for f in reversed(faces)]
    assert check(doc).results[0].status == "verified"
    row["faces"][0].reverse()
    assert check(doc).results[0].status == "refuted"
    assert check(doc, mode="structural").results[0].status == "skipped"
    row["faces"][0] = [["absent", 1]]
    assert check(doc).document == "invalid"
    doc = sample("separate-components")
    assert check(doc).requirements == "satisfied"
    doc["modules"]["magraspec:embedding"]["data"][0]["rotation"]["a"].pop()
    assert check(doc).requirements == "violated"


def test_certificate_failures():
    doc = sample("certificates")
    rows = doc["modules"]["magraspec:structures"]["data"]
    for row, changes in zip(
        rows,
        [
            {"edges": ["ab", "ca"]},
            {"vertices": ["a", "b", "a"], "edges": ["ab", "ab"]},
            {"vertices": ["a", "b", "a"], "edges": ["ab", "ab"]},
            {"vertices": ["a", "b"], "edges": ["ab"]},
            {"edges": ["ab", "bc"]},
            {"vertices": ["b"]},
            {"blocks": [["a", "b"], ["c", "c"]]},
            {"bound": 2},
            {"bound": 4},
            {"value": 2},
        ],
        strict=True,
    ):
        row.update(changes)
    assert [r.status for r in check(doc).results] == ["refuted"] * 10
    assert check(doc).requirements == "satisfied"
    rows[3]["spanning"] = False
    assert check(doc).results[3].status == "verified"
    assert check(doc, limits=m.Limits(max_work=0)).results[-1].status == "unknown"


def test_layer_views():
    from magraspec.networks import layer_edges

    doc = sample("transit")
    view = doc["modules"]["magraspec:layers"]["data"][0]
    assert layer_edges(view, "rail") == {"change", "ride"}
    assert layer_edges(view, "bus") == {"change", "drive"}
    view["links"].append(view["links"][1])
    assert check(doc).results[0].code == "domain"


def test_snapshot():
    from magraspec.networks import layer_edges, snapshot

    doc = m.load(EX / "trace.magraspec", profile="Advanced")
    t = doc.modules["magraspec:temporal"]["data"][0]
    view = doc.modules["magraspec:layers"]["data"][0]
    assert layer_edges(view, "physical") == layer_edges(view, "logical") == {"line"}
    for i, ids in [
        (-1, set()),
        (0, {"line"}),
        (5, {"packet"}),
        (7, set()),
        (8, {"line", "packet"}),
        (10, set()),
    ]:
        g = snapshot(doc.graph, t, i)
        assert {e.id for e in g.edges} == ids and g.vertex_count == 2
    assert doc.graph.edge_count == 2
    doc.graph.add_edge("a", "b")
    assert snapshot(doc.graph, t, -1).edge_count == 1
    t["schedules"][1]["events"].reverse()
    assert m.validate(doc, profile="Advanced").document == "invalid"


def test_flow_balance_is_not_feasibility():
    doc = sample("flow")
    rows = doc["modules"]["magraspec:optimization"]["data"]
    for row in rows[:2]:
        row.update(value=4, flow={"in": 4, "out": 4})
    r = check(doc)
    assert r.results[0].status == "verified" and r.requirements == "violated"
    rows[0]["flow"]["in"] = 3
    assert check(doc).results[0].status == "refuted"
    rows[5]["prices"].pop("a")
    assert check(doc).results[5].status == "refuted"
    rows[5]["flow"]["ghost"] = 1
    assert check(doc).document == "invalid"


def test_expansion_limits():
    import networkx as nx

    from magraspec.families import expand, size

    rows = sample("implicit")["modules"]["magraspec:families"]["data"]
    assert size(rows[2]) == (10**9, 499999999500000000)
    with pytest.raises(m.LimitExceeded):
        expand(rows[2], max_items=10**6)
    g = expand(rows[0], max_items=25)
    assert g == m.load(EX / "petersen.magraspec", profile="Advanced").graph
    assert {frozenset((int(e.source), int(e.target))) for e in g.edges} == {
        frozenset(pair) for pair in nx.petersen_graph().edges
    }
    assert set(expand(rows[1], max_items=6).vertices) == {"a", "b", "c"}
    assert expand(dict(family="complete", n=4), max_items=10).edge_count == 6
    doc = sample("petersen")
    assert check(doc, limits=m.Limits(max_work=1)).requirements == "unknown"
    doc["vertices"][0] = "zero"
    for pair in doc["edges"]:
        pair[:] = ["zero" if v == "0" else v for v in pair]
    assert check(doc).requirements == "violated"


def test_composition_and_opaque_guard():
    from magraspec.networks import layer_edges, snapshot

    with pytest.warns(m.PartialValidationWarning):
        doc = m.load(EX / "composed.magraspec", profile="Advanced")
        raw = m.dumps(doc, profile="Advanced")
    assert json.loads(raw)["modules"]["example.org:note"]["data"]["refs"] == [
        "packet",
        "line",
        "packet",
    ]
    t = doc.modules["magraspec:temporal"]["data"][0]
    view = doc.modules["magraspec:layers"]["data"][0]
    only = layer_edges(view, "physical")
    assert snapshot(doc.graph, t, 5, only=only).edge_count == 0
    assert [e.id for e in snapshot(doc.graph, t, 8, only=only).edges] == ["line"]
    doc.graph.remove_edge("packet")
    with pytest.raises(ValueError, match="opaque"):
        m.dumps(doc, profile="Advanced")


def test_advanced_builder():
    doc = m.Document(m.Graph(["a"]))
    key = "magraspec:structures"
    advanced.add_record(doc, key, dict(type="diameter", kind="claim", value=0))
    assert m.validate(doc, profile="Advanced").results[0].status == "verified"
    with pytest.raises(ValueError):
        advanced.add_record(doc, key, {}, required=False)
    with pytest.raises(ValueError):
        advanced.add_record(doc, "example.org:note", {})


def test_advanced_cli(monkeypatch, capsys):
    import sys

    from magraspec.cli import main

    for cmd in ("normalize", "inspect", "validate"):
        monkeypatch.setattr(
            sys,
            "argv",
            ["magraspec", cmd, str(EX / "multicast.magraspec"), "--profile", "Advanced"],
        )
        assert main() == 0
        output = capsys.readouterr().out
        assert ("Document: valid" if cmd == "validate" else "hypergraph") in output


def test_manifest_and_advanced_registration_agree():
    from magraspec.codec import resource

    assert {mod.name: mod.version for mod in advanced.modules()} == resource("manifest.json")[
        "advancedModules"
    ]


@pytest.mark.parametrize("bad", [True, 1.5, None, "1"])
def test_capacity_domain(bad):
    doc = sample("flow")
    doc["edges"][0]["attrs"]["capacity"] = bad
    assert check(doc).results[0].code == "domain"


def test_negative_cost_self_loop():
    doc = sample("flow")
    doc["edges"].append(
        dict(id="loop", **{"from": "s", "to": "s"}, attrs=dict(capacity=1, cost=-2))
    )
    row = doc["modules"]["magraspec:optimization"]["data"][5]
    assert check(doc).results[5].status == "refuted"
    row["flow"]["loop"] = 1
    row["total"] -= 2
    assert check(doc).results[5].status == "verified"


def test_flow_oracle():
    import networkx as nx

    doc = sample("flow")
    g = nx.DiGraph()
    for e in doc["edges"]:
        g.add_edge(e["from"], e["to"], **e["attrs"])
    rows = doc["modules"]["magraspec:optimization"]["data"]
    assert nx.maximum_flow_value(g, "s", "t") == rows[4]["value"]
    g.nodes["s"]["demand"] = -2
    g.nodes["t"]["demand"] = 2
    assert nx.min_cost_flow_cost(g, weight="cost") == rows[5]["total"]


def test_rotations_against_independent_planar_graphs():
    import networkx as nx

    from magraspec.topology import surface

    for graph in [nx.cubical_graph(), nx.octahedral_graph(), nx.wheel_graph(12), nx.path_graph(20)]:
        ok, embedding = nx.check_planarity(graph)
        assert ok
        g = m.Graph(map(str, graph.nodes))

        def dart(u, v):
            a, b = sorted((str(u), str(v)))
            return (a + "-" + b, int(str(u) != a))

        for u, v in graph.edges:
            g.add_edge(str(v), str(u), id=dart(u, v)[0])
        rotation = {
            str(v): [dart(v, w) for w in embedding.neighbors_cw_order(v)] for v in graph.nodes
        }
        genus, faces = surface(g, rotation)
        assert genus == 0 and len(faces) == 2 - g.vertex_count + g.edge_count
        doc = m.Document(g)
        advanced.add_record(
            doc,
            "magraspec:structures",
            dict(type="diameter", kind="claim", value=nx.diameter(graph)),
        )
        assert m.validate(doc, profile="Advanced").results[0].status == "verified"


def test_structural_error_precedence_and_future_versions():
    doc = sample("multicast")
    doc["vertices"].append("S")
    doc["modules"]["magraspec:hypergraph"]["data"][0]["incidences"][0]["role"] = "send"
    assert check(doc).results[0].code == "schema"
    assert m.validate(json.dumps(doc)).results[0].code == "duplicate-id"
    doc["vertices"].pop()
    doc["modules"]["magraspec:hypergraph"]["version"] = "0.2"
    assert check(doc).document == "unsupported"


def test_advanced_scope_and_normalization():
    doc = sample("certificates")
    doc["relations"] = ["full"]
    for e in doc["edges"]:
        e["relations"] = ["full"]
        e["from"], e["to"] = e["to"], e["from"]
    for row in doc["modules"]["magraspec:structures"]["data"]:
        row["relation"] = "full"
    doc["edges"].append({"from": "c", "to": "c", "directed": True})
    report = check(doc)
    assert len(report.results) == 10 and all(r.status == "verified" for r in report.results)
    assert (
        m.validate(m.normalize(json.dumps(doc), profile="Advanced"), profile="Advanced") == report
    )
