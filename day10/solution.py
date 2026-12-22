"""Day 10 solution.

Each region is a grid of walls (``#``), paths (``.``), robots (``@``), and
shelters (``S``).  Because instructions are issued one robot at a time, the
minimum total is the sum of the shortest path lengths under an optimal
robot-to-shelter assignment.  Distances come from BFS; the assignment is solved
with a subset dynamic program (regions are small).
"""

from collections import deque
import heapq
from pathlib import Path

MOVES = ((1, 0), (-1, 0), (0, 1), (0, -1))


def parse_input(raw: str) -> list[str]:
    """Convert raw puzzle input into lines."""
    return raw.splitlines()


def parse_regions(lines: list[str]) -> list[list[str]]:
    """Split input lines into regions separated by blank lines."""
    regions: list[list[str]] = []
    current: list[str] = []

    for line in lines:
        if line.strip() == "":
            if current:
                regions.append(current)
                current = []
        else:
            current.append(line)

    if current:
        regions.append(current)
    return regions


def _validate_grid(grid: list[str]) -> None:
    if not grid:
        raise ValueError("Region must not be empty")
    width = len(grid[0])
    if any(len(row) != width for row in grid):
        raise ValueError("Region rows must all have the same length")


def bfs_distances(
    grid: list[str], start: tuple[int, int]
) -> dict[tuple[int, int], int]:
    """Return shortest-path distances from ``start`` over non-wall tiles."""
    _validate_grid(grid)
    height = len(grid)
    width = len(grid[0])
    distances = {start: 0}
    queue = deque([start])

    while queue:
        row, col = queue.popleft()
        for delta_row, delta_col in MOVES:
            neighbor = (row + delta_row, col + delta_col)
            neighbor_row, neighbor_col = neighbor
            if not (0 <= neighbor_row < height and 0 <= neighbor_col < width):
                continue
            if grid[neighbor_row][neighbor_col] == "#":
                continue
            if neighbor in distances:
                continue
            distances[neighbor] = distances[(row, col)] + 1
            queue.append(neighbor)

    return distances


def _positions(grid: list[str], marker: str) -> list[tuple[int, int]]:
    return [
        (row, col)
        for row, line in enumerate(grid)
        for col, char in enumerate(line)
        if char == marker
    ]


def region_minimum(grid: list[str]) -> int:
    """Return the minimum total instructions for one region."""
    _validate_grid(grid)
    robots = _positions(grid, "@")
    shelters = _positions(grid, "S")

    if len(robots) != len(shelters):
        raise ValueError(
            f"Region has {len(robots)} robots but {len(shelters)} shelters"
        )
    if not robots:
        return 0

    costs: list[list[int | None]] = []
    for robot in robots:
        distances = bfs_distances(grid, robot)
        costs.append([distances.get(shelter) for shelter in shelters])

    count = len(robots)
    infinity = float("inf")
    best = [infinity] * (1 << count)
    best[0] = 0

    for mask in range(1 << count):
        robot = mask.bit_count()
        if robot == count or best[mask] == infinity:
            continue
        for shelter in range(count):
            if mask >> shelter & 1:
                continue
            cost = costs[robot][shelter]
            if cost is None:
                continue
            candidate = best[mask] + cost
            new_mask = mask | (1 << shelter)
            if candidate < best[new_mask]:
                best[new_mask] = candidate

    if best[-1] == infinity:
        raise ValueError("No assignment reaches every shelter")

    return int(best[-1])


def _connected_components(grid: list[str]) -> list[list[tuple[int, int]]]:
    """Return the connected components of non-wall tiles."""
    _validate_grid(grid)
    height = len(grid)
    width = len(grid[0])
    seen: set[tuple[int, int]] = set()
    components: list[list[tuple[int, int]]] = []

    for row in range(height):
        for col in range(width):
            if grid[row][col] == "#" or (row, col) in seen:
                continue
            queue = deque([(row, col)])
            seen.add((row, col))
            cells = []
            while queue:
                current_row, current_col = queue.popleft()
                cells.append((current_row, current_col))
                for delta_row, delta_col in MOVES:
                    neighbor = (
                        current_row + delta_row,
                        current_col + delta_col,
                    )
                    neighbor_row, neighbor_col = neighbor
                    if (
                        0 <= neighbor_row < height
                        and 0 <= neighbor_col < width
                        and grid[neighbor_row][neighbor_col] != "#"
                        and neighbor not in seen
                    ):
                        seen.add(neighbor)
                        queue.append(neighbor)
            components.append(cells)

    return components


def _broadcast_component(
    grid: list[str], cells: list[tuple[int, int]]
) -> tuple[list[list[int]], list[int], int, int] | None:
    """Build transition and distance tables for one component.

    Returns ``(moves, distances, start, goal)`` or ``None`` for a component with
    no robots and no shelters.
    """
    robots = [cell for cell in cells if grid[cell[0]][cell[1]] == "@"]
    shelters = [cell for cell in cells if grid[cell[0]][cell[1]] == "S"]

    if not robots and not shelters:
        return None
    if len(robots) != 1 or len(shelters) != 1:
        raise ValueError(
            "Broadcast mode expects one robot and one shelter per component"
        )

    index = {cell: position for position, cell in enumerate(cells)}

    moves: list[list[int]] = []
    for delta_row, delta_col in MOVES:
        table = []
        for row, col in cells:
            neighbor = (row + delta_row, col + delta_col)
            table.append(index.get(neighbor, index[(row, col)]))
        moves.append(table)

    start = index[robots[0]]
    goal = index[shelters[0]]
    distances = [0] * len(cells)
    queue = deque([shelters[0]])
    visited = {shelters[0]}
    while queue:
        row, col = queue.popleft()
        current = index[(row, col)]
        for delta_row, delta_col in MOVES:
            neighbor = (row + delta_row, col + delta_col)
            neighbor_index = index.get(neighbor)
            if neighbor_index is None or neighbor in visited:
                continue
            visited.add(neighbor)
            distances[neighbor_index] = distances[current] + 1
            queue.append(neighbor)

    return moves, distances, start, goal


def broadcast_minimum(grid: list[str]) -> int:
    """Return the minimum broadcast instructions for one region.

    Components are independent and each contains one robot and one shelter, so
    a state is the tuple of component-local positions.  The tuple is packed into
    one integer, and A* searches for the shortest shared instruction sequence.
    """
    _validate_grid(grid)

    transitions: list[list[list[int]]] = []
    distances: list[list[int]] = []
    starts: list[int] = []
    goals: list[int] = []
    sizes: list[int] = []

    for cells in _connected_components(grid):
        built = _broadcast_component(grid, cells)
        if built is None:
            continue
        moves, component_distances, start, goal = built
        transitions.append(moves)
        distances.append(component_distances)
        starts.append(start)
        goals.append(goal)
        sizes.append(len(cells))

    if not sizes:
        return 0

    multipliers: list[int] = []
    factor = 1
    for size in sizes:
        multipliers.append(factor)
        factor *= size

    start_state = sum(
        digit * multiplier for digit, multiplier in zip(starts, multipliers)
    )
    goal_state = sum(
        digit * multiplier for digit, multiplier in zip(goals, multipliers)
    )

    def heuristic(state: int) -> int:
        best = 0
        for component, multiplier in enumerate(multipliers):
            digit = (state // multiplier) % sizes[component]
            distance = distances[component][digit]
            if distance > best:
                best = distance
        return best

    def apply(state: int, direction: int) -> tuple[int, int]:
        new_state = state
        best = 0
        for component, multiplier in enumerate(multipliers):
            digit = (state // multiplier) % sizes[component]
            nxt = transitions[component][direction][digit]
            if nxt != digit:
                new_state += (nxt - digit) * multiplier
            distance = distances[component][nxt]
            if distance > best:
                best = distance
        return new_state, best

    initial = heuristic(start_state)
    frontier = [(initial, initial, 0, start_state)]
    best_cost = {start_state: 0}

    while frontier:
        _, _, cost, state = heapq.heappop(frontier)
        if cost != best_cost.get(state):
            continue
        if state == goal_state:
            return cost

        for direction in range(4):
            nxt, estimate = apply(state, direction)
            new_cost = cost + 1
            if new_cost >= best_cost.get(nxt, 10**18):
                continue
            best_cost[nxt] = new_cost
            heapq.heappush(frontier, (new_cost + estimate, estimate, new_cost, nxt))

    raise ValueError("No broadcast instruction sequence reaches every shelter")


def solve_part1(data: list[str]) -> int | str:
    """Return the answer to part 1: the product of region minima."""
    regions = parse_regions(data)
    if not regions:
        raise ValueError("No regions found")

    product = 1
    for grid in regions:
        product *= region_minimum(grid)
    return product


def solve_part2(data: list[str]) -> int | str:
    """Return the answer to part 2: the product of broadcast minima."""
    regions = parse_regions(data)
    if not regions:
        raise ValueError("No regions found")

    product = 1
    for grid in regions:
        product *= broadcast_minimum(grid)
    return product


def main() -> None:
    """Run both solvers against the personal puzzle input."""
    input_path = Path(__file__).with_name("input.txt")
    data = parse_input(input_path.read_text(encoding="utf-8"))

    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
