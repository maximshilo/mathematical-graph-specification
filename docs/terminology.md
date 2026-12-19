# Reading MaGraSpec

| Term | Meaning | Example |
| --- | --- | --- |
| Graph | Vertices, edges, relations, incidence and attributes | Two switches and two cables |
| Document | A graph with its metadata and module records | The inventory plus a proposed drawing |
| Identity | What distinguishes objects even when values match | Two equal-weight cables have separate identities |
| Incidence | One endpoint occurrence of an edge | A loop has two at the same vertex |
| Relation | A named selection of edges over all vertices | The monitored cables, including both endpoints and all isolates in the view |
| Layer | A possible future context for entity occurrences | A station on two train lines may have two occurrences |
| Attribute | Typed data on an object | Latency measured in milliseconds by convention |
| Claim | A statement offered for verification | The graph is connected |
| Requirement or constraint | A condition that must hold for the intended use | All degrees must equal two |
| Structure | Associated mathematical data | A sequence of vertices |
| Witness or certificate | Evidence for a particular assertion | A topological order witnesses acyclicity |
| Module | Versioned additional semantics | Coordinate assignments |
| Profile | A named set of capabilities | A reader supporting only the core |

A failed witness leaves the underlying statement open unless a separate check decides it. The [graph model](../spec/abstract-model.md) gives the formal vocabulary.
