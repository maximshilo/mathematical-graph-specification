# MEP 0006 — Multilayer views

**Status** Accepted for 0.1.0-draft.2

Relation membership can mark edges but cannot identify a physical hub across stops. Collapsing the stops would turn a transfer into a loop. Occurrence indexing and link checks require linear time and space in the view. The false-transfer case links distinct hubs. Keeping the projection partial permits physical and logical interpretations without copying core edges.

See [section 11.4](../spec/modules/advanced.md) and the [corpus](../conformance/manifest.json). Older readers retain optional payloads as opaque data and flag required ones as unsupported.
