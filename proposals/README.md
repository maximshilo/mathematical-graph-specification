# MaGraSpec Enhancement Proposals

- [0001 — Recording design decisions](0001-process.md)
- [0002 — Adopt MaGraSpec](0002-magraspec.md)

## Draft 2 · Accepted for draft development

- [0003 — Attributed hyperedges](0003-hypergraph.md)
- [0004 — Curves and orientable embeddings](0004-embeddings.md)
- [0005 — Structures and invariants](0005-structures.md)
- [0006 — Multilayer views](0006-layers.md)
- [0007 — Discrete time and snapshots](0007-temporal.md)
- [0008 — Flow and cut witnesses](0008-optimization.md)
- [0009 — Bounded families](0009-families.md)
- [0010 — Experimental record encodings](0010-encodings.md)
- [0011 — Composition and compatibility](0011-composition.md)

## Process

Use an MEP for an observable change to interpretation, validity, compatibility or the proposal process. Open a discussion in an issue, copy the [template](template.md), and submit a PR under a descriptive filename. A maintainer assigns the next unused four-digit number before acceptance. Keep the rationale after the change lands.

[MEP 0001](0001-process.md) defines the process. The specification describes the resulting behavior. For example, allowing empty hyperedges would need a definition of incidence, an example with zero endpoints, failure behavior for older readers and a decision about which module owns the feature.
