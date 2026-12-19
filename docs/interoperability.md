# Interoperability record for Python 0.1.0rc2

The public implementation targets reader, writer, validator and lossless round-trip roles for revision 0.1.0-draft.2. For the public corpus cases, compare original bytes, schema outcomes and exact reports under the specified modes and profiles. The test suite also checks labeled graph equivalence and module preservation. Querying an unknown optional module is unsupported. Rewriting its payload without changes is possible. Unknown required capabilities block a successful read.

## Mapping decisions

| Target | Mapping to exercise | Limit and decision |
| --- | --- | --- |
| NetworkX | Separate multiedges, string vertices, isolated nodes, graph attributes, explicit IDs in a reserved field | Choose one direction for the whole graph. Reject mixed edges even if lossy export is requested. |
| [GraphML](https://graphml.graphdrawing.org/primer/graphml-primer.html) | Single graph, nodes, explicit edge IDs, direction overrides and typed scalar data | Verify directed subsets with a second reader. Retain mixed edges in the MaGraSpec adapter. Readers that lack overrides may reject them. |
| [GEXF 1.3](https://gexf.net/history.html) | Consider mapping a physical link to an edge and a discriminator to kind | Two overlapping relations do not fit a single discriminator. A mapping needs independent membership data, weight precision rules and a policy for dynamics. Deferred. |
| [JGF v2](https://github.com/jsongraph/json-graph-specification/blob/master/README.md) | Compare node keys, endpoints and edge direction with a single relation | A converter needs conventions for shared membership, typed numeric equality, anonymous multiplicity and witnesses. Deferred. |

For a minimal counterexample, put one link in two relations. Duplicating the link to export separate views changes whole-graph degree. Both implemented adapters reject the export by default. Explicitly allowing loss preserves the one physical edge, drops the relation information and emits a warning. Preserve the original document when exchanging application views.

## Reproducing performance measurements

Run `python implementations/python/benchmarks/baseline.py 100 1000` after installing the package. The deterministic input is a directed path with one acyclicity requirement and a full order. Serialization precedes timing. Measure one full validation from bytes with Python allocation tracing enabled. The first measurement includes schema initialization. Figures are illustrative, not release thresholds.

| Vertices | JSON bytes | Gzip bytes | Seconds | Peak traced bytes |
| ---: | ---: | ---: | ---: | ---: |
| 100 | 5,156 | 866 | 0.104 | 169,632 |
| 1,000 | 53,755 | 7,963 | 1.028 | 1,161,730 |

Measured during candidate development on Windows with CPython 3.12.0. Tracing excludes some native allocations. The performance of repeated relation checks and large metadata maps needs separate characterization.
