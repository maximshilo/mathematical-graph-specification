# MEP 0008 — Flow and cut witnesses

**Status** Accepted for 0.1.0-draft.2

An unrestricted objective language would require a solver contract. Here each check takes one linear scan with integer arithmetic. Sending two units in the example is feasible and cheapest for its value but leaves capacity unused. A [matching cut bound](https://www.cs.cornell.edu/courses/cs6820/2018fa/handouts/Kozen-Lec16.pdf) proves maximum value. Nonnegative [residual reduced costs](https://courses.csail.mit.edu/6.854/20/Notes/n09-mincostflow.html) rule out improvement at fixed balances since prices telescope on circulations. Checking only forward arcs would overlook undoing expensive flow.

See [section 11.6](../spec/modules/advanced.md) and the [corpus](../conformance/manifest.json). Older readers retain optional payloads as opaque data and flag required ones as unsupported.
