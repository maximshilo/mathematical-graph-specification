# MEP 0010 — Experimental record encodings

**Status** In review as experiments only. Keep MaGraSpec-JSON as the sole normative encoding for draft 2.

The [prototype](../implementations/python/src/magraspec/experimental.py) tests short manual input and incremental record access. Use explicit format selection. Both encodings map to wire 0.1 with empty vertices and edges initially and the normal undirected default. Put direction overrides on edges. Omit absent optional fields. Each input must end immediately after a terminator. Truncation is an error even after a complete edge. Vertex and edge records append to the corresponding array. Use each singleton tag at most once.

## MaGraSpec-Text

UTF-8, LF endings, no comments or blank lines. SP denotes one ASCII space. JSON means exactly one JSON value on that line, subject to the same scalar, duplicate-key and number rules. Use V or E to escape arbitrary identifiers, including spaces and Unicode.

```ebnf
document = "!0.1" LF { record LF } "." LF ;
record   = "v" SP token | "e" SP token SP token | tag SP JSON ;
token    = ( letter | digit | "." | "-" | "_" )+ ;
tag      = "V" | "E" | "r" | "a" | "m" | "x" ;
```

Letters and digits here are ASCII. A v token is a string ID, even if numeric. An e record is an anonymous undirected pair. V and E carry a single vertex or edge declaration. The singleton tags r, a, m and x supply the entire relations array, graph attributes, metadata and module map respectively. The following one-link graph also serves as an interoperability vector.

```text
!0.1
v A
v B
e A B
.
```

## MaGraSpec-Binary

The header is hex `4d 47 42 01`. A record starts with a one-byte ASCII tag. Each uppercase or singleton tag from the grammar takes a four-byte unsigned big-endian length followed by exactly that many UTF-8 JSON bytes. Instead of lowercase v and e, use V for vertices and either E or p for edges. A p record contains two unsigned big-endian 32-bit zero-based indices of previously declared vertices and denotes an anonymous undirected pair. A single ASCII period terminates the stream. Unknown tags, forward indices and repeated singleton fields fail. Equivalent bytes for the text above follow.

```text
4d474201 5600000003224122 5600000003224222 700000000000000001 2e
```

Both parsers bound bytes, nesting and item count. The binary reader checks framing lengths before reading bodies. Limit expanded data too, since repeating a short index can expand to many long names. The incremental iterator exposes provisional records and retains vertex names. Complete validation requires the final document and can still reject earlier references. The writer validates and normalizes a whole document before emitting chunks. No reader should silently fall back between encodings.

## Evidence

Run `python implementations/python/benchmarks/records.py` after installing the development checkout. [Tests](../implementations/python/tests/test_encodings.py) check all public examples against normalized JSON and their complete validation reports, the fixed vectors, malformed framing, precise decimals and early reads. The workloads are a triangle named A, B, C, a cycle on 1,000 vertices, a complete graph on 50 (decimal labels from zero) and the [communication trace](../examples/advanced/trace.magraspec).

Windows, CPython 3.12.0. Bytes are compact writer output and gzip level 9. Documents/s is reciprocal median wall time over five warm in-memory reads with structural checks. Peak is a separate read under tracemalloc excluding the input and native allocations. First counts bytes consumed through the first provisional record. The current JSON reader takes the whole document. These are observations for these implementations, with no performance threshold.

| Data | Encoding | Bytes | Gzip | Documents/s | Peak KiB | First bytes |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Triangle | JSON | 84 | 80 | 2246 | 11 | 84 |
| | Text | 37 | 46 | 1754 | 11 | 9 |
| | Binary | 56 | 51 | 1933 | 12 | 12 |
| Cycle | JSON | 19712 | 5834 | 7.93 | 933 | 19712 |
| | Text | 15677 | 5558 | 7.30 | 1183 | 9 |
| | Binary | 18895 | 6915 | 6.42 | 1164 | 12 |
| Complete | JSON | 14492 | 2942 | 10.30 | 784 | 14492 |
| | Text | 9557 | 2657 | 7.52 | 998 | 9 |
| | Binary | 11470 | 2701 | 6.77 | 951 | 12 |
| Trace | JSON | 900 | 360 | 114.69 | 265 | 900 |
| | Text | 861 | 356 | 102.20 | 269 | 9 |
| | Binary | 873 | 370 | 102.15 | 273 | 12 |

For manual entry the eight-line triangle takes 37 ASCII characters including line breaks versus 84 for compact JSON. Counting characters measures typing volume only. Both prototypes still require JSON for module payloads, and binary requires tools. The record readers pay for reconstruction before invoking the JSON reader. Binary on the cycle even exceeds JSON after compression. Defer standardization pending larger workloads, independent implementations and direct incremental validation.
