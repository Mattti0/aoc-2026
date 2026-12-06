"""Day 06 solution.

The puzzle input describes an undirected graph that happens to unfold into a
square grid.  For Part One the light in the middle of an odd-sized grid is the
unique node with the smallest eccentricity (greatest shortest-path distance to
any other node).  Part Two reconstructs grid coordinates from the topology,
then uses lights 1, 2, and 3 to choose the correct rotation, flip, and
translation.
"""

from collections import deque
from math import isqrt
from pathlib import Path


PART2_ANCHORS: dict[int, tuple[int, int]] = {
    1: (47, 30),
    2: (29, 59),
    3: (56, 35),
}
PART2_TARGET = 2026

# The eight rotations and reflections of a square grid, as (a, b, c, d) where
# x = a * row + b * column and y = c * row + d * column.
GRID_TRANSFORMS: tuple[tuple[int, int, int, int], ...] = (
    (1, 0, 0, 1),
    (1, 0, 0, -1),
    (-1, 0, 0, 1),
    (-1, 0, 0, -1),
    (0, 1, 1, 0),
    (0, 1, -1, 0),
    (0, -1, 1, 0),
    (0, -1, -1, 0),
)


def parse_input(raw: str) -> list[str]:
    """Convert raw puzzle input into the lines used by the solvers."""
    return raw.splitlines()


def parse_graph(lines: list[str]) -> dict[int, set[int]]:
    """Parse ``id-neighbor,neighbor`` lines into an undirected adjacency map.

    Nodes that only appear as neighbours are included.  Duplicate and reversed
    connections collapse into a single edge.
    """
    graph: dict[int, set[int]] = {}

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue
        if line.count("-") != 1:
            raise ValueError(f"invalid connection line: {raw_line!r}")

        left, right = line.split("-", 1)
        try:
            node = int(left)
            neighbors = [int(part) for part in right.split(",")]
        except ValueError as exc:
            raise ValueError(f"invalid connection line: {raw_line!r}") from exc

        graph.setdefault(node, set())
        for neighbor in neighbors:
            if neighbor == node:
                raise ValueError(f"self-loop in connection line: {raw_line!r}")
            graph[node].add(neighbor)
            graph.setdefault(neighbor, set()).add(node)

    if not graph:
        raise ValueError("graph has no nodes")
    return graph


def _eccentricities(graph: dict[int, set[int]]) -> dict[int, int]:
    """Return each node's greatest shortest-path distance in a connected graph."""
    node_count = len(graph)
    eccentricities: dict[int, int] = {}

    for start in graph:
        distances = {start: 0}
        queue = deque([start])
        while queue:
            current = queue.popleft()
            for neighbor in graph[current]:
                if neighbor not in distances:
                    distances[neighbor] = distances[current] + 1
                    queue.append(neighbor)

        if len(distances) != node_count:
            raise ValueError("graph is disconnected")
        eccentricities[start] = max(distances.values())

    return eccentricities


def find_middle_light(graph: dict[int, set[int]]) -> int:
    """Return the unique center node of an odd square grid graph."""
    if not graph:
        raise ValueError("graph has no nodes")

    side = isqrt(len(graph))
    if side * side != len(graph):
        raise ValueError("node count is not a perfect square")
    if side % 2 == 0:
        raise ValueError("an even-sized grid has no unique center")

    eccentricities = _eccentricities(graph)
    smallest = min(eccentricities.values())
    centers = [node for node, value in eccentricities.items() if value == smallest]
    if len(centers) != 1:
        raise ValueError("center is not unique")
    return centers[0]


def _distances_from(graph: dict[int, set[int]], start: int) -> dict[int, int]:
    """Return shortest-path distances from one node to every reachable node."""
    distances = {start: 0}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for neighbor in graph[current]:
            if neighbor not in distances:
                distances[neighbor] = distances[current] + 1
                queue.append(neighbor)
    return distances


def build_grid(graph: dict[int, set[int]]) -> dict[int, tuple[int, int]]:
    """Reconstruct relative grid coordinates from an unlabelled square grid.

    Pick a corner, then one of the two corners at distance ``side - 1``.  The
    distances from those two corners recover the row and column of every node.
    The embedding is returned in an arbitrary rotation/reflection.
    """
    if not graph:
        raise ValueError("graph has no nodes")

    side = isqrt(len(graph))
    if side * side != len(graph):
        raise ValueError("node count is not a perfect square")

    if side == 1:
        return {next(iter(graph)): (0, 0)}

    corners = [node for node, neighbors in graph.items() if len(neighbors) == 2]
    if not corners:
        raise ValueError("graph has no corner")
    corner = min(corners)

    from_corner = _distances_from(graph, corner)
    if len(from_corner) != len(graph):
        raise ValueError("graph is disconnected")

    adjacent_corners = [
        node
        for node, distance in from_corner.items()
        if distance == side - 1 and len(graph[node]) == 2
    ]
    if not adjacent_corners:
        raise ValueError("graph has no second corner")
    adjacent = min(adjacent_corners)
    from_adjacent = _distances_from(graph, adjacent)

    layout: dict[int, tuple[int, int]] = {}
    for node in graph:
        numerator = from_corner[node] - from_adjacent[node] + side - 1
        if numerator % 2:
            raise ValueError("graph is not a square grid")
        row = numerator // 2
        column = from_corner[node] - row
        if not (0 <= row < side and 0 <= column < side):
            raise ValueError("graph is not a square grid")
        layout[node] = (row, column)

    if len(set(layout.values())) != len(graph):
        raise ValueError("graph is not a square grid")
    by_position = {position: node for node, position in layout.items()}

    for node, neighbors in graph.items():
        row, column = layout[node]
        expected = {
            by_position[position]
            for position in (
                (row + 1, column),
                (row - 1, column),
                (row, column + 1),
                (row, column - 1),
            )
            if position in by_position
        }
        if neighbors != expected:
            raise ValueError("graph is not a square grid")

    return layout


def _apply_transform(
    transform: tuple[int, int, int, int], position: tuple[int, int]
) -> tuple[int, int]:
    """Apply one rotation or reflection to a relative coordinate."""
    a, b, c, d = transform
    row, column = position
    return (a * row + b * column, c * row + d * column)


def orient_grid(
    layout: dict[int, tuple[int, int]], anchors: dict[int, tuple[int, int]]
) -> dict[int, tuple[int, int]]:
    """Rotate, flip, and translate a relative layout to match anchored lights."""
    if len(anchors) < 3:
        raise ValueError("at least three anchor lights are required")
    if any(node not in layout for node in anchors):
        raise ValueError("an anchor light is not present in the grid")

    anchor = min(anchors)
    matches: list[tuple[tuple[int, int, int, int], int, int]] = []

    for transform in GRID_TRANSFORMS:
        transformed = _apply_transform(transform, layout[anchor])
        offset_x = anchors[anchor][0] - transformed[0]
        offset_y = anchors[anchor][1] - transformed[1]

        if all(
            (
                _apply_transform(transform, layout[node])[0] + offset_x,
                _apply_transform(transform, layout[node])[1] + offset_y,
            )
            == anchors[node]
            for node in anchors
        ):
            matches.append((transform, offset_x, offset_y))

    if len(matches) != 1:
        raise ValueError("anchors do not determine a unique orientation")

    transform, offset_x, offset_y = matches[0]
    placed: dict[int, tuple[int, int]] = {}
    for node, position in layout.items():
        x, y = _apply_transform(transform, position)
        placed[node] = (x + offset_x, y + offset_y)
    return placed


def solve_part1(data: list[str]) -> int | str:
    """Return the answer to part 1."""
    return find_middle_light(parse_graph(data))


def solve_part2(
    data: list[str],
    anchors: dict[int, tuple[int, int]] | None = None,
    target: int = PART2_TARGET,
) -> tuple[int, int]:
    """Return the final coordinates of the requested light in part 2."""
    layout = build_grid(parse_graph(data))
    placed = orient_grid(layout, PART2_ANCHORS if anchors is None else anchors)
    if target not in placed:
        raise ValueError(f"light {target} is not present in the grid")
    return placed[target]


def main() -> None:
    """Run both solvers against the personal puzzle input."""
    input_path = Path(__file__).with_name("input.txt")
    data = parse_input(input_path.read_text(encoding="utf-8"))

    print(f"Part 1: {solve_part1(data)}")
    x, y = solve_part2(data)
    print(f"Part 2: {x},{y}")


if __name__ == "__main__":
    main()
