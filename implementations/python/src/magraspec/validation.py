"""Reader and validator share a single deterministic stage pipeline."""

from dataclasses import asdict, dataclass
from pathlib import Path
from time import monotonic
from typing import Any

from .codec import Invalid, LimitExceeded, Limits, construct, decode, encode, representation
from .model import Document, Graph
from .modules import Check, Registry

DEFAULT_LIMITS = Limits()


@dataclass(frozen=True)
class Result:
    path: str
    code: str
    status: str


@dataclass(frozen=True)
class Report:
    document: str
    requirements: str
    results: tuple[Result, ...]

    def to_dict(self) -> dict:
        return {
            "document": self.document,
            "requirements": self.requirements,
            "results": [asdict(r) for r in self.results],
        }


class PartialValidationWarning(UserWarning):
    """An opaque optional module was preserved without semantic checks."""


class DocumentError(ValueError):
    def __init__(self, report: Report):
        self.report = report
        issue = next((r for r in report.results if r.code == "required-module"), report.results[0])
        super().__init__(f"{issue.code} at {issue.path or '<root>'}")


def _failure(code: str, path: str = "") -> Report:
    state, status = {
        "version": ("unsupported", "unsupported"),
        "failure": ("unknown", "error"),
        "limit": ("unknown", "unknown"),
    }.get(code, ("invalid", "error"))
    return Report(state, "unknown", (Result(path, code, status),))


def _evaluate(check: Check, deadline: float) -> str:
    try:
        outcome = check.evaluate()
        if monotonic() > deadline or outcome is None:
            return "unknown"
        return "verified" if outcome else "refuted"
    except (LimitExceeded, TimeoutError, MemoryError, RecursionError):
        return "unknown"
    except Exception:  # noqa: BLE001 - map operational faults to the report contract
        return "error"


def _pipeline(
    source: str | bytes,
    *,
    mode: str = "full",
    profile: str = "Standard",
    limits: Limits = DEFAULT_LIMITS,
    registry: Registry | None = None,
) -> tuple[Document | None, Report]:
    if mode not in ("structural", "full"):
        raise ValueError("unknown validation mode")
    capabilities = registry if registry is not None else Registry(profile)
    deadline = monotonic() + limits.seconds

    def guard() -> None:
        if monotonic() >= deadline:
            raise LimitExceeded

    try:
        guard()
        data = decode(source, limits, advanced=capabilities.advanced)
        guard()
        doc = construct(data)
        selected = capabilities.resolve(doc)
        work: list[Result | Check] = []
        state = "valid"
        unknown = False
        for name, module in selected.items():
            record = doc.modules[name]
            path = "/modules/" + name
            if module is None:
                unknown = True
                if record["required"]:
                    state = "unsupported"
                code = "required-module" if record["required"] else "optional-module"
                work.append(Result(path, code, "unsupported"))
            else:
                for check in module.prepare(doc.graph, record["data"], path + "/data"):
                    guard()
                    work.append(check)
        if unknown:
            doc._opaque_snapshot = encode(representation(doc))
        guard()
    except Invalid as exc:
        return None, _failure(exc.code, exc.path)
    except (LimitExceeded, TimeoutError, MemoryError, RecursionError):
        return None, _failure("limit")
    except Exception:  # noqa: BLE001 - map operational faults to the report contract
        return None, _failure("failure")
    remaining = limits.max_work
    results = []
    for item in work:
        if isinstance(item, Result):
            results.append(item)
            continue
        if mode == "structural":
            status = "skipped"
        elif remaining < item.cost or monotonic() > deadline:
            status = "unknown"
        else:
            remaining -= item.cost
            status = _evaluate(item, deadline)
        results.append(Result(item.path, item.code, status))
    required = {r.status for r in results if r.code == "require"}
    satisfaction = (
        "violated"
        if "refuted" in required
        else "unknown"
        if unknown or required - {"verified"}
        else "satisfied"
    )
    return doc, Report(state, satisfaction, tuple(results))


def _text(value: Document | Graph) -> str:
    doc = Document(value) if isinstance(value, Graph) else value
    text = encode(representation(doc))
    if doc._opaque_snapshot is not None and text != doc._opaque_snapshot:
        raise ValueError("unsafe edit involving opaque modules")
    return text


def validate(value: bytes | str | Document | Graph, **options: Any) -> Report:
    """Validate original bytes, JSON text or an in-memory model."""
    try:
        source = value if isinstance(value, (bytes, str)) else _text(value)
    except (ValueError, TypeError):
        return _failure("schema")
    return _pipeline(source, **options)[1]


def _read(path: str | Path, limits: Limits) -> bytes:
    with open(path, "rb") as stream:
        return stream.read(limits.max_bytes + 1)


def validate_file(path: str | Path, *, limits: Limits = DEFAULT_LIMITS, **options: Any) -> Report:
    try:
        return validate(_read(path, limits), limits=limits, **options)
    except OSError:
        return _failure("failure")


def loads(source: str | bytes, **options: Any) -> Document:
    """Read a structurally valid document, rejecting unsupported required modules."""
    doc, report = _pipeline(source, mode="structural", **options)
    if report.document != "valid" or doc is None:
        raise DocumentError(report)
    if doc._opaque_snapshot is not None:
        import warnings

        names = ", ".join(r.path for r in report.results if r.code == "optional-module")
        warnings.warn(
            f"Partial validation: preserving unsupported modules {names}",
            PartialValidationWarning,
            stacklevel=2,
        )
    return doc


def load(path: str | Path, *, limits: Limits = DEFAULT_LIMITS, **options: Any) -> Document:
    return loads(_read(path, limits), limits=limits, **options)


def dumps(value: Graph | Document, **options: Any) -> str:
    text = _text(value)
    loads(text, **options)
    return text


def dump(value: Graph | Document, path: str | Path, **options: Any) -> None:
    data = dumps(value, **options)
    Path(path).write_bytes(data.encode())


def normalize(source: bytes | str, **options: Any) -> str:
    return dumps(loads(source, **options), **options)
