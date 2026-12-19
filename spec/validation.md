# 9. Validation and reports

## 9.1 Pipeline

A validator takes input bytes, a capability set, resource limits and a mode. **Full** requests all supported checks. **Structural** stops before mathematical evaluation and reports the supported checks as skipped. Default mode is full. The following order determines a single primary failure for invalid inputs. Stop at the first failing stage. Unless stated otherwise output one result for that failure. Paths are [RFC 6901 JSON Pointers](https://www.rfc-editor.org/rfc/rfc6901) into the input, using the empty string for the root. Escape tilde as `~0` and slash as `~1`, in that order.

For Advanced payloads, [chapter 11](modules/advanced.md) supplements stages 3, 6 and 7 with profile-specific checks. In the table, a reference to a module record means the array element within its `data`. A reference to the envelope means the map value under `modules`. For invalid JSON the empty path denotes the entire byte input.

| Stage | Condition in priority order | Code and path |
| --- | --- | --- |
| 1. Syntax | Invalid encoding, JSON grammar or scalar string | `syntax` at root |
| 1. Syntax | Duplicate decoded object member | `duplicate-key` at root |
| 2. Version | Root object with a syntactically valid version string different from 0.1 in `magraspec` | `version` at `/magraspec`, unsupported |
| 3. Shape | Any other violation of the document schema, including version shape and numeric bounds | `schema` at root |
| 4. Identity | Duplicate explicit ID in vertices, relations, then edges | `duplicate-id` at the second declaration, pointing to its `id` member for object forms |
| 5. Incidence | Bad endpoint or membership, visiting edges in order and checking from, to, then relations in order | `vertex` or `relation` at the offending reference, using pair index for shorthand |
| 6. Modules | Supported module with missing, incompatible or cyclic dependency (including required depending on optional) | `dependency` at module envelope |
| 6. Modules | Unknown relation, unknown vertex or inapplicable predicate or order | `relation` or `vertex` at reference, `domain` at record |
| 7. Evaluation | No structural failure | Collect the results below |

Traverse arrays by increasing index. Within an identity group take the earliest repeated declaration. For stage 6, first check dependencies of all supported entries, then check supported payloads. Visit map keys in ascending Unicode scalar sequence order (shorter prefix first). At a dependency cycle select the first module in that cycle under this order. Within a payload visit records in order, checking relation, then vertex references in order, then applicability for each. A position key's path points to its coordinate array. Skip unsupported payload semantics, including reference checks. Required support is aggregated after structural checks. An error in supported content takes precedence over missing capabilities.

## 9.2 Exact report form

Emit a JSON object containing exactly `document`, `requirements` and `results`. Each result contains exactly `path`, `code` and `status`. The [report schema](../schemas/report-0.1.schema.json) defines shape. The rules here also govern cross-field consistency. Extra human explanations may be supplied outside the report.

- A stage 1–6 failure produces `document: invalid`, `requirements: unknown`, and status `error` on its result. The version exception produces `document: unsupported`, status `unsupported` and unknown requirements.
- If a limit or operational failure prevents completion of stages 1–6, use `document: unknown`, unknown requirements and a single root result with code `limit` and status `unknown` or code `failure` and status `error`, respectively. Do not classify incomplete parsing as invalid input.
- Otherwise emit results in ascending module identifier order and then payload array order. For each unsupported entry emit one result at its envelope with code `required-module` or `optional-module` and status `unsupported`. Use `document: unsupported` if any required entry is unsupported, otherwise `document: valid`. Validity covers only the supported view and all required capabilities. Continue supported checks even if a required capability is missing.
- Each supported statement yields code `claim` or `require` matching its kind. Each order yields code `order`. Point to the record, not its individual fields. Use `verified` for true or accepted and `refuted` for false or rejected. Use `skipped` in structural mode, `unknown` for an inconclusive or limited evaluation and `error` for a check that failed operationally. Report remaining checks even if earlier ones failed. No result is needed for a successful shape, reference or geometry check.
- For the evaluation stage set `requirements` to `violated` if any requirement is refuted. Otherwise use `unknown` if any module is unsupported (even optional, since its obligations are unknown) or any requirement is unresolved. Otherwise use `satisfied`, including no requirements. Claims and orders never contribute to this aggregate.

An empty graph without modules yields the following full report.

```json
{"document":"valid","requirements":"satisfied","results":[]}
```

A rejected order and a verified acyclicity requirement can appear in one report. Results describe this input and run only. Do not trust a supplied report as a fresh validation.

## 9.3 Cost and safety

Apply [security precautions](../SECURITY.md) before allocating or resolving anything. Bound numeric exponent handling and nesting, disable external schema retrieval, and budget for repeated projections. With indexed vertices and adjacency lists, each standard graph predicate can be checked by a degree scan or traversal linear in the vertices and edges in scope. Order checking also reads the proposed list. This is a per-record bound. Repeated statements can multiply the cost. Implementations may share computations while preserving the required output order.
