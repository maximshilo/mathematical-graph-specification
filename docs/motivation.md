# Why exchange a mathematical specification?

A scheduler exports a dependency graph and a proposed build order. The recipient needs to know whether every task occurs exactly once, including tasks without dependencies. Storing a list as a comment leaves that question to local convention.

In MaGraSpec the graph identifies the tasks and arcs. A requirement can specify acyclicity. A proposed topological order is separate evidence. If a file lists a dependent before its prerequisite, the recipient can reject that order while still finding the graph acyclic. The distinction matters when diagnosing a broken solver.

A network provides a second example. Two cables connecting the same switches have different failure modes. One cable may belong to both a physical inventory and a monitoring view. Counting endpoint pairs would merge the cables. Counting memberships would double-count the shared cable. MaGraSpec gives the edges independent identity and defines how to select a view.

The first draft emphasizes these small, falsifiable cases. A graph library, database or drawing tool can consume any supported subset provided it states its capabilities and the information it would lose. See [worked cases](use-cases.md).
