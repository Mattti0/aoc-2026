"""Day 01 solution: most and least common IDs."""

from collections import Counter
from math import prod
from pathlib import Path


def parse_input(raw: str) -> list[str]:
    """Convert raw puzzle input into the lines used by the solvers."""
    return raw.splitlines()


def parse_ids(data: list[str]) -> list[int]:
    """Parse non-empty input lines into integer IDs."""
    ids: list[int] = []
    for line in data:
        value = line.strip()
        if not value:
            continue
        try:
            ids.append(int(value))
        except ValueError as exc:
            raise ValueError(f"Invalid ID: {line!r}") from exc
    return ids


def count_ids(ids: list[int]) -> Counter[int]:
    """Count occurrences of each ID."""
    return Counter(ids)


def select_top_ids(counts: Counter[int], k: int = 3, *, least: bool = False) -> list[int]:
    """Select k IDs by frequency, rejecting an ambiguous boundary tie.

    By default, select the most frequent IDs. With least=True, select the
    least frequent IDs instead.
    """
    if k <= 0:
        raise ValueError("k must be positive")
    if len(counts) < k:
        raise ValueError(f"Need at least {k} distinct IDs")

    ranked = sorted(counts.items(), key=lambda item: item[1], reverse=not least)
    if len(ranked) > k and ranked[k - 1][1] == ranked[k][1]:
        raise ValueError(f"Tie for place {k}")

    return [item_id for item_id, _ in ranked[:k]]


def solve_part1(data: list[str]) -> int:
    """Return the product of the three most frequent IDs."""
    ids = parse_ids(data)
    counts = count_ids(ids)
    return prod(select_top_ids(counts))


def solve_part2(data: list[str]) -> int:
    """Return the product of the three least frequent IDs."""
    ids = parse_ids(data)
    counts = count_ids(ids)
    return prod(select_top_ids(counts, least=True))


def main() -> None:
    """Run both solvers against the personal puzzle input."""
    input_path = Path(__file__).with_name("input.txt")
    data = parse_input(input_path.read_text(encoding="utf-8"))

    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
