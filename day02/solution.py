"""Day 02 solution for the repeating-color waypoint program."""

from collections import Counter
from pathlib import Path


def parse_input(raw: str) -> list[str]:
    """Convert raw puzzle input into the lines used by the solvers."""
    return raw.splitlines()


COLORS = "roygbv"


def parse_program(data: list[str]) -> str:
    """Join non-empty input lines into one instruction sequence."""
    return "".join(line.strip() for line in data if line.strip())


def step_distance(current: int, target: int) -> int:
    """Return forward steps to the next waypoint of the target color."""
    return (target - current) % len(COLORS) or len(COLORS)


def parse_instructions(data: list[str]) -> list[int]:
    """Parse each color instruction as its index in the waypoint cycle."""
    program = parse_program(data)
    instructions: list[int] = []
    for color in program:
        try:
            instructions.append(COLORS.index(color))
        except ValueError as exc:
            raise ValueError(f"Invalid waypoint color: {color!r}") from exc
    return instructions


def solve_part1(data: list[str]) -> int:
    """Return the total distance traveled by the waypoint program."""
    current = 0  # The robot starts at red.
    distance = 0

    for target in parse_instructions(data):
        distance += step_distance(current, target)
        current = target

    return distance


def solve_part2(data: list[str]) -> int:
    """Rearrange instructions greedily to maximize each next move."""
    remaining = Counter(parse_instructions(data))
    current = 0  # The robot starts at red.
    distance = 0

    while remaining:
        target = max(
            remaining,
            key=lambda color: step_distance(current, color),
        )
        distance += step_distance(current, target)
        current = target
        remaining[target] -= 1
        if remaining[target] == 0:
            del remaining[target]

    return distance


def main() -> None:
    """Run both solvers against the personal puzzle input."""
    input_path = Path(__file__).with_name("input.txt")
    data = parse_input(input_path.read_text(encoding="utf-8"))

    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
