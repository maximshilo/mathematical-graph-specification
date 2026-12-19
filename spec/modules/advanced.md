# 11. Advanced profile

This opt-in profile includes Standard and the exact 0.1 modules below. The [base schema](../../schemas/magraspec-0.1.schema.json) applies first. Advanced readers MUST also apply the [supplement](../../schemas/advanced-0.1.schema.json) at stage 3. The conjunction defines the closed record shapes, required fields, numeric domains and alternatives. A failure is `schema` at root. The supplement alone cannot validate a document. Unrecognized versions stay opaque. Modules are independent, with no implicit dependencies.

Use the [validation pipeline](../validation.md) and its ordering. At stage 6 visit payload records in order. For a top-level record field `relation`, check it first and report `relation` at that field if unknown. Absence selects the whole binary graph. The projection includes all vertices. Every subsequent reference or applicability failure specified here is `domain` at the record, including unknown vertices, missing edge names and references outside scope. Edge references always use explicit IDs. No positional references to core arrays are permitted.

In stage 7 each record with a `kind` emits one result at that record with that code (`claim` or `require`). It asks whether **this submitted structure** meets the stated test. A failed submission says nothing about other possible solutions. Only requirements affect satisfaction. Structural mode skips those checks. Records without a kind are data only. Usual work limits and unknown results apply. Payload arrays retain their order on interchange even when a predicate ignores order.

## 11.1 Hypergraph

`magraspec:hypergraph` supplies a separate set H over V. Each record names one unique hyperedge by `id`, independent of the binary edge namespace. Its `incidences` encode a finite multiset of (vertex, role, attributes) occurrences. Equal entries contribute separately. Omitted role means `end`. Roles MUST be all ends or include both tails and heads with no ends. The empty array is an undirected empty hyperedge. Singleton edges, repeated roles, a vertex on both sides and parallel hyperedges are legal. Every vertex MUST exist.

Optional `attrs` on a hyperedge or occurrence default to an empty scalar map. Optional `relations` defaults to the singleton default relation and MUST contain distinct declared names. In a projection count a member once, and count every matching occurrence for its hyperdegree, optionally filtered by role. Core degrees, predicates and edges are unchanged. See [group communication](../../examples/advanced/multicast.magraspec).
