"""Repeatable, non-gating benchmark on a directed path and a proposed order."""

import gzip
import json
import tracemalloc
from argparse import ArgumentParser
from platform import python_version, system
from time import perf_counter

import magraspec as m


def measure(size: int) -> dict:
    names = list(map(str, range(size)))
    doc = m.Document(m.Graph(names, zip(names[:-1], names[1:], strict=True), directed=True))
    doc.require("acyclic")
    doc.add_topological_order(names)
    raw = m.dumps(doc).encode()
    tracemalloc.start()
    start = perf_counter()
    report = m.validate(raw)
    duration = perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert report.requirements == "satisfied" and report.results[-1].status == "verified"
    return dict(
        vertices=size,
        bytes=len(raw),
        gzip=len(gzip.compress(raw, mtime=0)),
        seconds=round(duration, 4),
        peak_python_bytes=peak,
    )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("sizes", nargs="*", type=int, default=[100, 1000])
    args = parser.parse_args()
    print(
        json.dumps(
            dict(
                python=python_version(),
                platform=system(),
                version=m.__version__,
                results=[measure(size) for size in args.sizes],
            ),
            indent=2,
        )
    )
