# Related work and conversion questions

Research snapshot, 2026-12-19. Version numbers identify the editions compared. Undated web manuals refer to the linked pages at review time. These are design comparisons, not benchmarks or promises about all software using a format.

## Three tests for an interchange format

**Count two distinct cables from A to B.** The [DOT grammar](https://www.graphviz.org/doc/info/lang.html) permits repeated edges in a non-strict graph. In a strict graph, a second statement for the same pair can change attributes on the existing edge. [GEXF 1.3](https://gexf.net/history.html) adds edge kind for parallel edges. A converter needs to preserve multiplicity even when the two links carry identical values.

**Send an arc and an undirected link together.** [GraphML's primer](https://graphml.graphdrawing.org/primer/graphml-primer.html) describes direction overrides, hyperedges, nesting and ports. The [NetworkX GraphML reader](https://networkx.org/documentation/stable/reference/readwrite/generated/networkx.readwrite.graphml.read_graphml.html) specifically excludes mixed graphs, hypergraphs, nested graphs and ports. A format-level mapping alone cannot guarantee a round trip through that reader. In DOT, graph kind selects the edge operator. Styling arrowheads is a drawing convention and needs a separate agreement to reconstruct mixed semantics.

**Exchange evidence.** An application could store a proposed order in an attribute. To check it, a recipient must agree on scope, direction and whether isolates belong in the order. [SHACL, W3C Recommendation 2017](https://www.w3.org/TR/2017/REC-shacl-20170720/) separates RDF data, shapes and validation reports. [PACE 2017 Treewidth](https://pacechallenge.org/2017/treewidth/) pairs instances and decomposition files with a verifier. A valid decomposition gives an upper bound on treewidth. Independent evidence would be needed to establish minimality. MaGraSpec uses separate results for a proposition and its supplied evidence.

## Other precedents

| Source | Relevance to a mapping or experiment |
| --- | --- |
| [JSON Graph Format v2](https://jsongraphformat.info/) and [JSON Schema 2020-12](https://json-schema.org/draft/2020-12) | Compare JSON shapes and extension vocabularies. Check endpoint references after validating shapes. |
| [Apache TinkerPop GraphSON 3.0](https://tinkerpop.apache.org/docs/3.6.2/upgrade/) | Check which typed values retain their identity through a JSON conversion. |
| [GML through NetworkX](https://networkx.org/documentation/stable/reference/readwrite/gml.html) | Exercise escaping of non-ASCII labels and custom values. |
| [graph6 and sparse6](https://users.cecs.anu.edu.au/~bdm/data/formats) | Compact undirected baselines. Compare on the common graph subset and account separately for lost names and attributes. |
| [Edge lists](https://networkx.org/documentation/stable/reference/readwrite/edgelist.html) including two-column CSV | Test A–B with isolated C. An endpoint-only export cannot recover C without extra data. |
| [DIMACS challenges](https://archive.dimacs.rutgers.edu/archive/Challenges/) | Specify the benchmark problem and edition when proposing a conversion. |
| [Hypergraph Interchange Format](https://github.com/HIF-org/HIF-standard) | Head and tail roles on incidences inform the proposed hypergraph module. A group event cannot safely be replaced by independent pairwise events. |
| [Planar code](https://users.cecs.anu.edu.au/~bdm/data/planegraphs.html) | Cyclic neighbor order carries embedding information. A coordinate list has different semantics. |

These cases establish design requirements. They leave open whether another language already satisfies all of them.
