# MEP 0001 — Recording design decisions

**Status** Accepted for draft development

A change to graph meaning needs an inspectable reason and an implementation test. Direct editorial fixes may bypass proposals. The initial draft is the baseline for future changes.

1. An author opens a **Draft** describing the problem, alternatives, effect on old readers, resource costs and example results.
2. Mark it **In review** when the change and a counterexample are reproducible. Invite implementers to compare interpretations. Keep substantive objections and resolutions in the PR.
3. Repository maintainers record **Accepted**, **Deferred** or **Rejected** with a reason and affected version. Unresolved compatibility impact warrants deferral. The author may mark a proposal **Withdrawn**.
4. An accepted decision becomes effective in a draft when the specification, affected schema and tests agree. Reference the change in the changelog. Preserve old decisions as **Superseded** with a link to the successor.

Example review: an author proposes omitting isolated tasks from an order. A reviewer supplies three vertices with one arc and a two-item order. Existing readers reject the witness. Without a new scope or version the same input would yield incompatible results, grounds for deferral.
