# 8.3 Topological order certificates

The `magraspec:order` 0.1 payload is an array of objects with required `order` (an array of vertex Id references) and optional `relation` (a relation Id). No other fields are permitted. An omitted relation selects the whole graph. Every referenced name MUST resolve. No undirected edge may occur in the selected projection.

Each record is an independent witness for `acyclic` on that scope. It works without the constraints module. Verification proceeds as follows.

1. Check that the list contains every vertex exactly once, including isolates.
2. For each selected edge from u to v check that the position of u is strictly smaller than the position of v.

Both conditions are necessary and sufficient for accepting the order. Empty order on an empty vertex set passes. A loop makes every order fail. A repeated known vertex, omission or backward arc refutes the certificate while leaving the document structurally valid. An unknown vertex instead breaks reference integrity.

Report the certificate at its own record. When a claim or requirement is present, evaluate the proposition independently of certificate failure. A passing certificate may establish the same scoped proposition. Its result does not establish acyclicity of a larger scope.
