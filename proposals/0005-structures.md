# MEP 0005 — Structures and invariants

**Status** Accepted for 0.1.0-draft.2

A coloring alone cannot establish the chromatic number. Paired coloring and clique submissions allow a tight bound while the matching and cover on a triangle show a gap. Explicit edge IDs avoid guessing between parallel edges. Partial orders include their closure, so a two-arc chain missing its transitive pair fails even though the graph admits a topological order. Most checks take linear expected time with indices. Direct transitivity costs up to O(|pairs|·|V|) after deduplication and repeated breadth-first searches cost O(|V|·(|V|+|E|)). Budget these before evaluation.

See [section 11.3](../spec/modules/advanced.md) and the [corpus](../conformance/manifest.json). Older readers retain optional payloads as opaque data and flag required ones as unsupported.
