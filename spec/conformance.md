# 10. Conformance

## 10.1 Roles

State a role and [profile](versioning.md) for each claim. A program may have multiple roles.

- A **reader** MUST enforce stages 1–6 of [validation](validation.md), preserve distinctions in the abstract model and expose required and optional capability gaps. It may expose partial data on failure only with explicit failure status.
- A **writer** MUST generate syntactically, structurally and semantically well-formed input for the declared profile. This includes applicability and references. It MAY write unmet requirements, false claims and failed certificates. A writer preserving an unsupported module must describe its output as only partially checked.
- A **validator** MUST satisfy the reader contract, implement both modes, perform all supported checks when requested within declared limits and produce the specified reports. A schema checker alone does not implement this role.
- A **lossless round-trip processor** MUST satisfy both reader and writer requirements and preserve document equivalence for every accepted input on which it claims success. It MUST identify unsupported required modules even if it can preserve their bytes.

A processor MAY implement additional application checks. Keep those results separate from the standard report. A stricter application policy cannot change the meaning of `document` or `requirements`.

## 10.2 Test procedure

Use the [corpus](../conformance/README.md) for the exact revision under test. Run each case matching the claimed role, mode and capability set with sufficient resources. In the suite, Core has no modules and Standard has precisely the three original 0.1 modules. Advanced additionally implements chapter 11. Disable additional capabilities or state deviations. Extensions must be tested separately against their own definitions.

1. Start from original bytes. Compare syntax, version selection, schema outcome and applicable reference checks. Reader tests can ignore evaluation results but must observe document status and unsupported capabilities.
2. For validators, compare the entire report by [data equality](attributes.md). Result array order and exact pointer escaping matter.
3. For writers, parse generated output with an independent reader and compare with the intended model. For round trips, include graph equality, metadata, payloads, version and capability flags. Use the supplementary equivalence and preservation checks in the corpus.
4. Publish or retain a test record with revision, role, profile, mode, limits, cases executed, deviations and minimal failing inputs. Resource-limited runs cannot be counted as successful matches for completed checks.

The rules govern all inputs. Passing the finite corpus alone cannot establish conformance. Operational failures, unknown future extensions and safety limits require separate controlled tests.
