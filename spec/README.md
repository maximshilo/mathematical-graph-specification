# MaGraSpec 0.1 — Mathematical Graph Specification

**Document revision 0.1.0-draft.2** · Independent working draft

The numbered reading order below defines the draft. The abstract model fixes the meaning of a graph independently of storage. An encoding maps input to that model. A profile states what an implementation understands.

1. [Abstract model](abstract-model.md) defines the objects and their domains.
2. [Core](core.md) defines identity, incidence, direction and relation scope.
3. [Attributes](attributes.md) defines data and numeric fidelity.
4. [Mathematical statements](semantics.md) separates claims, requirements and evidence.
5. [Extensions](extensions.md) defines capability boundaries.
6. [Versions and profiles](versioning.md) selects the applicable contract.
7. [MaGraSpec-JSON](encodings/json.md) maps JSON to the model.
8. [Constraints](modules/constraints.md), [geometry](modules/geometry.md) and [orders](modules/order.md) define the three standard modules.
9. [Validation](validation.md) defines checks, precedence and reports.
10. [Conformance](conformance.md) describes processor roles and tests.
11. [Advanced](modules/advanced.md) defines opt-in modules and their supplemental schema.

For implementation, keep the [document schema](../schemas/magraspec-0.1.schema.json), [report schema](../schemas/report-0.1.schema.json) and [conformance cases](../conformance/README.md) alongside these chapters.

The rules and definitions in these chapters are normative. MUST and MUST NOT state obligations and prohibitions. SHOULD indicates a recommendation that can be departed from with understood consequences. MAY permits a choice. Examples, rationale, proposals, background documents and test fixtures are informative. A conflict is a draft defect. Use the normative text for interpretation and report the smallest counterexample via [CONTRIBUTING](../CONTRIBUTING.md).
