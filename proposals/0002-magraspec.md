# MEP 0002 — Adopt MaGraSpec

**Status** Accepted for 0.1.0-draft.1

The formal title remains Mathematical Graph Specification. **MaGraSpec** combines the first syllables of **Ma**thematical **Gra**ph **Spec**ification. The original short name collides with existing software, including a [Python package and command](https://github.com/mr-illu-minati/mgs-cli/blob/main/pyproject.toml). Using one stem lets readers recognize the same project in documentation, files and tooling.

Use MaGraSpec in prose, MaGraSpec-JSON for the encoding and `magraspec` for machine-readable names, including the planned command and package. Keep the repository name and the MEP abbreviation. The [versioning rules](../spec/versioning.md) define the encoding change. The wire identifier remains `"0.1"` during this unreleased draft. Record the revision when reproducing earlier results.

## Converting an earlier draft

For a document from [the earlier draft](https://github.com/maximshilo/mathematical-graph-specification/tree/8e4f1aa8dd640714fec55742667558be86ea951b), work on a copy.

1. Confirm the source uses the earlier 0.1 rules. Check for duplicate fields and conflicting old and new names before rewriting. If a destination name already exists, stop and resolve the conflict first.
2. Rename the top-level `mgs` field to `magraspec`. Preserve the string value `"0.1"`.
3. In the top-level `modules` map rename `mgs:constraints`, `mgs:geometry` and `mgs:order` to `magraspec:constraints`, `magraspec:geometry` and `magraspec:order`. Investigate other entries in either reserved namespace individually. Preserve third-party payloads, user IDs and metadata. A global text substitution can change graph identity.
4. Save as `.magraspec`. Validate against the [new schema](../schemas/magraspec-0.1.schema.json), repeat graph checks and regenerate reports. Pointers to renamed fields change too, for example `/modules/magraspec:order/data/0`.

A graph with a vertex called `mgs` demonstrates why the rewrite must be scoped. See [literal names](../conformance/valid/literal-names.magraspec).

## Compatibility and tests

Accepting both spellings would leave unclear which field takes precedence. Treating an old optional module as an unknown extension could skip checks during partial conversion. The updated schema rejects both errors. The migration changes neither edge identity nor mathematical predicates. See the [conformance corpus](../conformance/README.md) for the regression cases.
