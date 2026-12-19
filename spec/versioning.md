# 6. Versions and profiles

This specification revision is **0.1.0-draft**. Files use the wire identifier `"0.1"`. These identifiers serve different purposes. The wire identifier selects a family of encodings. To reproduce work against this moving draft, record the repository revision alongside the file. Draft revisions can change interpretation without changing that identifier. No stable compatibility commitment exists.

MGS-JSON uses the filename suffix `.mgs`. A reader MUST select the encoding explicitly or by an agreed convention and check the version in the input. A suffix alone is insufficient. No content type is registered by this specification.

A version identifier consists of two nonnegative decimal integers separated by a dot, with ASCII digits and no leading zeros except the integer zero. Match versions exactly. A well-formed but different wire version is unsupported. A missing or malformed identifier is a schema error. For example, a 0.1 reader receiving 0.2 must not apply 0.1 defaults. A migration tool needs a mapping for both versions and must disclose any lost information. Simply changing the version string cannot establish equivalent meaning.

| Profile | Required interpretation |
| --- | --- |
| Core | Core, MGS-JSON, the entire 0.1 shape schema, module envelopes and reporting of unsupported capabilities |
| Standard | Core plus all three standard module versions below, including mathematical verification |

A Core processor MAY also name supported modules individually. A Standard processor may additionally support third-party modules. A conformance claim MUST identify the draft revision, role, profile, extra capabilities and limits. For reproducible comparisons the suite uses exact capability sets.

| Identifier | Version | Definition |
| --- | --- | --- |
| `mgs:constraints` | 0.1 | [Statements](modules/constraints.md) |
| `mgs:geometry` | 0.1 | [Coordinates](modules/geometry.md) |
| `mgs:order` | 0.1 | [Topological certificates](modules/order.md) |

Each can be optional or required. A different module version uses only the generic envelope and data rules, even when its identifier is known.
