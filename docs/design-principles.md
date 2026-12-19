# Design principles

1. **Start small.** A pair of endpoints suffices for an ordinary edge. A separate vertex set preserves isolates. Add IDs only where a persistent name helps.
2. **Specify meaning before encoding.** Two different serializations can represent the same labeled graph. A byte comparison cannot settle graph equality.
3. **Make composition explicit.** Select a named relation before counting edges. A link shared across views remains one object.
4. **Separate questions.** A malformed document, an unmet requirement and a failed witness call for different repairs. A limited verifier must expose the checks it could not run.
5. **Protect interchange.** Unknown optional data can survive a round trip. A required capability cannot disappear silently. A file cannot install code into its reader.
6. **Measure costs.** Compare size, compressed size, parsing time and peak memory on equivalent inputs before choosing another encoding. Include the cost of retaining identities and metadata.
7. **Test interpretation.** Pair every new rule with the smallest example that exercises it and a nearby counterexample. Publish expected results independently of a library.
