"""Day 03 solution for counting tree-cornered grid squares."""

from pathlib import Path


def parse_input(raw: str) -> list[str]:
    """Convert raw puzzle input into the lines used by the solvers."""
    return raw.splitlines()


def parse_grid(data: list[str]) -> list[str]:
    """Normalize and validate a rectangular tree map."""
    grid = [row.strip() for row in data if row.strip()]
    if not grid:
        return []

    width = len(grid[0])
    if any(len(row) != width for row in grid):
        raise ValueError("Map rows must all have the same width")
    if any(cell not in ".#" for row in grid for cell in row):
        raise ValueError("Map cells must be '.' or '#'")

    return grid


def solve_part1(data: list[str]) -> int:
    """Count grid-aligned squares whose four corners contain trees."""
    grid = parse_grid(data)
    height = len(grid)
    if not height:
        return 0

    width = len(grid[0])
    squares = 0

    for top in range(height - 1):
        for left in range(width - 1):
            if grid[top][left] != "#":
                continue

            largest_side = min(height - top - 1, width - left - 1)
            for side in range(1, largest_side + 1):
                if (
                    grid[top][left + side] == "#"
                    and grid[top + side][left] == "#"
                    and grid[top + side][left + side] == "#"
                ):
                    squares += 1

    return squares


def square_complement(
    first: tuple[int, int],
    opposite: tuple[int, int],
) -> tuple[tuple[int, int], tuple[int, int]] | None:
    """Return the other two corners when the pair can be a square diagonal."""
    row1, col1 = first
    row2, col2 = opposite
    row_delta = row2 - row1
    col_delta = col2 - col1

    # The complementary corners lie at the midpoint plus/minus a rotated
    # half-diagonal. They are grid points only when both deltas have the same
    # parity.
    if (row_delta - col_delta) % 2:
        return None

    corner1 = (
        (row1 + row2 - col_delta) // 2,
        (col1 + col2 + row_delta) // 2,
    )
    corner2 = (
        (row1 + row2 + col_delta) // 2,
        (col1 + col2 - row_delta) // 2,
    )
    return corner1, corner2


def solve_part2(data: list[str]) -> int:
    """Count squares with tree corners at any orientation."""
    grid = parse_grid(data)
    trees = [
        (row, col)
        for row, line in enumerate(grid)
        for col, cell in enumerate(line)
        if cell == "#"
    ]
    tree_set = set(trees)
    valid_diagonals = 0

    # A square is determined by either of its two diagonals, so each square
    # will be found twice and divided out at the end.
    for first_index, first in enumerate(trees):
        for opposite in trees[first_index + 1 :]:
            complement = square_complement(first, opposite)
            if complement is not None and all(corner in tree_set for corner in complement):
                valid_diagonals += 1

    return valid_diagonals // 2


def main() -> None:
    """Run both solvers against the personal puzzle input."""
    input_path = Path(__file__).with_name("input.txt")
    data = parse_input(input_path.read_text(encoding="utf-8"))

    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
