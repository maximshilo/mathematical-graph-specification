# MaGraSpec Python

The development version **0.1.0rc2** implements the [Mathematical Graph Specification](https://github.com/maximshilo/mathematical-graph-specification) **0.1.0-draft.2**, wire version **0.1**. It reads, writes and validates MaGraSpec-JSON using bundled schemas. It supports Core, Standard (default) and the opt-in Advanced profile. The draft and Python API may change.

## Install the published draft 1 release candidate

For draft 2 features use the checkout instructions below.

Use Python 3.11 or newer in a fresh virtual environment.

```sh
python -m pip install magraspec==0.1.0rc1
magraspec --version
```

For both optional adapters, install `"magraspec[all]==0.1.0rc1"`. Run the draft 2 SDK examples with the development package installed.

## Install from a checkout

Run these commands from the repository root.

```sh
python -m pip install "./implementations/python[all]"
magraspec --version
magraspec validate examples/advanced/build.magraspec --report json
```

Use the plain directory path for the base install, or select `[networkx]` or `[graphml]` individually. The validator needs no network access. For a downloaded candidate, install the local wheel with `python -m pip install ./magraspec-0.1.0rc2-py3-none-any.whl`. The command is also available as `python -m magraspec`.

## Build, check and exchange a graph

```python
from decimal import Decimal
import magraspec as m

graph = m.Graph(["compile", "lint", "test"], directed=True)
graph.add_edge("compile", "test", id="dep", weight=Decimal("0.15"))
doc = m.Document(graph, metadata={"example": "build"})
doc.require("acyclic")
doc.add_topological_order(["compile", "lint", "test"])

assert m.validate(doc).requirements == "satisfied"
m.dump(doc, "build.magraspec")
assert m.load("build.magraspec").graph == graph
```

Now try a wrong order on the same graph.

```python
doc.add_topological_order(["test", "compile", "lint"])
report = m.validate(doc)
assert report.document == "valid"
assert report.requirements == "satisfied"
assert report.results[-1].status == "refuted"
```

Inspect individual results before using a proposed solution. A bad witness can coexist with a true requirement.

## Advanced profile in draft 2

Select `profile="Advanced"` on read, write and validation or `--profile Advanced` on the CLI. A required Advanced module stops a Standard reader. Vertex and edge counts in inspect, check and the graph API always describe the binary core.

```python
import magraspec as m
from magraspec.advanced import add_record, hyperdegree
from magraspec.families import expand

message = m.Document(m.Graph(["sender", "receiver"]))
add_record(
    message,
    "magraspec:hypergraph",
    {
        "id": "broadcast",
        "incidences": [
            {"vertex": "sender", "role": "tail"},
            {"vertex": "receiver", "role": "head", "attrs": {"port": 3}},
        ],
    },
)
text = m.dumps(message, profile="Advanced")
assert m.validate(text, profile="Advanced").document == "valid"
assert hyperdegree(message.modules["magraspec:hypergraph"]["data"], "receiver") == 1
pet = expand({"family": "petersen", "n": 5, "k": 2}, max_items=25)
assert m.algorithms.is_regular(pet, 3)
```

Use `add_record(document, identifier, row, required=True)` for all eight Advanced modules. It checks envelope compatibility. Validate before using payload helpers, which expect records from the same graph and scope. See [chapter 11](https://github.com/maximshilo/mathematical-graph-specification/blob/main/spec/modules/advanced.md) for shapes and witness meanings.

- `magraspec.topology.surface(graph, rotation)` returns total genus and nonempty facial walks. Project the graph first for a scoped witness.
- `magraspec.networks.layer_edges(view, layer)` returns named edges touching a layer. Pass the set as `only` to `magraspec.networks.snapshot(graph, timeline, tick, only=...)` to intersect views. The returned graph retains isolates and omits all document modules.
- `magraspec.families.size(row)` computes counts without expansion. Expansion raises `LimitExceeded` if the sum exceeds your budget. Witness evaluation uses work estimates, including higher charges for diameter, partial orders and expansion. Timeouts are cooperative.
- `magraspec.experimental.write_records(document, "text")` yields byte chunks. Use `read_document(bytes_or_stream, "text")` to validate a complete document, or `iter_records(stream, "text")` for provisional fields. These APIs also accept `"binary"` and are experimental.

## CLI

```sh
magraspec validate examples/advanced/cube.magraspec --profile Advanced --report json
magraspec inspect examples/networks/mixed.magraspec
magraspec check examples/basic/triangle.magraspec --property regular --degree 2
magraspec check examples/networks/mixed.magraspec --property acyclic --relation default
magraspec validate examples/mathematical/square.magraspec --mode structural
magraspec normalize examples/basic/triangle.magraspec -o triangle.magraspec
magraspec convert triangle.magraspec --to graphml -o triangle.graphml
magraspec convert triangle.graphml --to magraspec -o imported.magraspec
```

Use `-` for stdin, leave off `-o` for stdout, and use `--report json` for machine-readable validate, inspect or check results. Only validate emits the standard report. Diagnostics go to stderr. Check supports connected, regular and acyclic. The default projection includes every edge once. Selecting a relation retains every vertex.

| Exit | Meaning |
| --- | --- |
| 0 | All requested checks passed, or a successful operation. Structural mode permits skipped mathematics. |
| 1 | Invalid document or a refuted claim, requirement, witness or requested predicate |
| 2 | Usage, read, write, operation or conversion error, including an inapplicable standalone predicate |
| 3 | Validation was inconclusive or a module or wire version was unsupported |

For validate, invalid input takes precedence, followed by operational errors, refutations and incomplete results. This shell policy is separate from standard report semantics.

## Library guide

- `Graph(vertices=(), edges=(), directed=False, attrs=None)` accepts vertex names and endpoint pairs. Add vertices with `add_vertex(name, attrs=...)` or `add_vertices(*names)`. Add a named view with `add_relation(name, attrs=...)`. Add an edge with `add_edge(u, v, id=..., relations=[...], directed=..., attrs=..., weight=...)`. The returned immutable Edge doubles as the deletion handle for an anonymous edge. The default direction affects new edges only.
- `vertices` and `relations` expose read-only name-to-attribute maps. `edges` is a tuple. Use `edge(id)`, `incidences(name)`, `degree(name)`, `vertex_count` and `edge_count`. A loop appears twice in incidences. `remove_edge(handle_or_id)` and `remove_vertex(name)` maintain indices. Remove incident edges before a vertex. `project(name)` creates a read-only snapshot sharing edge records. Equality compares labeled graphs, preserves anonymous multiplicity and ignores declaration order.
- Attribute values may be strings, integers, finite `Decimal` values, Booleans or None, subject to the specification. Use Decimal for fractional weights. Python float input is rejected. Nested data belongs in metadata or module payloads.
- `Document(graph, metadata={}, modules={})` accepts maps of values and versioned envelopes. Use `require` and `claim` with a predicate and optional `relation=`, plus `degree=` for regular. Use `add_topological_order(vertices, relation=...)` for evidence. Add geometry via the module map as in the square example. Validate again after editing.
- `load(path)` and `loads(bytes_or_text)` check structure and references. Invalid or required-unsupported input raises `DocumentError` with a `report`. Unsupported optional data produces `PartialValidationWarning` and survives round trips. The writer conservatively refuses changes to a document loaded with opaque data. To check untrusted files, start with `validate_file(path)` or `validate(bytes)` to get a report even on failure.
- `dump(value, path)` and `dumps(value)` serialize a Graph or Document after structural checks. `normalize(source)` returns deterministic compact JSON with explicit direction on arcs, ordered declarations and maps, canonical undirected endpoints and exact decimal values. Module payload array order is preserved. Normalization is implementation-specific.
- `validate(value, profile="Standard", mode="full")` accepts raw input or a model. The Core profile checks module shapes and reports unsupported semantics. Structural mode skips predicate evaluation. Use `report.to_dict()` for JSON output. For direct computation use `m.algorithms.is_connected(g)`, `is_regular(g, degree)`, `is_acyclic(g)` or `verify_order(g, order)`. Inapplicable checks raise ValueError.
- Pass `limits=m.Limits(...)` to reader, writer or validation functions. Defaults are 16 MiB, depth 64, 1,000,000 values, 1,024 characters per number, absolute exponent at most 10,000, 10,000,000 work units and 30 seconds. Standard checks charge one plus the vertex count, scoped edge count and order length. Limits on elapsed time are cooperative between stages and records. Parsing and individual algorithms can exceed them. Use process isolation for hard CPU and memory budgets. CLI validation exposes `--max-bytes`, `--max-depth`, `--seconds` and `--max-work`.

## Local modules

Register trusted code explicitly. A custom registry replaces the profile selection. Dependencies are pairs of exact names and versions. The preparation function checks structure, raising `Invalid(code, pointer)` for a reference or domain error. Each Check defers work until full evaluation and returns true, false or None (inconclusive). Supply the same registry when reading and writing these modules.

```python
import magraspec as m


def nonempty(graph, data, path):
    yield m.Check(path, "require", lambda: graph.vertex_count > 0)


registry = m.Registry()
registry.register(m.Module("org.example:nonempty", "1.0", nonempty))
doc = m.Document(
    modules={"org.example:nonempty": {"version": "1.0", "required": True, "data": None}}
)
assert m.validate(doc, registry=registry).requirements == "violated"
```

The implementation never downloads modules or follows document-supplied URLs. Extensions must obey the standard report contract. Use application-specific output separately.

## Interoperability

```python
import magraspec as m
from magraspec.adapters import to_networkx, from_networkx, to_graphml, from_graphml

g = m.Graph(["a", "b", "isolated"], [("a", "b"), ("a", "b")])
assert from_networkx(to_networkx(g)).graph == g
assert from_graphml(to_graphml(g)).graph == g
```

- Export rejects document modules, metadata and nontrivial relations by default. Set `allow_lossy=True` or `convert --allow-lossy` to discard these categories with a warning. Unsupported structures still fail. Import maps the graph subset only.
- NetworkX export uses MultiGraph or MultiDiGraph. Mixed direction cannot be represented. String node IDs, isolated vertices, loops and parallel edges survive. The reserved edge attribute `_magraspec_id` carries explicit IDs. NetworkX's local multiedge keys are internal. Use string IDs and supported scalar types when importing.
- GraphML uses UTF-8 bytes and one flat graph with explicit key declarations, graph, node and edge data and direction overrides. Identifiers use ASCII letters, digits, dot, underscore, colon or hyphen. Attributes require a consistent supported type per scope and key. Null, nested graphs, ports, key defaults, hyperedges and arbitrary XML extensions are unsupported. GraphML graph IDs and key declaration IDs are local syntax. Decimal text survives this adapter but third-party double readers may round it. Import rejects DTDs and entities and limits input size and item count. It is a subset reader, not a general GraphML schema validator.
- GEXF and JGF are evaluated in the repository's interoperability notes. There are no converters for those formats in this release.

## Development

From the repository root in a clean environment, run the following after edits. Install normally so the build hook assembles the authoritative resources.

```sh
python -m pip install "./implementations/python[all,dev]"
cd implementations/python
ruff check .
ruff format --check .
mypy src
python -m pytest -q
python -m pytest -q tests/test_conformance.py
python benchmarks/baseline.py 100 1000
```

The corpus runner needs the public repository. The installed package works independently. See RELEASING.md in the repository for clean builds and verification. Apache-2.0 applies to this package.
