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
