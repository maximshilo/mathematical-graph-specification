# 8.2 Coordinates

The `magraspec:geometry` 0.1 payload is an object with exactly two required fields.

- `dimension` is the integer 2 or 3.
- `positions` is a map from vertex Id to an array of exactly that many numeric coordinates, in x, y and optionally z order.

The position map may be empty or partial. Each key MUST resolve to a vertex. Coordinates are Cartesian in one shared frame with unspecified units. Different vertices may occupy the same point. An absent position remains unknown. There is no implied origin for omitted vertices, edge routing, orientation of the display or guarantee of a crossing-free drawing.

A drawing with crossings cannot refute planarity. Coordinates alone do not specify a combinatorial embedding. Coordinate validity contributes to document validity and generates no mathematical result.
