# 2. Core graph rules

## 2.1 Identity and references

Names are local to a document. Vertices, named edges and relations have separate namespaces. A name MUST occur at most once in each namespace as a declaration. One vertex, one edge and one relation may all be named `x`. A reference MUST resolve to exactly one object in the designated namespace, including when the reference precedes the declaration. No implicit vertex creation is permitted.

Each edge declaration creates one edge. Anonymous edges are distinct even when all their values agree. Only an explicitly named edge can be referenced by name. An index in a diagnostic locates a declaration in one encoding and MUST NOT be used as an edge name. Renaming requires rewriting every affected reference, including module references. See [opaque data](extensions.md).

## 2.2 Incidence

An edge MUST have precisely one of these incidence multisets, for u and v in V.

| Kind | Occurrences | Equality of endpoints |
| --- | --- | --- |
| Undirected | (u, end), (v, end) | Unordered with repetitions |
| Directed | (u, tail), (v, head) | Ordered from tail to head |

A loop has u = v. An undirected loop contributes two to undirected degree. An arc contributes one to the outdegree of its tail and one to the indegree of its head, including a directed loop. Total incidence degree is undirected degree plus indegree plus outdegree. Mixed graphs retain all three counts. Parallel edges have equal incidence multisets and remain separate. Opposite non-loop arcs are distinct and nonparallel. A directed loop and an undirected loop are also nonparallel.

No simplicity restriction is implicit. Neither three undirected occurrences nor two tails and a head are binary edges. Encoding a broadcast as several arcs changes its identity and is outside any lossless conversion defined here.

## 2.3 Membership and scope

The relation named `default` always exists. Each other name MUST be declared. An edge without explicit membership belongs only to `default`. Explicit membership replaces this fallback. It MUST have no repeated or undeclared name. Membership cannot change incidence, direction or attributes.

A scope is either the whole graph (omitted selector) or a single declared relation, including `default`. For a relation r the projection uses **all** of V and exactly the edges e satisfying r ∈ μ(e), with their original identities and incidences. For the whole graph use E once. There is no implied union by endpoint, vertex filtering, inheritance or transitive membership. An empty relation on three vertices yields three isolates.

One edge in both `fiber` and `audit` contributes one to the whole graph's edge count. Two declarations, one in each, contribute two even if both connect A to B. A station on multiple transport layers would require separate occurrences or an explicit mapping, beyond the semantics of membership.

## 2.4 Equality and interchange

Two labeled graphs are equal precisely when their vertex and relation names coincide and there is an edge bijection preserving explicit names (including absence), incidence by vertex name, membership and all corresponding target attribute maps. Equivalently, compare named edges by name and anonymous edges as a multiset of fully attributed records. Declaration order is immaterial. Introducing a name changes labeled equality.

For this draft an unlabeled structural isomorphism permits bijections of V, E and R preserving incidence roles, multiplicities, membership and the distinguished default relation. It ignores remaining names and attribute data. It says nothing about document equivalence.

Document equivalence requires labeled graph equality, equal metadata and the same module keys, flags, versions and payload values under [data equality](attributes.md). This conservative comparison includes payload list order, even when two lists prove the same assertion. Serializers MAY vary spelling or object member order when equivalence is preserved. Byte identity is a separate property.

## 2.5 Reconstruction example (informative)

Take vertices A, B, C, undirected edges f and g between A and B, and an anonymous arc B to C. Put f in physical and monitored, g in physical, and the arc in default. Physical has two edges and isolated C. Monitored has one edge. The whole graph has three edges with total incidence degrees 2, 3, 1. Swapping f and g in the declaration sequence changes nothing. Swapping their memberships while retaining their names changes the labeled graph.
