"""Compare whole-document validation and incremental access on fixed workloads."""

import gzip
import platform
import tracemalloc
from io import BytesIO
from pathlib import Path
from statistics import median
from time import perf_counter

import magraspec as m
from magraspec.experimental import iter_records, read_document, write_records
from magraspec.families import expand


def measure(name, doc, fmt):
    baseline = m.dumps(doc, profile="Advanced")
    raw = baseline.encode() if fmt == "json" else b"".join(write_records(doc, fmt))

    def read():
        return m.loads(raw, profile="Advanced") if fmt == "json" else read_document(raw, fmt)

    assert m.dumps(read(), profile="Advanced") == baseline
    times = []
    for _ in range(5):
        start = perf_counter()
        read()
        times.append(perf_counter() - start)
    tracemalloc.start()
    read()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    stream = BytesIO(raw)
    if fmt == "json":
        stream.read()
    else:
        next(iter_records(stream, fmt))
    print(
        name,
        fmt,
        len(raw),
        len(gzip.compress(raw, compresslevel=9, mtime=0)),
        round(1 / median(times), 2),
        round(peak / 1024),
        stream.tell(),
    )


if __name__ == "__main__":
    print(platform.system(), platform.python_version())
    print("data format bytes gzip docs/s peak_KiB first_bytes")
    for dataset, graph in [
        ("triangle", m.Graph("ABC", [("A", "B"), ("B", "C"), ("C", "A")])),
        ("cycle", expand(dict(family="cycle", n=1000), max_items=2000)),
        ("dense", expand(dict(family="complete", n=50), max_items=1275)),
        (
            "trace",
            m.load(
                Path(__file__).resolve().parents[3] / "examples/advanced/trace.magraspec",
                profile="Advanced",
            ),
        ),
    ]:
        for fmt in ["json", "text", "binary"]:
            measure(dataset, graph, fmt)
