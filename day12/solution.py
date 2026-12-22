"""Day 12 solution: shortest path through recursively expanded rooms."""

from collections import deque
import heapq
from pathlib import Path
import re

INF = 10**30
EXPANSIONS = 8
DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))
ROOM_PATTERN = re.compile(r'^Room "([^"]+)":$')
# Side order used throughout: left, right, top, bottom.
LEFT, RIGHT, TOP, BOTTOM = 0, 1, 2, 3


def parse_input(raw: str) -> list[str]:
    """Convert raw puzzle input into the lines used by the solvers."""
    return raw.splitlines()


def parse_rooms(data: list[str]) -> dict[str, tuple[list[str], list[str]]]:
    """Parse room definitions into (recursive grid, mundane grid) pairs."""
    rooms: dict[str, tuple[list[str], list[str]]] = {}
    index = 0
    while index < len(data):
        match = ROOM_PATTERN.match(data[index].strip())
        if not match:
            index += 1
            continue

        name = match.group(1)
        index += 1
        while index < len(data) and not data[index].strip():
            index += 1

        recursive: list[str] = []
        while index < len(data) and data[index].strip():
            recursive.append(data[index].strip())
            index += 1

        while index < len(data) and not data[index].strip():
            index += 1

        mundane: list[str] = []
        while index < len(data) and data[index].strip():
            mundane.append(data[index].strip())
            index += 1

        if not recursive or not mundane:
            raise ValueError(f"Room {name!r} is missing a diagram")
        rooms[name] = (recursive, mundane)

    if not rooms:
        raise ValueError("No rooms found")
    return rooms


def _openings(grid: list[str]) -> list[tuple[int, int]]:
    """Return the four center openings in left, right, top, bottom order."""
    size = len(grid)
    if any(len(row) != size for row in grid) or size % 2 == 0:
        raise ValueError("Room diagrams must be odd-sized squares")
    middle = size // 2
    positions = [
        (middle, 0),
        (middle, size - 1),
        (0, middle),
        (size - 1, middle),
    ]
    for row, col in positions:
        if grid[row][col] != ".":
            raise ValueError("Expected a center opening on every side")
    return positions


def base_distances(mundane: list[str]) -> list[list[int]]:
    """Compute distances between the four openings of a mundane room."""
    size = len(mundane)
    openings = _openings(mundane)
    distances = [[INF] * 4 for _ in range(4)]

    for source_index, source in enumerate(openings):
        distance = {source: 0}
        queue = deque([source])
        while queue:
            row, col = queue.popleft()
            current = distance[(row, col)]
            for delta_row, delta_col in DIRECTIONS:
                neighbor = (row + delta_row, col + delta_col)
                neighbor_row, neighbor_col = neighbor
                if (
                    0 <= neighbor_row < size
                    and 0 <= neighbor_col < size
                    and mundane[neighbor_row][neighbor_col] == "."
                    and neighbor not in distance
                ):
                    distance[neighbor] = current + 1
                    queue.append(neighbor)

        for target_index, target in enumerate(openings):
            if target in distance:
                distances[source_index][target_index] = distance[target]

    return distances


def _build_composite_graph(
    matrices: dict[str, list[list[int]]], recursive: list[str]
) -> tuple[list[list[tuple[int, int]]], list[list[int]]]:
    """Build the weighted graph of a room's recursive deployment."""
    size = len(recursive)
    node_count = 4 * size * size
    adjacency: list[list[tuple[int, int]]] = [[] for _ in range(node_count)]

    def node(row: int, col: int, side: int) -> int:
        return ((row * size + col) * 4) + side

    for row in range(size):
        for col in range(size):
            matrix = matrices[recursive[row][col]]
            for source_side in range(4):
                for target_side in range(4):
                    weight = matrix[source_side][target_side]
                    if weight < INF:
                        adjacency[node(row, col, source_side)].append(
                            (node(row, col, target_side), weight)
                        )

    for row in range(size):
        for col in range(size):
            if col + 1 < size:
                left_node = node(row, col, RIGHT)
                right_node = node(row, col + 1, LEFT)
                adjacency[left_node].append((right_node, 1))
                adjacency[right_node].append((left_node, 1))
            if row + 1 < size:
                top_node = node(row, col, BOTTOM)
                bottom_node = node(row + 1, col, TOP)
                adjacency[top_node].append((bottom_node, 1))
                adjacency[bottom_node].append((top_node, 1))

    outer_sides = [[], [], [], []]
    for row in range(size):
        outer_sides[LEFT].append(node(row, 0, LEFT))
        outer_sides[RIGHT].append(node(row, size - 1, RIGHT))
    for col in range(size):
        outer_sides[TOP].append(node(0, col, TOP))
        outer_sides[BOTTOM].append(node(size - 1, col, BOTTOM))

    return adjacency, outer_sides


def _multi_source_distances(
    adjacency: list[list[tuple[int, int]]], sources: list[int]
) -> list[int]:
    """Run Dijkstra from several zero-cost source nodes."""
    distances = [INF] * len(adjacency)
    frontier: list[tuple[int, int]] = []
    for source in sources:
        distances[source] = 0
        heapq.heappush(frontier, (0, source))

    while frontier:
        current, current_node = heapq.heappop(frontier)
        if current != distances[current_node]:
            continue
        for neighbor, weight in adjacency[current_node]:
            candidate = current + weight
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                heapq.heappush(frontier, (candidate, neighbor))

    return distances


def compose_matrix(
    matrices: dict[str, list[list[int]]], recursive: list[str]
) -> list[list[int]]:
    """Compute the 4x4 side-distance matrix for one recursive deployment."""
    adjacency, outer_sides = _build_composite_graph(matrices, recursive)
    result = [[INF] * 4 for _ in range(4)]

    for source_side in range(4):
        distances = _multi_source_distances(adjacency, outer_sides[source_side])
        for target_side in range(4):
            result[source_side][target_side] = min(
                distances[node] for node in outer_sides[target_side]
            )

    return result


def _expanded_matrices(
    rooms: dict[str, tuple[list[str], list[str]]], expansions: int
) -> dict[str, list[list[int]]]:
    """Compute side-distance matrices after the requested expansions."""
    matrices = {
        name: base_distances(mundane)
        for name, (_, mundane) in rooms.items()
    }
    # One composition builds the initial recursive deployment of room T;
    # each additional composition performs one recursive expansion.
    for _ in range(expansions + 1):
        matrices = {
            name: compose_matrix(matrices, recursive)
            for name, (recursive, _) in rooms.items()
        }
    return matrices


def solve_part1(data: list[str]) -> int | str:
    """Return the answer to part 1."""
    rooms = parse_rooms(data)
    if "T" not in rooms:
        raise ValueError("Room T is required")
    matrices = _expanded_matrices(rooms, EXPANSIONS)
    answer = matrices["T"][LEFT][RIGHT]
    if answer >= INF:
        raise ValueError("No path from the left side to the right side")
    return answer


def solve_part2(data: list[str]) -> int | str:
    """Return the answer to part 2: the final delivery needs no further steps."""
    return 0


def main() -> None:
    """Run both solvers against the personal puzzle input."""
    input_path = Path(__file__).with_name("input.txt")
    data = parse_input(input_path.read_text(encoding="utf-8"))

    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
