"""MaGraSpec Python reference implementation."""

from importlib.metadata import version

from . import algorithms
from .codec import Invalid, LimitExceeded, Limits
from .model import Document, Edge, Graph
from .modules import Check, Module, Registry
from .validation import (
    DocumentError,
    PartialValidationWarning,
    Report,
    Result,
    dump,
    dumps,
    load,
    loads,
    normalize,
    validate,
    validate_file,
)

__version__ = version("magraspec")
__all__ = [
    "Check",
    "Document",
    "DocumentError",
    "PartialValidationWarning",
    "Edge",
    "Graph",
    "Invalid",
    "LimitExceeded",
    "Limits",
    "Module",
    "Registry",
    "Report",
    "Result",
    "algorithms",
    "dump",
    "dumps",
    "load",
    "loads",
    "normalize",
    "validate",
    "validate_file",
]
