# Use cases and expected distinctions

Read each row as a possible test. The [catalogue](feature-catalogue.md) describes scope. Advanced denotes the opt-in draft 2 capabilities. Later marks unresolved scope.

| Instance | Question | Expected observation | Scope |
| --- | --- | --- | --- |
| Empty graph, singleton, triangle | What counts as connected? | Respectively false, true, true under this draft | 0.1 |
| Petersen graph | Does each vertex have degree three? | Yes for the ordinary ten-vertex graph. Symmetry and generation are separate | 0.1 degree, Advanced generation |
| K3,3 | Does bipartiteness imply planarity? | This graph is bipartite and nonplanar | Later predicates |
| Cube | Is a proposed rotation system valid? | Degree three alone cannot validate a proposed embedding | 0.1 degree, Advanced topology |
| Road map | Can a road be one-way beside a two-way link? | Preserve direction per edge and coordinates separately from weight | 0.1 |
| Maximum flow | Does a feasible flow maximize throughput? | Need an upper bound, for example a matching cut capacity | Advanced |
| Build dependencies | Can a task absent from all arcs be omitted? | An order missing an isolate fails even on a DAG | 0.1 |
| Cluster | Is a monitored cable an extra physical edge? | Shared membership counts once in the union | 0.1 |
| Transit | Does changing lines require a transfer edge? | Represent distinct occurrences of a station before computing transfer cost | Advanced layers |
| Group message | Is one broadcast three separate events? | Retain the single event and all incidences | Advanced hypergraphs |
| Trace | Is an event active exactly at its end time? | Requires explicit interval conventions | Advanced temporal |
| Coloring | Do three available colors imply chromatic number three? | A proper assignment shows an upper bound only | Advanced certificates |
