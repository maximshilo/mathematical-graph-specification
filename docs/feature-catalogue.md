# Feature catalogue

| Area | 0.1 draft | Candidate extensions |
| --- | --- | --- |
| Graph kinds | Finite binary edges, mixed direction, loops, parallel edges, isolates, shared relations | Hyperedges, nested graphs, layers, temporal intervals |
| Values | Scalar attributes, weights and metadata | Units, defaults, exact domains, capacities, costs, probabilities |
| Mathematics | Connectivity, regularity, directed acyclicity | Trees, forests, tournaments, bipartiteness, planarity, diameter, girth, treewidth, chromatic number |
| Geometry and topology | Partial 2D and 3D coordinates | Curves, polylines, darts, rotations, faces, surfaces, styles and layouts |
| Structures | Topological order witness | Walks, paths, cycles, partitions, colorings, partial orders |
| Optimization | Application data only | Flow, cuts, matchings, spanning trees, objectives and optimality certificates |
| Construction | Explicit graphs | Subgraphs, minors, contractions, duals, products and parameterized generators |
| Exchange | JSON, versioned modules, diagnostic reports | Authoring language, binary streams and converters |

Application-defined attributes can store a capacity today. A future flow module would also need to define its domain, direction, conservation law and relation to a proposed solution.
