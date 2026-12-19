<img src="docs/assets/logo.svg" alt="" width="96">

# MaGraSpec — Mathematical Graph Specification

[![Specification checks](https://github.com/maximshilo/mathematical-graph-specification/actions/workflows/specification-ci.yml/badge.svg?branch=main)](https://github.com/maximshilo/mathematical-graph-specification/actions/workflows/specification-ci.yml)
[![Python checks](https://github.com/maximshilo/mathematical-graph-specification/actions/workflows/python-ci.yml/badge.svg?branch=main)](https://github.com/maximshilo/mathematical-graph-specification/actions/workflows/python-ci.yml)
[![Specification release](https://img.shields.io/github/v/tag/maximshilo/mathematical-graph-specification?filter=spec%2F*&label=release)](https://github.com/maximshilo/mathematical-graph-specification/releases)
[![PyPI version](https://img.shields.io/pypi/v/magraspec?label=PyPI)](https://pypi.org/project/magraspec/)
[![Python 3.11 or newer](https://img.shields.io/badge/python-%E2%89%A53.11-blue)](implementations/python/README.md)
[![Licenses: CC BY 4.0, Apache 2.0 and CC0](https://img.shields.io/badge/license-CC%20BY%204.0%20%7C%20Apache%202.0%20%7C%20CC0-lightgrey)](LICENSE)

An open, extensible specification for the representation, exchange and validation of mathematical graph structures.

**0.1.0-draft.2 · Working draft for review** · [Read the specification](spec/README.md) · [Browse examples](examples/) · [MaGraSpec Schema](schemas/magraspec-0.1.schema.json)

Using an earlier `.mgs` file? Follow the [migration guide](proposals/0002-magraspec.md#converting-an-earlier-draft) before validating it.

Can a build run in the proposed order? Does every station have exactly two links? MaGraSpec lets a graph travel with the question, the proposed answer and evidence that another program can check. It is designed for researchers exchanging instances, developers building graph tools and teachers sharing small, inspectable examples.

## Start with a triangle

Save this MaGraSpec-JSON example as `triangle.magraspec`. Each pair is one undirected edge.

```json
{
  "magraspec": "0.1",
  "vertices": ["A", "B", "C"],
  "edges": [["A", "B"], ["B", "C"], ["C", "A"]]
}
```

Now require each vertex to have degree two. Merge the following object into the triangle at the top level, keeping the original three fields.

```json
{
  "modules": {
    "magraspec:constraints": {
      "version": "0.1", "required": true,
      "data": [{"kind": "require", "predicate": "regular", "degree": 2}]
    }
  }
}
```

The triangle meets the requirement. Delete the last edge and the document still describes a graph, but two vertices have degree one. A validator can report precisely which requirement failed. See the [complete square example](examples/mathematical/square.magraspec) and [expected reports](conformance/README.md).

## Review draft 2

The [review guide](docs/advanced-review.md) walks through the opt-in [Advanced profile](spec/modules/advanced.md), from multicast and temporal networks to embeddings, flow certificates and bounded generators. Use `--profile Advanced` with Python 0.1.0rc2 to validate these documents.

## Explore the draft

- [Mixed network](examples/networks/mixed.magraspec) illustrates parallel links, multiple relations and an edge shared by two relations.
- [Build order](examples/advanced/build.magraspec) supplies a certificate for directed acyclicity. [Walk through the results](docs/build-order.md) before and after reversing the order.
- [Validation](spec/validation.md) separates document validity, requirements and evidence. JSON Schema checks shape. Graph-aware checks resolve references and evaluate mathematics.
- [Design principles](docs/design-principles.md), [terminology](docs/terminology.md), [motivation](docs/motivation.md) and [related work](docs/related-work.md) explain the design.
- [Use cases](docs/use-cases.md), [feature catalogue](docs/feature-catalogue.md) and [roadmap](ROADMAP.md) distinguish draft capabilities from longer-term goals.

## Try the reference implementation

With Python 3.11 or newer, install the [release candidate](https://pypi.org/project/magraspec/0.1.0rc2/) and validate the triangle you saved above.

```sh
python -m pip install magraspec==0.1.0rc2
magraspec validate triangle.magraspec --report json
```

The [Python guide](https://github.com/maximshilo/mathematical-graph-specification/tree/main/implementations/python) covers the SDK, CLI, offline validation and [adapter limits](docs/interoperability.md). The [release guide](RELEASING.md) describes versioned archives for independent implementers.

This is an independent proposal. No stable release or compatibility guarantee exists. For review, start with [how to contribute](CONTRIBUTING.md) or [open an issue](https://github.com/maximshilo/mathematical-graph-specification/issues/new/choose) with a graph that exposes an ambiguity.

## Reuse

[CC BY 4.0](LICENSES/CC-BY-4.0.txt) covers prose and proposals, [Apache 2.0](LICENSES/Apache-2.0.txt) covers schemas, software and conformance materials, and [CC0 1.0](LICENSES/CC0-1.0.txt) covers example graph documents. See [LICENSE](LICENSE) for excerpts, attribution and exact boundaries.
