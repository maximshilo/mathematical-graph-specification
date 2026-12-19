"""Shell interface. Data on stdout, operational diagnostics on stderr."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from . import __version__, algorithms
from .codec import Limits, resource
from .model import Document
from .validation import Report, dumps, loads, normalize, validate, validate_file


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="magraspec", description="Inspect, check and exchange mathematical graphs."
    )
    spec = resource("manifest.json")
    parser.add_argument(
        "--version",
        action="version",
        version=f"MaGraSpec Python {__version__} | {spec['encoding']} {spec['revision']} | Core, Standard, Advanced | "
        + ", ".join(f"{k} {v}" for k, v in (spec["modules"] | spec["advancedModules"]).items()),
    )
    sub = parser.add_subparsers(dest="command", required=True)
    for cmd, desc in {
        "validate": "Validate original bytes and evaluate statements",
        "inspect": "Summarize graph and module counts",
        "check": "Evaluate a predicate on one projection",
        "normalize": "Write deterministic MaGraSpec-JSON",
        "convert": "Convert between MaGraSpec and GraphML",
    }.items():
        p = sub.add_parser(cmd, help=desc, description=desc)
        p.add_argument("--profile", choices=["Core", "Standard", "Advanced"], default="Standard")
        p.add_argument("input", help="input path or - for stdin")
        p.add_argument("--max-bytes", type=int, default=Limits.max_bytes)
        p.add_argument("--max-depth", type=int, default=Limits.max_depth)
        p.add_argument("--seconds", type=float, default=Limits.seconds)
        if cmd in ("validate", "inspect", "check"):
            p.add_argument("--report", choices=["json", "human"], default="human")
        else:
            p.add_argument("-o", "--output", default="-", help="output path or - for stdout")
        if cmd == "validate":
            p.add_argument("--mode", choices=["structural", "full"], default="full")
            p.add_argument("--max-work", type=int, default=Limits.max_work)
        if cmd == "check":
            p.add_argument("--property", required=True, choices=["acyclic", "connected", "regular"])
            p.add_argument("--degree", type=int)
            p.add_argument("--relation")
        if cmd == "convert":
            p.add_argument("--to", required=True, choices=["graphml", "magraspec"])
            p.add_argument("--allow-lossy", action="store_true")
    return parser


def _summary(doc: Document) -> dict:
    g = doc.graph
    arcs = sum(e.directed for e in g.edges)
    pairs = Counter(e.key()[:2] for e in g.edges)
    return dict(
        vertices=g.vertex_count,
        edges=g.edge_count,
        directed=arcs,
        undirected=g.edge_count - arcs,
        loops=sum(e.source == e.target for e in g.edges),
        parallel_pairs=sum(n * (n - 1) // 2 for n in pairs.values()),
        relations={k: g.scope_stats(k)[0] for k in sorted(g.relations)},
        modules=sorted(doc.modules),
    )


def _report(report: Report, fmt: str) -> int:
    if fmt == "json":
        print(json.dumps(report.to_dict()))
    else:
        print(f"Document: {report.document}\nRequirements: {report.requirements}")
        for r in report.results:
            print(f"{r.status:12} {r.code:16} {ascii(r.path)}")
    statuses = {r.status for r in report.results}
    if report.document == "invalid":
        return 1
    if "error" in statuses:
        return 2
    if "refuted" in statuses:
        return 1
    if report.document != "valid" or statuses & {"unsupported", "unknown"}:
        return 3
    return 0


def _read(path: str, maximum: int) -> bytes:
    if path == "-":
        return sys.stdin.buffer.read(maximum + 1)
    with open(path, "rb") as stream:
        return stream.read(maximum + 1)


def _run(a: argparse.Namespace) -> int:
    limits = Limits(
        max_bytes=a.max_bytes,
        max_depth=a.max_depth,
        seconds=a.seconds,
        max_work=getattr(a, "max_work", Limits.max_work),
    )
    if a.command == "validate":
        options = {"mode": a.mode, "profile": a.profile, "limits": limits}
        r = (
            validate(_read("-", limits.max_bytes), **options)
            if a.input == "-"
            else validate_file(a.input, **options)
        )
        return _report(r, a.report)
    data = _read(a.input, limits.max_bytes)
    if len(data) > limits.max_bytes:
        raise ValueError("input exceeds byte limit")
    if a.command == "normalize":
        out = normalize(data, limits=limits, profile=a.profile).encode()
    elif a.command == "convert":
        from .adapters import from_graphml, to_graphml

        if a.to == "magraspec":
            out = dumps(from_graphml(data, limits=limits), limits=limits).encode()
        else:
            out = to_graphml(
                loads(data, limits=limits, profile=a.profile), allow_lossy=a.allow_lossy
            )
    else:
        doc = loads(data, limits=limits, profile=a.profile)
        if a.command == "inspect":
            info = _summary(doc)
            if a.report == "json":
                print(json.dumps(info))
            else:
                for key, item in info.items():
                    print(f"{key}: {json.dumps(item)}")
            return 0
        if (a.property == "regular") != (a.degree is not None):
            raise ValueError("provide --degree exactly for regular")
        g = doc.graph if a.relation is None else doc.graph.project(a.relation)
        if a.property == "regular":
            ok = algorithms.is_regular(g, a.degree)
        elif a.property == "connected":
            ok = algorithms.is_connected(g)
        else:
            ok = algorithms.is_acyclic(g)
        print(
            json.dumps({"property": a.property, "value": ok})
            if a.report == "json"
            else ("verified" if ok else "refuted")
        )
        return 0 if ok else 1
    if a.output == "-":
        sys.stdout.buffer.write(out)
    else:
        Path(a.output).write_bytes(out)
    return 0


def main() -> int:
    args = _parser().parse_args()
    try:
        return _run(args)
    except (ValueError, TypeError, KeyError, OSError, ImportError, OverflowError) as exc:
        print(f"magraspec: {exc}", file=sys.stderr)
        return 2
