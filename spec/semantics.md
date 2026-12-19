# 4. Mathematical statements

## 4.1 Truth and obligations

A proposition consists of a predicate, its parameters and a scope as defined in [chapter 2](core.md). Each predicate determines its domain of applicability and a Boolean function on that domain. A positive statement asserts that the function returns true. No negation operator is defined by the core.

A **claim** records a proposition for checking. A **requirement** makes its truth necessary for satisfaction. The distinction survives even when both state the identical proposition. Claims do not affect satisfaction. A false statement does not invalidate the graph. A predicate applied outside its domain is an ill-formed use of that predicate. A verifier that lacks resources to decide an applicable predicate must report the limitation separately.

Invariant values, such as a supplied diameter, require a defined predicate to become checkable assertions. A computed result belongs in a report. Merely writing a value into metadata establishes no truth. All requirements are conjunctive, including repeated ones. An empty set of requirements is satisfied.

## 4.2 Evidence

A **structure** associates mathematical data with the graph. A **certificate** binds a structure to a particular proposition and projection by a specified verification rule. Evidence can be checked without a separately declared claim. The binding is by meaning, independent of the positions of any identical statements in the document. Checks of statements and certificates are reported separately. Invalid evidence alone MUST NOT refute its target. A valid witness supports exactly its stated conclusion.

For example, an incorrect proposed order of an acyclic digraph is a failed certificate for a true proposition. A proper three-coloring establishes an upper bound of three. A spanning tree establishes connectivity. Neither example establishes optimality. An objective would require an explicit feasible domain, value function and comparison rule. The [Advanced profile](modules/advanced.md) applies this distinction to coloring and flow submissions.
