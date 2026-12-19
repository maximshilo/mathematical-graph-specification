"""Experimental record encodings. Never autodetect these on the JSON reader path."""

import re
import struct
from collections.abc import Iterator
from io import BytesIO
from typing import Any, BinaryIO

from .codec import LimitExceeded, Limits, _count, _parse, encode, representation
from .model import Document, Graph
from .validation import DEFAULT_LIMITS, dumps, loads

HEADERS = {"text": b"!0.1\n", "binary": b"MGB\x01"}
SINGLE = {b"r": "relations", b"a": "attrs", b"m": "metadata", b"x": "modules"}
SHORT = re.compile(rb"[A-Za-z0-9._-]+")
PAIR = struct.Struct(">II")


def _simple(value: Any) -> bool:
    return isinstance(value, str) and bool(SHORT.fullmatch(value.encode()))


def write_records(
    value: Document | Graph, format: str, *, limits: Limits = DEFAULT_LIMITS
) -> Iterator[bytes]:
    """Validate first, then yield the header, records and terminator."""
    doc = value if isinstance(value, Document) else Document(value)
    dumps(doc, profile="Advanced", limits=limits)
    data = representation(doc)
    binary = format == "binary"
    yield HEADERS[format]

    def frame(tag: bytes, obj: Any) -> bytes:
        raw = encode(obj).encode()
        if binary:
            return tag + struct.pack(">I", len(raw)) + raw
        return tag + b" " + raw + b"\n"

    indices = {}
    for i, v in enumerate(data["vertices"]):
        indices[v if isinstance(v, str) else v["id"]] = i
        if not binary and _simple(v):
            yield b"v " + v.encode() + b"\n"
        else:
            yield frame(b"V", v)
    for e in data["edges"]:
        if binary and isinstance(e, list):
            yield b"p" + PAIR.pack(indices[e[0]], indices[e[1]])
        elif not binary and isinstance(e, list) and all(map(_simple, e)):
            yield b"e " + e[0].encode() + b" " + e[1].encode() + b"\n"
        else:
            yield frame(b"E", e)
    for tag, key in SINGLE.items():
        if key in data:
            yield frame(tag, data[key])
    yield b"." if binary else b".\n"


def iter_records(
    stream: BinaryIO, format: str, *, limits: Limits = DEFAULT_LIMITS
) -> Iterator[tuple[str, Any]]:
    """Stream provisional records. Only read_document validates the assembled graph."""
    remaining = limits.max_bytes

    def take(n: int) -> bytes:
        nonlocal remaining
        if n > remaining:
            raise LimitExceeded
        payload = bytearray()
        while len(payload) < n:
            chunk = stream.read(n - len(payload))
            if not chunk:
                raise ValueError("truncated record")
            payload.extend(chunk)
        remaining -= n
        return bytes(payload)

    magic = HEADERS[format]
    if take(len(magic)) != magic:
        raise ValueError("unknown header")
    names: list[str] = []
    seen = set()
    items = limits.max_items
    expanded = limits.max_bytes
    while True:
        if format == "binary":
            tag = take(1)
            if tag == b".":
                break
            if tag not in (*SINGLE, b"V", b"E", b"p"):
                raise ValueError("unknown opcode")
            if tag == b"p":
                a, b = PAIR.unpack(take(PAIR.size))
                if max(a, b) >= len(names):
                    raise ValueError("forward or missing index")
                value: Any = [names[a], names[b]]
            else:
                value = _parse(take(int.from_bytes(take(4), "big")), limits)
        else:
            line = stream.readline(remaining + 1)
            remaining -= len(line)
            if remaining < 0:
                raise LimitExceeded
            if line == b".\n":
                break
            if line[1:2] != b" " or not line.endswith(b"\n"):
                raise ValueError("bad record")
            tag = line[:1]
            raw = line[2:-1]
            if tag in (b"v", b"e"):
                parts = raw.split(b" ")
                if len(parts) != (1 if tag == b"v" else 2) or not all(map(SHORT.fullmatch, parts)):
                    raise ValueError("bad shorthand")
                value = parts[0].decode() if tag == b"v" else [v.decode() for v in parts]
            else:
                if tag == b"p":
                    raise ValueError("unexpected index")
                value = _parse(raw, limits)
        items -= _count(value, limits)
        expanded -= len(encode(value).encode())
        if items < 0 or expanded < 0:
            raise LimitExceeded
        if tag in (b"V", b"v"):
            name = value.get("id") if isinstance(value, dict) else value
            if not isinstance(name, str):
                raise ValueError("invalid vertex")
            names.append(name)
            yield "vertices", value
        elif tag in (b"E", b"e", b"p"):
            yield "edges", value
        elif tag in SINGLE and tag not in seen:
            seen.add(tag)
            yield SINGLE[tag], value
        else:
            raise ValueError("unknown or repeated field")
    if stream.read(1):
        raise ValueError("trailing bytes")


def read_document(
    source: bytes | BinaryIO, format: str, *, limits: Limits = DEFAULT_LIMITS
) -> Document:
    stream = BytesIO(source) if isinstance(source, bytes) else source
    data: dict[str, Any] = dict(magraspec="0.1", vertices=[], edges=[])
    for k, v in iter_records(stream, format, limits=limits):
        if k in ("vertices", "edges"):
            data[k].append(v)
        else:
            data[k] = v
    return loads(encode(data), limits=limits, profile="Advanced")
