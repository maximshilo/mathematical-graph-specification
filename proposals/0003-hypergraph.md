# MEP 0003 — Attributed hyperedges

**Status** Accepted for 0.1.0-draft.2

A multicast may carry two deliveries to the same process via distinct ports. A set of nodes loses a delivery. Replacing a broadcast with pairwise edges changes connectivity and degree for earlier consumers. [Chapter 11](../spec/modules/advanced.md) instead keeps a separate occurrence collection over shared vertex and relation names. Storage and a full degree scan scale with hyperedges, memberships and occurrences. Use required envelopes when ignoring a broadcast would be unsafe. Older Core and Standard readers report unsupported capability. No hypergraph predicates are inferred from binary predicates.

## HIF mapping assessment

The [HIF schema](https://github.com/HIF-org/HIF-standard/blob/main/schemas/hif_schema.json) has separate incidences carrying edge, node, optional direction, weight and attributes. For a homogeneous undirected or directed network, group by string edge ID, retain explicit nodes (including isolates) and edges (including empty edges), map node to vertex, missing direction to end and head/tail literally. Require consistent roles. Reverse by emitting one incidence per occurrence. Only use scalar attributes with nonempty keys. A dedicated weight needs an agreed attribute name without collisions. Confirm the destination preserves duplicate occurrences before conversion.

Reject or disclose integer/string ID collisions, mixed orientation in a single network type, nested attributes, one-sided roles, simplicial closure, relation memberships, binary overlays and other module payloads outside this common subset. For example, coercing integer 1 and string “1” to the same ID changes incidence. This assessment defines no general HIF converter. [Cases](../conformance/manifest.json) include the repeated delivery, empty edge, malformed roles and an older reader.
