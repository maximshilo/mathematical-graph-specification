# Feature catalogue and draft 2 scope review

Core remains a finite binary graph. Standard adds constraints, positions and topological orders. The optional [Advanced profile](../spec/modules/advanced.md) adds the modules under review here. This is a draft scope decision. See [proposals](../proposals/README.md) for status.

| Area | Included for review | Deferred and why |
| --- | --- | --- |
| Generalized graphs | Hyperedge occurrences with roles, attributes and relations | Nested graphs and hyperedge-specific predicates need projection and identity rules |
| Geometry | Cubic Béziers, polylines, rotations, faces and orientable genus witnesses | Nonorientable surfaces need twist data. Geometric crossing and nesting tests require a precision model |
| Visualization | Geometry data independent of rendering | Styles, routing and display hints can live in optional application modules until there is a portable rendering contract |
| Invariants | Diameter and paired clique/coloring or matching/cover bounds | Treewidth, girth, general planarity decisions and optimum search need independent resource policies |
| Certificates | Walks, paths, cycles, partitions, trees, strict partial orders, coloring and matching | Directed branching and hypergraph traversal need different applicability rules |
| Networks | Entity occurrences, interlayer links, discrete schedules and events | Recurring calendars, clock synchronization and stochastic timing require agreed clock semantics |
| Optimization | Integral flows, cut bounds and fixed-value minimum cost certificates | General objectives, fractional capacities and solver exchange need domains and precision rules |
| Subgraphs | Existing relation projections and derived snapshots retain all vertices | Vertex-induced selections and first-class subgraph identity need reference lifetimes |
| Operations and minors | External tools may compute new documents | Deletion, contraction and minor certificates need a map of surviving identities and attribute conflicts |
| Duals | Verified facial walks supply input to an external dual construction | Disconnected face grouping and edge correspondence need explicit choices |
| Products | Explicit materialized graphs remain representable | Cartesian, tensor and strong products differ on loops, orientation and parallel identity |
| Construction | Bounded complete, cycle and generalized Petersen families | Arbitrary executable generators are excluded. Other families need counts and equivalence vectors |
| Exchange | JSON, optional module negotiation and offline schemas | [Text and binary experiments](../proposals/0010-encodings.md) need independent implementations and more evidence |

For a specialized extension, use a controlled namespace and define exact versions, targets, dependencies, resource bounds, fallback and a minimal counterexample. Use metadata for inert annotations. A machine-checkable constraint needs a module with a report mapping. No reader may fetch code based on an identifier.
