# A good graph with a bad build order

Open [build.magraspec](../examples/advanced/build.magraspec). The three tasks are `compile`, `test` and `lint`. The only arc runs from `compile` to `test`. The graph must be acyclic. The producer suggests running `compile`, `lint`, then `test`.

There are two checks. The graph has no directed cycle, so the requirement holds. The proposed order contains each task exactly once and places the tail before the head, so the certificate also passes.

## Reverse just the order

Change the list under `magraspec:order` to `["test", "lint", "compile"]`. A Standard validator in full mode returns this report.

```json
{
  "document": "valid",
  "requirements": "satisfied",
  "results": [
    {
      "path": "/modules/magraspec:constraints/data/0",
      "code": "require",
      "status": "verified"
    },
    {
      "path": "/modules/magraspec:order/data/0",
      "code": "order",
      "status": "refuted"
    }
  ]
}
```

The producer should repair the schedule. There is no reason to change the dependency graph. An application that needs an executable schedule must check the order result as well as the requirements aggregate.

## Change one more thing

| Edit to the original file | What the receiver learns |
| --- | --- |
| Omit `lint` from the order | The witness fails because even isolated tasks must appear. |
| Replace `lint` in the order with undeclared `format` | Reference resolution fails at `/modules/magraspec:order/data/0/order/1`. No mathematical checks run. |
| Add the arc from `test` back to `compile` | Both the requirement and the witness fail. No topological order exists. |

Compare the [order rules](../spec/modules/order.md) and the [conformance cases](../conformance/README.md).
