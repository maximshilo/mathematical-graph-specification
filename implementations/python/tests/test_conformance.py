"""Public corpus runner. Always start from original bytes."""

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

import magraspec as m
from magraspec.codec import decode, resource

ROOT = Path(__file__).resolve().parents[3]
CORPUS = ROOT / "conformance"
MANIFEST = json.loads((CORPUS / "manifest.json").read_bytes())
EXPECTED = json.loads((CORPUS / "expected/reports.json").read_bytes())
SCHEMA = Draft202012Validator(resource("report-0.1.schema.json"))
CASES = {c["id"]: c for c in MANIFEST["cases"]}


def test_resources():
    assert len(CASES) == len(MANIFEST["cases"])
    assert set(CASES) == set(EXPECTED)
    assert {(CORPUS / c["input"]).resolve() for c in CASES.values()} == {
        f for d in (ROOT / "examples", CORPUS) for f in d.rglob("*.magraspec")
    }
    for p in [ROOT / "spec/manifest.json", *list((ROOT / "schemas").glob("*.json"))]:
        assert ((Path(m.__file__).parent / "resources" / p.name).read_bytes()) == p.read_bytes()


@pytest.mark.filterwarnings("ignore:Partial validation:magraspec.PartialValidationWarning")
@pytest.mark.parametrize("name", CASES)
def test_case(name):
    c = CASES[name]
    data = (CORPUS / c["input"]).read_bytes()
    try:
        decode(data, m.Limits(), advanced=c["profile"] == "Advanced")
        shape = "pass"
    except m.Invalid as err:
        shape = "fail" if err.code == "schema" else "skip"
    assert shape == c["shape"]
    report = m.validate(data, profile=c["profile"], mode=c["mode"])
    SCHEMA.validate(report.to_dict())
    assert report.to_dict() == EXPECTED[name]
    if report.document == "valid":
        d = m.loads(data, profile=c["profile"])
        text = m.dumps(d, profile=c["profile"])
        actual = m.loads(text, profile=c["profile"])
        assert actual.graph == d.graph
        assert actual.metadata == d.metadata and actual.modules == d.modules
        assert m.normalize(text, profile=c["profile"]) == text
    else:
        with pytest.raises(m.DocumentError):
            m.loads(data, profile=c["profile"])


def test_equivalence():
    for a, b in MANIFEST["equivalentGraphs"]:

        def graph(k):
            return m.load(CORPUS / CASES[k]["input"]).graph

        assert graph(a) == graph(b)
        assert m.dumps(graph(a)) == m.dumps(graph(b))
