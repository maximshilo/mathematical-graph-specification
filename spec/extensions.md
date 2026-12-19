# 5. Extensions

## 5.1 Module contract

X is a map from a namespaced module identifier to a record (version, required, data). The version is an exact string. Only one record per identifier is permitted. The identifier is a namespace, a colon and a local name. Each component begins with a lowercase ASCII letter followed by zero or more lowercase ASCII letters, digits, dots or hyphens. The namespace `magraspec` is reserved for this specification. Authors SHOULD use a reversed domain they control for third-party namespaces. Names are opaque, never network locators.

A module specification defines the payload domain, target scopes, additional validity rules, claims, requirements, evidence and any dependencies. Dependencies MUST be declared in the module specification by exact identifier and version and present in the document. The supported dependency graph MUST be acyclic. A required module cannot depend on an optional one. An implementation MUST NOT infer compatible alternatives from similar version strings. The initial standard modules have no dependencies.

A module can add conditions about the core. It MUST NOT redefine identity, change incidence, silently override another module or invalidate a core-only interpretation of the same graph. Conflicting requirements are evaluated independently. Modules whose rules require overriding core semantics are incompatible and cannot be advertised as supported.

For 0.1, a third-party module claiming compatibility with the standard report MUST define its mapping to the existing result codes, paths, order and aggregation rules. Additional diagnostics belong outside that report. If its rules cannot be expressed within this contract, a validator MUST treat it as unsupported in the standard profile.

## 5.2 Capability and preservation

A processor supports a module version only if it understands its payload and validation rules. For an unsupported or unrecognized version it MUST preserve the envelope and data as opaque values on a lossless round trip. Skipping an optional module permits use of the supported subset. Missing support for a required module prevents declaring full document validity. Neither case licenses an inference about unexamined requirements. Known malformed payloads remain errors as specified by the encoding.

A read-only consumer MAY expose just the supported view with explicit notice of omissions. A writer claiming lossless interchange MUST preserve unknown values. It MUST refuse an edit that could break opaque references unless it can establish preservation. A deliberately lossy export MUST identify omissions and MUST NOT claim a lossless result.

For example, a core reader may preserve an unknown coordinate payload while reformatting JSON. It cannot safely rename a vertex when that payload may refer to the old name. Implementations MUST use locally configured capabilities. Input MUST NOT trigger network resolution, plugin installation or execution of supplied code.
