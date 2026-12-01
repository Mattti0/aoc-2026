"""Day XX solution scaffold.

Replace the parser and solver functions with the logic required by puzzle.md.
Keep file handling in main() so the solvers remain easy to test.
"""

from pathlib import Path


def parse_input(raw: str) -> list[str]:
    """Convert raw puzzle input into the lines used by the solvers."""
    return raw.splitlines()


def solve_part1(data: list[str]) -> int | str:
    """Return the answer to part 1."""
    raise NotImplementedError("Implement part 1 using puzzle.md and example.txt")


def solve_part2(data: list[str]) -> int | str:
    """Return the answer to part 2."""
    raise NotImplementedError("Implement part 2 using puzzle.md and example.txt")


def main() -> None:
    """Run both solvers against the personal puzzle input."""
    input_path = Path(__file__).with_name("input.txt")
    data = parse_input(input_path.read_text(encoding="utf-8"))

    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
