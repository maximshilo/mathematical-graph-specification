# Reviewing draft 2

Start with the [Advanced profile](../spec/modules/advanced.md). Review [proposals 0003–0011](../proposals/README.md) independently. The [base schema](../schemas/magraspec-0.1.schema.json), [report schema](../schemas/report-0.1.schema.json), wire identifier and default Standard checks are unchanged. Advanced uses an [additional schema](../schemas/advanced-0.1.schema.json). Select the profile explicitly when exchanging validation results.

Use Python 3.11 or newer. Install `magraspec==0.1.0rc2` from PyPI for draft 2, or run the full checks from the repository root as follows.

```sh
python -m pip install "./implementations/python[all,dev]"
magraspec validate examples/advanced/multicast.magraspec --profile Advanced --report json
magraspec validate examples/advanced/cube.magraspec --profile Advanced --report json
python -m pytest -q implementations/python/tests
```

## Review questions

| Input | Check | Expected observation |
| --- | --- | --- |
| [Multicast](../examples/advanced/multicast.magraspec) | Count head occurrences at R and compare with binary degree | Two heads but one binary incidence. Standard reports a missing required capability |
| [Cube](../examples/advanced/cube.magraspec) | Count facial walks | Six squares regardless of the proposal for edge AB |
| [K₃,₃](../examples/advanced/bipartite-surface.magraspec) | Compare two genus claims for the same rotation | Zero fails and one succeeds. A failed rotation alone cannot decide planarity |
| [Disconnected graph](../examples/advanced/separate-components.magraspec) | Exchange the two sides of the bridge face | Still valid up to cyclic start |
| [Triangle](../examples/advanced/certificates.magraspec) | Compare lower and upper bounds | Three colors and a three-clique prove the chromatic number. The matching and cover leave a gap |
| [Transit](../examples/advanced/transit.magraspec) | Change the bus hub's entity | A transfer connecting different entities fails structurally |
| [Trace with optional data](../examples/advanced/composed.magraspec) | Select the physical layer at ticks 5 and 8 | Zero then one edge. A core path still verifies and aggregate obligations remain unknown |
| [Flow](../examples/advanced/flow.magraspec) | Compare throughput and cost | Two units can be cheapest at fixed value but suboptimal for maximum flow. Four units meet the cut bound |
| [Petersen](../examples/advanced/petersen.magraspec) | Change a vertex label consistently | Isomorphism survives but the exact generator claim fails |

Deliberate refutations exit 1 even on valid documents. An unsupported optional module alone produces exit 3. Compare individual results with the [expected reports](../conformance/expected/reports.json). Run `python implementations/python/benchmarks/records.py` to revisit the [experimental encodings](../proposals/0010-encodings.md). Please include the smallest input, profile, mode and expected report with any discrepancy.
