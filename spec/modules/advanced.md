# 11. Advanced profile

This opt-in profile includes Standard and the exact 0.1 modules below. The [base schema](../../schemas/magraspec-0.1.schema.json) applies first. Advanced readers MUST also apply the [supplement](../../schemas/advanced-0.1.schema.json) at stage 3. The conjunction defines the closed record shapes, required fields, numeric domains and alternatives. A failure is `schema` at root. The supplement alone cannot validate a document. Unrecognized versions stay opaque. Modules are independent, with no implicit dependencies.

All eight payloads are arrays. Each module identifier below has the prefix `magraspec:` and version `0.1`. Each envelope independently selects its required flag. A producer SHOULD set required when the binary view alone would mislead a consumer.

| Module | Records |
| --- | --- |
| hypergraph | Hyperedges with attributed incidences |
| curves | Proposed edge shapes |
| embedding | Rotation systems and genus witnesses |
| structures | Named tests of structures and invariants |
| layers | Entity occurrences and links |
| temporal | Timelines with edge schedules |
| optimization | Integral flow and cut checks |
| families | Bounded implicit graphs and equality tests |

Use the [validation pipeline](../validation.md) and its ordering. At stage 6 visit payload records in order. For a top-level record field `relation`, check it first and report `relation` at that field if unknown. Absence selects the whole binary graph. The projection includes all vertices. Every subsequent reference or applicability failure specified here is `domain` at the record, including unknown vertices, missing edge names and references outside scope. Edge references always use explicit IDs. No positional references to core arrays are permitted.

In stage 7 each record with a `kind` emits one result at that record with that code (`claim` or `require`). It asks whether **this submitted structure** meets the stated test. A failed submission says nothing about other possible solutions. Only requirements affect satisfaction. Structural mode skips those checks. Records without a kind are data only. Usual work limits and unknown results apply. Payload arrays retain their order on interchange even when a predicate ignores order.

## 11.1 Hypergraph

`magraspec:hypergraph` supplies a separate set H over V. Each record names one unique hyperedge by `id`, independent of the binary edge namespace. Its `incidences` encode a finite multiset of (vertex, role, attributes) occurrences. Equal entries contribute separately. Omitted role means `end`. Roles MUST be all ends or include both tails and heads with no ends. The empty array is an undirected empty hyperedge. Singleton edges, repeated roles, a vertex on both sides and parallel hyperedges are legal. Every vertex MUST exist.

Optional `attrs` on a hyperedge or occurrence default to an empty scalar map. Optional `relations` defaults to the singleton default relation and MUST contain distinct declared names. In a projection count a member once, and count every matching occurrence for its hyperdegree, optionally filtered by role. Core degrees, predicates and edges are unchanged. See [group communication](../../examples/advanced/multicast.magraspec).

## 11.2 Curves and orientable embeddings

Each `magraspec:curves` record names a different existing binary edge and gives a planar polyline through its points or a cubic Bézier with four points in control order. Points are ordinary coordinate pairs. Use tail to head for arcs and ascending endpoint order for links. These are independent drawing proposals. Neither agreement with vertex coordinates nor a crossing test is implied.

A `magraspec:embedding` record proposes a cellular embedding of each connected component on its own closed orientable surface. Ignore edge directions. A dart [edge ID, side] starts at the lesser endpoint for side 0 and the greater for 1, including two distinct sides for a loop. All rotation keys MUST name vertices and all darts MUST reference edges in scope.

Verify as follows. All scoped edges must be named. Require one cyclic dart list per vertex, including empty lists for isolates. Each dart must occur exactly once at its origin. Follow each dart to its opposite, then take the cyclic successor there. Count all permutation orbits as facial walks plus one empty face per isolated vertex. Optional `faces` must list all nonempty orbits, ignoring cyclic start and list order but retaining orientation and multiplicity. Require 2g = 2c − |V| + |E| − F, where c counts components and g is the proposed total genus. Zero verifies a planar witness. No relative nesting or common outer face is specified. A bad rotation refutes that witness alone. See the [cube](../../examples/advanced/cube.magraspec).

## 11.3 Structures and invariants

Each `magraspec:structures` record binds a test to one scope. All listed vertices and color keys MUST exist. Named edges MUST belong to that scope. Verify these exact predicates.

| Type | Verification |
| --- | --- |
| walk | One more vertex than edge, with each named edge joining the corresponding consecutive pair in permitted direction. Repetitions allowed. |
| path | Walk with all vertices distinct. |
| cycle | Nonempty edge walk closed at its first vertex, with distinct edges and no other repeated vertices. Loops and two parallel edges can witness cycles. |
| partition | Nonempty blocks cover V exactly once. Empty block list covers empty V. |
| partial-order | Directed scope only. Distinct ordered pairs form an irreflexive transitive relation on V containing every arc. Incomparability allowed. |

The remaining tests MUST use undirected scopes. [Triangle certificates](../../examples/advanced/certificates.magraspec) demonstrate simultaneous checks.

| Type | Verification |
| --- | --- |
| coloring | Total assignment of labels to V, unequal across every edge, using at most bound distinct labels. |
| clique | At least bound distinct vertices with no repetition and every two adjacent. This gives a lower bound for proper coloring. |
| matching | At least bound edges with all endpoint occurrences distinct. |
| cover | At most bound vertices without repetition touching every edge. This bounds matching size from above. |
| tree | Distinct listed vertices form a nonempty connected tree using exactly the listed edges. If spanning is true require all V. Omitted edges between selected vertices do not matter. |
| diameter | In a nonempty connected graph the greatest unweighted shortest distance equals value. Otherwise false. |

Bounds are inclusive. To establish an optimum, match a verified lower and upper bound for the **same** projection and quantity. Each result remains independent.

## 11.4 Multilayer views

Each `magraspec:layers` record names a distinct independent view. The declared layer names MUST be unique. Entities are local identifiers introduced by occurrences. Within one layer occurrences MUST establish a partial one-to-one correspondence between existing vertices and entities. Across layers vertices and entities may recur. A link binds a named edge to occurrences of its endpoints, in tail/head order for arcs or ascending vertex ID for links. Use fromLayer for the first endpoint and toLayer for the second. Both occurrences MUST exist. The triple (edge, fromLayer, toLayer) MUST be unique within a view, ignoring layer order for undirected loops.

An intra link MUST stay within one layer. Inter and transfer MUST cross layers. A transfer additionally MUST preserve entity identity. A named edge can participate in several layers without increasing core degree. A view need not cover the whole graph. [Transit](../../examples/advanced/transit.magraspec) models rail and bus stops as separate vertices of one hub.

## 11.5 Discrete time and snapshots

Every `magraspec:temporal` record defines a uniquely named timeline. Each timestamp is a signed integer offset from the record's opaque origin in the stated unit. The unit tick is application defined. Never infer cross-timeline alignment. A named edge MUST exist and occur in at most one schedule per timeline. Each interval [a,b) MUST have a < b. Intervals MUST be ordered and disjoint. Events MUST be in nondecreasing time order. Equal timestamps preserve array order and multiplicity. Event attributes describe observations without overriding edge attributes.

A snapshot at t keeps all vertices, relations and unscheduled edges. Keep a scheduled edge once if any interval contains t or any event has time t. Empty schedules disable their edge. Retain attributes and identity. The result is a binary graph. No modules or validation results are carried forward. The [communication trace](../../examples/advanced/trace.magraspec) has two simultaneous packet observations.

## 11.6 Flow and cut witnesses

A `magraspec:optimization` record selects distinct existing source and sink vertices. Every scoped edge MUST be a named arc with a nonnegative integer capacity attribute. For minimum-cost also require an integer cost per scoped arc. All submitted edge, price and side keys or names MUST resolve in scope. Use exact integer sums and products even when intermediate values exceed the wire bound.

- **balance** checks net outflow equal to value at source, its negative at sink and zero elsewhere. Unlisted edges have flow zero. Capacity compliance is a separate condition.
- **feasible** also checks 0 ≤ flow ≤ capacity on every edge.
- **cut** checks that side contains the source, excludes the sink and has no duplicates. Sum capacities of arcs leaving side and compare with value.
- **maximum** requires feasible and cut for the same value. The cut then proves no feasible flow has larger value.
- **minimum-cost** minimizes the sum of flow times cost at fixed value. Verify feasibility, reported total, and one price per vertex. For each arc u to v put r = cost + price(u) − price(v). Require r ≥ 0 if flow is below capacity, and r ≤ 0 if flow is positive. Both conditions apply to interior flows.

These checks certify the submitted primal and dual data. Failed prices or cuts alone do not establish suboptimality. See [two units versus four](../../examples/advanced/flow.magraspec).

## 11.7 Bounded families

A `magraspec:families` record denotes a separate finite graph. It never populates core arrays. Indices start at zero. Use canonical unsigned decimal vertex names or supply exactly one distinct label per index. Generate anonymous undirected edges in default with no attributes or extra relations.

| Family | Parameters and edges | Vertex and edge counts |
| --- | --- | --- |
| complete | n ≥ 0, all i < j < n | n, n(n−1)/2 |
| cycle | n ≥ 3, join each i to (i+1) mod n | n, n |
| petersen | 0 < 2k < n. For 0 ≤ i < n join i to (i+1) mod n, i to n+i and n+i to n+((i+k) mod n). | 2n, 3n |

Parameter and label conditions MUST hold. Without kind the record is an implicit instance. With kind verify exact named graph equality against the whole core, ignoring metadata and modules. Expansion MUST require an explicit finite item budget from the caller. Compute both counts without overflow before allocation. Refuse expansion above the sum budget and report unknown for an incomplete comparison. Never execute arbitrary generators. Compare the [implicit instances](../../examples/advanced/implicit.magraspec) and [explicit Petersen example](../../examples/advanced/petersen.magraspec).

## 11.8 Composition and compatibility

A consumer MAY combine a temporal snapshot and one layer of a validated view by selecting active named edges touching that layer, including interlayer links and transfers. Use set intersection on edge identity. Keep all vertices and relations including isolates. Exclude edges without a binding. The derived graph is independent of the source document. Statements continue to bind to the original graph unless explicitly submitted for the derived graph. Discarding modules in an application view is a projection, never a lossless document rewrite.

In [the composition example](../../examples/advanced/composed.magraspec), the core path is verified even when packet is inactive. The physical selection at tick 5 is empty and at tick 8 has just line. The optional note is unrecognized, so requirements stay unknown. Readers MUST preserve its arrays in order. An implementation lacking Advanced applies its own exact profile. In particular, a malformed 0.1 hypergraph payload is opaque to Standard and a 0.2 hypergraph payload is opaque even to Advanced.
