# MaGraSpec 0.1 conformance corpus

[Manifest](manifest.json) · [Expected reports](expected/reports.json) · [Test procedure](../spec/conformance.md) · [Validation rules](../spec/validation.md)

The corpus is language independent. Read the manifest as JSON. Paths are relative to this directory. Each case specifies an ID, input, primary specification section (`rule`), exact profile, mode and shape expectation. Reports are indexed by case ID. Multiple cases can share the same bytes.

| Shape | Procedure |
| --- | --- |
| `skip` | Stop before schema validation because syntax or version selection already determines the report |
| `fail` | Expect the [document schema](../schemas/magraspec-0.1.schema.json) to reject the parsed value |
| `pass` | Expect schema acceptance, then check references, applicability and supported mathematics |

For Advanced cases, shape includes both the document schema and [supplement](../schemas/advanced-0.1.schema.json).

Read input bytes directly. Do not reserialize before testing. Some files deliberately contain malformed syntax, duplicate keys or unpaired escapes. Under `valid/` are positive inputs and capability probes, including a future version whose validity cannot be decided by 0.1. Under `invalid/` are cases with an invalid document result. The expected report controls, including when reusing inputs from [examples](../examples/).

## Minimal runner algorithm

```text
for case in manifest.cases
    bytes = read case.input relative to the manifest
    run validation with case.profile and case.mode
    compare the observed shape stage with case.shape
    check the output against the report schema
    compare the output with reports[case.id] by data equality
```

The [report schema](../schemas/report-0.1.schema.json) checks shape. The expected reports also test aggregation, paths and array order. In particular, compare [backward](valid/backward.magraspec) with [arc-loop](valid/arc-loop.magraspec). Both orders fail. Only the latter graph actually has a directed cycle.

## Coverage guide

| Clauses | Representative cases and expected distinction |
| --- | --- |
| 1–2 | `empty`, `unicode-ids`, `duplicate-vertex`, `duplicate-edge`, `duplicate-relation`, `parallel`, `loop`, `mixed`, `membership`, `unused-relation` cover identities, multiplicity and projections |
| 3 | `null-zero`, `weight`, `bounded`, `number`, `distinct-decimals` test type and numeric boundaries |
| 4–5 | `false-claim`, `failed-requirement`, `optional`, `required`, `unsupported-and-violated` separate truth, obligations and capability gaps |
| 6–7 | `future-wire`, `future-module`, `core`, `core-shape`, `syntax`, `surrogate`, `duplicate-key`, `bad-envelope`, `shorthand`, `expanded` test selection and decoding |
| 8.1 | `empty-checks`, `opposite`, `directed-regular`, `undirected-acyclic`, `degree` test applicability and edge cases |
| 8.2 | `square`, `partial-position`, `coordinates`, `position` check dimensions, partial assignments, references and pointer escaping |
| 8.3 | `standalone`, `repeat`, `omit`, `order-vertex`, `order-scope`, `undirected-order` distinguish failed evidence from ill-formed input |
| 9–10 | `structural`, `build`, `priority`, `structural-first`, `shape-precedence` test modes and first errors |

## Model and capability probes

The migration cases exercise [MEP 0002](../proposals/0002-magraspec.md). Reject `legacy-root`, `legacy-module` and `mixed-root` at the shape stage. Preserve the old strings as ordinary user data in `literal-names`.

For each pair in `equivalentGraphs`, reconstruct both inputs and compare labeled graphs. Round-trip supported inputs and check the following observations in addition to reports.

- `mixed` has three edges. The two physical links are distinct. Only f belongs to monitored. In the whole graph A, B and C have total incidence degrees 2, 3 and 1.
- `parallel` keeps two anonymous edges. `unicode-ids` keeps four vertices. `distinct-decimals` retains two different numbers even on binary floating-point hosts.
- `optional` retains its opaque data on rewrite. Attempting a rename with an unknown module requires preservation guarantees or explicit refusal. No test should trigger external resolution.
- For a synthetic third-party capability test, configure two locally supported modules whose specifications require one another. Expect `dependency` at the first envelope in scalar order. Neither bundled profile includes third-party capabilities.
- Inject a budget stop before decoding and expect a single root `limit` result with status `unknown` and both aggregates unknown. Simulate a check failure on the sole requirement in `failed-requirement`. Expect `document` valid, `requirements` unknown and status `error` on that requirement. Infrastructure controls are implementation-specific.
