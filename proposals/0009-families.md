# MEP 0009 — Bounded families

**Status** Accepted for 0.1.0-draft.2

Materializing a billion-vertex complete graph to inspect its order would exhaust memory. Closed families provide constant-operation counts and output-linear expansion. Explicit labels preserve names without an isomorphism search. A named-edge rendering can be isomorphic but fail exact equality. The [generalized Petersen convention](https://networkx.org/documentation/stable/reference/generated/networkx.generators.small.generalized_petersen_graph.html) gives the usual Petersen graph at (5,2).

See [section 11.7](../spec/modules/advanced.md) and the [corpus](../conformance/manifest.json). Older readers retain optional payloads as opaque data and flag required ones as unsupported.
