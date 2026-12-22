"""Day 09 solution.

Every trace tile connects in exactly two directions.  A damaged ``.`` tile can
be any of the six two-direction shapes.  Adjacent tiles share an edge, so the
edge is active for both or neither.

Part 1 uses arc consistency over the six possible shapes to deduce every tile
whose shape is forced.  Part 2 additionally requires all traces to form one
closed circuit: an edge that would close a smaller loop can never be part of
the final circuit, so it is removed and propagation repeats.
"""

from collections import deque
from pathlib import Path

DIRECTIONS = {
    "up": (-1, 0),
    "down": (1, 0),
    "left": (0, -1),
    "right": (0, 1),
}
OPPOSITE = {"up": "down", "down": "up", "left": "right", "right": "left"}

SHAPES = {
    "|": frozenset({"up", "down"}),
    "-": frozenset({"left", "right"}),
    "F": frozenset({"down", "right"}),
    "7": frozenset({"down", "left"}),
    "L": frozenset({"up", "right"}),
    "J": frozenset({"up", "left"}),
}
CHAR_BY_SHAPE = {shape: char for char, shape in SHAPES.items()}
ALL_SHAPES = set(SHAPES.values())

BASE_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def parse_input(raw: str) -> list[str]:
    """Convert raw puzzle input into grid rows."""
    return raw.splitlines()


def _neighbor(row: int, col: int, direction: str) -> tuple[int, int]:
    delta_row, delta_col = DIRECTIONS[direction]
    return row + delta_row, col + delta_col


def _build_domains(
    grid: list[str],
) -> tuple[set[tuple[int, int]], dict[tuple[int, int], set[frozenset[str]]]]:
    """Return the trace cells and their possible shapes before propagation."""
    if not grid:
        return set(), {}
    width = len(grid[0])
    if any(len(row) != width for row in grid):
        raise ValueError("Grid rows must all have the same length")

    height = len(grid)
    cells = {
        (row, col)
        for row in range(height)
        for col in range(width)
        if grid[row][col] != "#"
    }

    domains: dict[tuple[int, int], set[frozenset[str]]] = {}
    for cell in cells:
        char = grid[cell[0]][cell[1]]
        if char == ".":
            domains[cell] = set(ALL_SHAPES)
        elif char in SHAPES:
            domains[cell] = {SHAPES[char]}
        else:
            raise ValueError(f"Unknown tile: {char!r}")

    # A direction pointing outside the board or into an obstruction is never
    # connected.
    for (row, col), domain in domains.items():
        for direction in DIRECTIONS:
            neighbor_row, neighbor_col = _neighbor(row, col, direction)
            blocked = (
                not (0 <= neighbor_row < height and 0 <= neighbor_col < width)
                or grid[neighbor_row][neighbor_col] == "#"
            )
            if blocked:
                domain -= {shape for shape in domain if direction in shape}

    return cells, domains


def _arc_consistency(
    cells: set[tuple[int, int]],
    domains: dict[tuple[int, int], set[frozenset[str]]],
) -> None:
    """Remove shapes that cannot share an edge with any neighbor shape."""
    queue = deque(
        (cell, direction)
        for cell in cells
        for direction in DIRECTIONS
        if _neighbor(cell[0], cell[1], direction) in cells
    )

    while queue:
        cell, direction = queue.popleft()
        neighbor = _neighbor(cell[0], cell[1], direction)
        opposite = OPPOSITE[direction]
        current = domains[cell]
        kept = {
            shape
            for shape in current
            if any(
                (direction in shape) == (opposite in other)
                for other in domains[neighbor]
            )
        }
        if kept == current:
            continue
        if not kept:
            raise ValueError("No consistent repair exists")
        domains[cell] = kept
        for direction_to_neighbor in DIRECTIONS:
            back = _neighbor(cell[0], cell[1], direction_to_neighbor)
            if back in cells:
                queue.append((back, OPPOSITE[direction_to_neighbor]))

    if any(not domain for domain in domains.values()):
        raise ValueError("No consistent repair exists")


def _edge_status(
    cells: set[tuple[int, int]],
    domains: dict[tuple[int, int], set[frozenset[str]]],
) -> tuple[set[frozenset[tuple[int, int]]], set[frozenset[tuple[int, int]]]]:
    """Return ``(forced_active, undecided)`` edges."""
    forced_active: set[frozenset[tuple[int, int]]] = set()
    undecided: set[frozenset[tuple[int, int]]] = set()

    for cell in cells:
        for direction in DIRECTIONS:
            neighbor = _neighbor(cell[0], cell[1], direction)
            if neighbor not in cells:
                continue
            edge = frozenset((cell, neighbor))
            if edge in forced_active or edge in undecided:
                continue
            active_in_all = all(direction in shape for shape in domains[cell])
            active_in_some = any(direction in shape for shape in domains[cell])
            if active_in_all:
                forced_active.add(edge)
            elif active_in_some:
                undecided.add(edge)

    return forced_active, undecided


def _render(
    grid: list[str],
    domains: dict[tuple[int, int], set[frozenset[str]]],
) -> list[str]:
    """Render known shapes and keep still-ambiguous traces as ``.``."""
    result = []
    for row, line in enumerate(grid):
        rendered = []
        for col, char in enumerate(line):
            if char == "#":
                rendered.append("#")
                continue
            domain = domains[(row, col)]
            if len(domain) == 1:
                rendered.append(CHAR_BY_SHAPE[next(iter(domain))])
            else:
                rendered.append(".")
        result.append("".join(rendered))
    return result


def deduce_grid(grid: list[str]) -> list[str]:
    """Return the grid with every forced damaged trace replaced by its shape."""
    cells, domains = _build_domains(grid)
    _arc_consistency(cells, domains)
    return _render(grid, domains)


def _exclude_edge(
    domains: dict[tuple[int, int], set[frozenset[str]]],
    first: tuple[int, int],
    second: tuple[int, int],
) -> bool:
    """Remove an edge from both endpoints' domains; return whether it changed."""
    direction = next(
        direction
        for direction in DIRECTIONS
        if _neighbor(first[0], first[1], direction) == second
    )
    changed = False
    for cell, toward_other in ((first, direction), (second, OPPOSITE[direction])):
        removed = {shape for shape in domains[cell] if toward_other in shape}
        if removed:
            domains[cell] -= removed
            changed = True
            if not domains[cell]:
                raise ValueError("No consistent repair exists")
    return changed


def complete_loop(grid: list[str]) -> list[str]:
    """Complete every damaged trace so that all traces form one closed loop."""
    cells, domains = _build_domains(grid)
    total_cells = len(cells)

    while True:
        _arc_consistency(cells, domains)
        forced_active, undecided = _edge_status(cells, domains)

        parent = {cell: cell for cell in cells}

        def find(cell: tuple[int, int]) -> tuple[int, int]:
            while parent[cell] != cell:
                parent[cell] = parent[parent[cell]]
                cell = parent[cell]
            return cell

        def union(first: tuple[int, int], second: tuple[int, int]) -> None:
            first_root = find(first)
            second_root = find(second)
            if first_root != second_root:
                parent[second_root] = first_root

        for first, second in forced_active:
            union(first, second)

        component_size: dict[tuple[int, int], int] = {}
        component_degree: dict[tuple[int, int], int] = {}
        for cell in cells:
            root = find(cell)
            component_size[root] = component_size.get(root, 0) + 1
            component_degree[root] = component_degree.get(root, 0) + sum(
                1
                for direction in DIRECTIONS
                if frozenset((cell, _neighbor(cell[0], cell[1], direction)))
                in forced_active
            )

        for root, size in component_size.items():
            if size < total_cells and component_degree[root] == 2 * size:
                raise ValueError("Traces already form a smaller closed loop")

        changed = False
        for edge in undecided:
            first, second = tuple(edge)
            root = find(first)
            if root != find(second) or component_size[root] == total_cells:
                continue
            # Selecting this edge would close a smaller loop that could never
            # join the rest of the board.
            changed |= _exclude_edge(domains, first, second)

        if not changed:
            break

    if any(len(domain) > 1 for domain in domains.values()):
        raise ValueError("Could not determine a unique repair")

    result = _render(grid, domains)
    _validate_single_loop(result)
    return result


def _validate_single_loop(grid: list[str]) -> None:
    """Raise ``ValueError`` unless the traces form exactly one closed loop."""
    cells = {
        (row, col)
        for row, line in enumerate(grid)
        for col, char in enumerate(line)
        if char != "#"
    }
    neighbors = {cell: [] for cell in cells}

    for row, col in cells:
        char = grid[row][col]
        if char not in SHAPES:
            raise ValueError(f"Incomplete trace at {(row, col)}")
        for direction in SHAPES[char]:
            neighbor = _neighbor(row, col, direction)
            if neighbor not in cells:
                raise ValueError(f"Dangling trace at {(row, col)}")
            neighbor_char = grid[neighbor[0]][neighbor[1]]
            if neighbor_char not in SHAPES or OPPOSITE[direction] not in SHAPES[neighbor_char]:
                raise ValueError(f"Unmatched trace between {(row, col)} and {neighbor}")
            neighbors[(row, col)].append(neighbor)

    if not cells:
        return

    start = next(iter(cells))
    seen = {start}
    stack = [start]
    while stack:
        cell = stack.pop()
        for neighbor in neighbors[cell]:
            if neighbor not in seen:
                seen.add(neighbor)
                stack.append(neighbor)
    if seen != cells:
        raise ValueError("Traces do not form a single connected loop")


def print_time(grid: list[str]) -> int:
    """Return the total print time of all known traces on the grid."""
    total = 0
    for row, line in enumerate(grid):
        for col, char in enumerate(line):
            base = BASE_TIME.get(char)
            if base is not None:
                total += base * (1 + row + 1000 * col)
    return total


def solve_part1(data: list[str]) -> int | str:
    """Return the answer to part 1."""
    return print_time(deduce_grid(data))


def solve_part2(data: list[str]) -> int | str:
    """Return the answer to part 2."""
    return print_time(complete_loop(data))


def main() -> None:
    """Run both solvers against the personal puzzle input."""
    input_path = Path(__file__).with_name("input.txt")
    data = parse_input(input_path.read_text(encoding="utf-8"))

    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
