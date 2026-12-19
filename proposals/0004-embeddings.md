# MEP 0004 — Curves and orientable embeddings

**Status** Accepted for 0.1.0-draft.2

A drawing of K₃,₃ with assigned curves cannot establish planarity. A rotation system checks a proposed orientable embedding without testing segment crossings or searching other rotations. The [surface map construction](https://jeffe.cs.illinois.edu/teaching/comptop/2023/notes/19-surface-maps.html) motivates following the opposite dart and then its successor. Per-component surfaces handle isolates without inventing nesting. Counting orbits and checking multiplicities take linear work in the graph and proposed walks with indexed darts. Addressing an undirected dart by serialized endpoint order would break on normalization.

See [section 11.2](../spec/modules/advanced.md) and the [corpus](../conformance/manifest.json). Older readers retain optional payloads as opaque data and flag required ones as unsupported.
