import json
from decimal import Decimal

import pytest

import magraspec as m


def test_scopes_and_mutation():
    g = m.Graph(["a", "b", "c"])
    g.add_relation("a")
    x = g.add_edge("a", "b", relations=["default", "a"], id="a")
    y = g.add_edge("b", "a")
    loop = g.add_edge("a", "a", directed=True)
    assert g.incidences("a") == (x, y, loop, loop)
    p = g.project("a")
    assert p.vertex_count == 3 and p.edges == (x,)
    with pytest.raises(ValueError):
        p.remove_edge(x)
    with pytest.raises(ValueError):
        g.remove_vertex("a")
    with pytest.raises(ValueError):
        g.add_edge("a", "z")
    with pytest.raises(ValueError):
        g.add_edge("a", "b", id="a")
    with pytest.raises(ValueError):
        g.add_relation("a")
    with pytest.raises(ValueError):
        g.add_edge("a", "b", relations=["a", "a"])
    with pytest.raises(TypeError):
        g.add_edge("a", "b", weight=True)
    g.remove_edge("a")
    assert p.edge("a") is x
    assert g.degree("a") == 3
    g.remove_edge(loop)
    assert g.edges == (y,)
    g.remove_vertex("c")
    assert g.vertex_count == 2


def test_exact():
    d = m.loads(
        '{"magraspec":"0.1","vertices":[],"edges":[],"attrs":{"x":0.10000000000000001,"y":0.1}}'
    )
    assert d.graph.attrs["x"] != d.graph.attrs["y"]
    assert "0.10000000000000001" in m.dumps(d)
    assert m.Graph(attrs={"x": False}) != m.Graph(attrs={"x": 0})
    assert m.Graph(attrs={"x": Decimal("1.0")}) == m.Graph(attrs={"x": 1})
    with pytest.raises(ValueError):
        m.Graph(attrs={"x": Decimal("9007199254740991.000000000000001")})
    with pytest.raises(TypeError):
        m.Graph(attrs={"x": 0.1})
    assert (
        m.validate(
            '{"magraspec":"0.1","vertices":[],"edges":[],"modules":{"magraspec:constraints":{"version":"0.1","required":true,"data":[{"kind":"require","predicate":"regular","degree":2.0}]}}}'
        ).requirements
        == "satisfied"
    )


@pytest.mark.parametrize(
    "raw",
    [b"\xff", b"\xef\xbb\xbf{}", b'{"x":0,"x":NaN}', rb'{"a":"\udfff","a":1}', b'{"a":1,"a":0} !'],
)
def test_syntax_priority(raw):
    assert m.validate(raw).results[0].code == "syntax"


def test_limits():
    d = m.Document(m.Graph(["a"]))
    d.require("connected")
    d.add_topological_order(["a"])
    for budget in [
        m.Limits(max_bytes=2),
        m.Limits(max_items=3),
        m.Limits(max_depth=1),
        m.Limits(seconds=0),
    ]:
        assert m.validate(d, limits=budget).results == (m.Result("", "limit", "unknown"),)
    assert m.validate("1e99999999").results[0].code == "limit"
    r = m.validate(d, limits=m.Limits(max_work=2))
    assert [a.status for a in r.results] == [
        "verified",
        "unknown",
    ] and r.requirements == "satisfied"
    assert m.validate(d, limits=m.Limits(max_work=0)).requirements == "unknown"


def test_extensions():
    env = {"version": "1.0", "required": False, "data": {"a": [1, True, None]}}
    raw = json.dumps(
        dict(magraspec="0.1", vertices=[], edges=[], modules={"org.test:a": env, "org.test:b": env})
    )
    with pytest.warns(m.PartialValidationWarning, match="org.test:a"):
        d = m.loads(raw)
        assert json.loads(m.dumps(d)) == json.loads(raw)
    d.graph.add_vertex("a")
    with pytest.raises(ValueError, match="opaque"):
        m.dumps(d)

    def checks(graph, data, path):
        yield m.Check(path, "require", lambda: 1 / 0)

    reg = m.Registry()
    reg.register(m.Module("org.test:a", "1.0", checks, (("org.test:b", "1.0"),)))
    assert m.validate(raw, registry=reg).results[0].code == "dependency"
    reg.register(m.Module("org.test:b", "1.0", checks, (("org.test:a", "1.0"),)))
    assert m.validate(raw, registry=reg).results[0] == m.Result(
        "/modules/org.test:a", "dependency", "error"
    )
    reg = m.Registry()
    reg.register(m.Module("org.test:a", "1.0", checks))
    assert m.validate(raw, registry=reg).results[0].status == "error"


def test_profile_and_missing_capability():
    d = m.Document(m.Graph(["x"]))
    d.require("connected")
    raw = m.dumps(d)
    with pytest.raises(m.DocumentError) as caught:
        m.loads(raw, profile="Core")
    assert caught.value.report.document == "unsupported"
    d.modules["magraspec:constraints"]["required"] = False
    with pytest.warns(m.PartialValidationWarning):
        assert m.loads(m.dumps(d), profile="Core").modules == d.modules
    with pytest.raises(ValueError, match="limits"):
        m.Limits(seconds=float("nan"))


def test_module_failure_isolated():
    def crash(graph, data, path):
        raise RuntimeError("test")

    reg = m.Registry()
    reg.register(m.Module("org.demo:demo", "1.0", crash))
    d = m.Document(modules={"org.demo:demo": {"version": "1.0", "required": True, "data": []}})
    assert m.validate(d, registry=reg).results == (m.Result("", "failure", "error"),)
