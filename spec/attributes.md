# 3. Attributes and data

## 3.1 Values

A scalar is null, a Boolean, a string of Unicode scalar values (possibly empty), or a finite decimal number. Numbers are values of the form m × 10^n for integers m and n with absolute value **of the result** at most 9007199254740991. This bound allows exact interchange of whole numbers in common runtimes. It does not guarantee exact binary floating-point storage of fractions. Mathematical comparisons MUST use the exact value of the decimal token. For example, 1, 1.0 and 10e-1 are equal, both signs of zero are equal, and 0.10000000000000001 differs from 0.1. Implementations SHOULD retain decimal tokens or use exact decimal arithmetic and bound exponent processing before allocation.

**Value** comprises scalars, finite ordered lists of values and finite maps from strings to values. Maps have unique keys. Equality requires the same type and equal contents recursively, respecting list order and ignoring map order. Boolean true is distinct from 1. Missing is distinct from null. This domain also applies to metadata and opaque payloads. Implementations unable to preserve a value MUST report a limit or refuse a lossless operation.

## 3.2 Targets

Every target has a separate map of attributes with nonempty keys and scalar values. Omission means the empty map. There is no inheritance, type coercion or default value for an absent key. In particular, a zero cost differs from an unspecified cost. An edge attribute named `weight`, if present, MUST be numeric. Negative and zero weights are permitted. No unit, path algorithm or implicit weight of one is specified. Use attributes such as `latency` and `latencyUnit` by application agreement.

Metadata is a document-level map of arbitrary strings to Value. Neither metadata nor an attribute named `connected`, `directed` or `degree` can override incidence or assert a mathematical requirement. Modules may define additional checks but cannot change these data types.
