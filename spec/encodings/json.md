# 7. MaGraSpec-JSON

## 7.1 Input

A document MUST be exactly one [RFC 8259 JSON text](https://www.rfc-editor.org/rfc/rfc8259) in UTF-8, without a byte order mark. Reject malformed UTF-8, lone surrogate escapes, duplicate decoded keys at any depth, comments, trailing commas and non-JSON numbers. For example, the keys `"A"` and `"\u0041"` collide. Check duplicates before converting objects to dictionaries. Apply [value limits](../attributes.md) recursively, including opaque content. Object order has no significance. All fields are case sensitive. Record types are closed except for explicit maps and opaque payloads. No implicit string or Boolean conversions are allowed.

The [MaGraSpec Schema](../../schemas/magraspec-0.1.schema.json) uses JSON Schema Draft 2020-12. It covers shape and local domains after decoding. Validate version selection before applying that schema. The following rules define the mapping, including checks that require graph context.

## 7.2 Graph record

| Field | Required | Type and meaning |
| --- | --- | --- |
| `magraspec` | Yes | String `"0.1"` |
| `vertices` | Yes | Array of vertex declarations |
| `edges` | Yes | Array of edge declarations |
| `directed` | No | Boolean default for edges, initially false |
| `relations` | No | Array of relation declarations, initially empty |
| `attrs` | No | Graph attribute map |
| `metadata` | No | Document metadata map |
| `modules` | No | Map keyed by module identifier |

Absent maps are empty. Graph, vertex, edge and relation attributes use `attrs` as defined in [chapter 3](../attributes.md). Arrays may be empty unless a minimum is specified. Resolve declarations as a group before interpreting references. Unused direction defaults are discarded in the model. Preserve isolated vertices and unused relations.

## 7.3 Declarations

A vertex or relation declaration is an Id string or an object with required `id` (Id) and optional `attrs`. The string expands to the object with that ID. An explicit declaration of `default` supplies its attributes. Synthesize the empty default relation only if no such declaration occurs. Two explicit declarations are an error even if spelled differently after JSON escaping.

An edge is a pair `[u,v]` of Id strings or an object with the following fields.

| Field | Rule |
| --- | --- |
| `from`, `to` | Both required, Id references to vertices |
| `id` | Optional Id, otherwise anonymous |
| `directed` | Optional Boolean overriding the graph default, including explicit false |
| `relations` | Optional nonempty array of distinct relation Id references, otherwise just `default` |
| `attrs` | Optional attribute map, with numeric `weight` if present |

A pair expands to an object with only `from` and `to`. After resolving direction, interpret these as tail and head when true, and as interchangeable ends when false. Every array element creates a new edge. Membership arrays designate sets. There is no independent edge list inside a relation. To share an edge, declare it once and list all memberships.

The following two documents have equal labeled graphs.

```json
{"magraspec":"0.1","vertices":["a","b"],"edges":[["a","b"]]}
```

```json
{
  "magraspec":"0.1", "vertices":[{"id":"b"},"a"], "directed":true,
  "edges":[{"from":"b","to":"a","directed":false,"relations":["default"]}]
}
```

## 7.4 Modules

The retired prefix `mgs:` is forbidden on keys of the top-level `modules` map, even for optional entries. See [versioning](../versioning.md).

Each map value is an object with exactly three required fields. The string `version` follows [chapter 6](../versioning.md), `required` is Boolean and `data` is a Value. Keys use the grammar in [chapter 5](../extensions.md). For each of the three Standard module identifiers at version 0.1, the corresponding payload shape applies even to Core readers. Only a processor supporting its semantics proceeds to module reference and applicability checks. The Advanced supplement applies only when that profile is selected. Other payloads are opaque unless explicitly supported.

A round trip MUST preserve [document equivalence](../core.md) if described as lossless. Normalization may expand shorthand but cannot deduplicate edges, drop isolates, reorder payload lists or round decimals.
