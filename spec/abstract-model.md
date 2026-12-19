# 1. Abstract model

## 1.1 Domains

All sets in a particular graph are finite. Let **Id** be the domain of nonempty sequences of Unicode scalar values. Use exact scalar sequence equality without trimming, case folding or normalization. A string containing only a space is therefore a possible identifier. Authors SHOULD prefer visibly distinct names. Let **Value** be the data domain in [chapter 3](attributes.md).

Write a graph as

$$
G=(V,E,R,\iota,\mu,A).
$$

| Symbol | Type and interpretation |
| --- | --- |
| V | Set of vertices with an injective naming map into Id |
| E | Set of edge objects with a partial injective naming map into Id |
| R | Set of relation names in Id containing the distinguished name `default` |
| ι | Total function assigning each edge a finite multiset of pairs in V × {end, tail, head} |
| μ | Total function assigning each edge a nonempty subset of R |
| A | Function assigning each target a finite partial map from Id to scalar values |

Naming maps are intrinsic parts of the named object sets. Targets form the disjoint union of the graph itself, vertices, edges and relations. The graph target refers to the single graph in this document. A multiset counts repeated occurrences. The [binary incidence rule](core.md) restricts ι in this version. The more general domain leaves room for later arities.

## 1.2 Document

A document D consists of G, a metadata map M and a module map X. A module entry contains a version, a required flag and a payload. The recognized portions of X supply logical collections of claims P, constraints C, structures S and witnesses W. Thus the expanded view is

$$
D=(G,P,C,S,W,M,X).
$$

The four collections are interpretations of payloads, never additional copies to reconcile. Without modules they are empty. A structure used as evidence can occur in both S and W. Repeated statements retain their individual locations. Each statement has an interpretation over a particular projection of G. Evaluating it cannot alter G.

## 1.3 Ordinary graphs

An ordinary simple undirected graph on a finite set U with edge set F of two-element subsets embeds by naming each vertex uniquely, taking one anonymous edge per member of F, giving both occurrences role **end**, assigning sole membership in **default**, and leaving attributes, metadata and modules empty. Recover F by forgetting identity and reading the unordered pairs. This inverse applies to the simple case only.

With V empty, E must be empty because every edge needs endpoints. With E empty, V can still contain any finite number of isolated vertices. Empty relations are permitted in both cases.
