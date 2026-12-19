from io import BytesIO
from pathlib import Path

import pytest

import magraspec as m
from magraspec.experimental import iter_records, read_document, write_records

ROOT = Path(__file__).resolve().parents[3]


@pytest.mark.filterwarnings("ignore:Partial validation:magraspec.PartialValidationWarning")
@pytest.mark.parametrize("format", ["text", "binary"])
def test_examples(format):
    for p in (ROOT / "examples").rglob("*.magraspec"):
        doc = m.load(p, profile="Advanced")
        blob = b"".join(write_records(doc, format))
        decoded = read_document(blob, format)
        assert m.dumps(decoded, profile="Advanced") == m.dumps(doc, profile="Advanced"), p
        assert m.validate(decoded, profile="Advanced") == m.validate(doc, profile="Advanced")


@pytest.mark.parametrize("format", ["text", "binary"])
def test_stream(format):
    d = m.loads(
        '{"magraspec":"0.1","vertices":["a b","α","b"],"edges":[["b","α"]],"metadata":{"n":0.10000000000000001}}'
    )
    payload = b"".join(write_records(d, format))
    stream = BytesIO(payload)
    assert next(iter_records(stream, format))[0] == "vertices"
    assert stream.tell() < len(payload)
    assert m.dumps(read_document(payload, format)) == m.dumps(d)
    for bad in [payload[:-1], payload + b"x", b"bad header"]:
        with pytest.raises(ValueError):
            read_document(bad, format)
    with pytest.raises(m.LimitExceeded):
        read_document(payload, format, limits=m.Limits(max_bytes=6))


def test_framing():
    text = b"!0.1\nv A\nv B\ne A B\n.\n"
    assert read_document(text, "text").graph.edge_count == 1
    binary = bytes.fromhex("4d474201560000000322412256000000032242227000000000000000012e")
    assert m.dumps(read_document(binary, "binary")) == m.dumps(read_document(text, "text"))
    for bad in [b'm {"a":2,"a":1}', b"m {}\nm {}", b"e a", b'V "x","y"', b"z []"]:
        with pytest.raises(ValueError):
            read_document(b"!0.1\n" + bad + b"\n.\n", "text")
    with pytest.raises(ValueError):
        read_document(b"MGB\x01p" + bytes(8) + b".", "binary")
    with pytest.raises(m.LimitExceeded):
        read_document(b"MGB\x01V" + b"\xff" * 4, "binary")
