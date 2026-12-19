# 8.1 Constraints and claims

The `magraspec:constraints` 0.1 payload is an array of statement objects. Every object MUST contain `kind` (`claim` or `require`) and `predicate` (one of the exact names below). Optional `relation` selects a single relation by Id. Omission selects the whole graph. The only further field is `degree`, required exactly for `regular`. All statements assert positive propositions.

| Predicate | Applicable input | True precisely when |
| --- | --- | --- |
| `connected` | Any graph | V is nonempty and every pair of vertices is joined by a walk after forgetting direction |
| `regular` | No directed edge in scope | Every vertex has undirected degree equal to `degree`, a nonnegative integer within the numeric domain |
| `acyclic` | No undirected edge in scope | No directed cycle exists, including a loop or a pair of opposite arcs |

Connectivity is weak on directed inputs. A singleton is connected. Two isolated vertices are disconnected. Regularity counts each parallel edge separately and an undirected loop twice. The empty vertex set satisfies regularity for every permitted degree by universal quantification. A nonempty edgeless graph is regular only for degree zero. An edgeless graph is acyclic and eligible for both direction-restricted checks regardless of the encoding default.

Use the projection before testing applicability. For a mixed graph an unscoped regularity assertion is inapplicable, but one selecting an undirected relation may be valid. Each array element yields its own result. Claims do not enter the conjunction of requirements. See [reports](../validation.md).
