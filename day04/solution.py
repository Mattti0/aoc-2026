"""Day 04 solution scaffold.

Replace the parser and solver functions with the logic required by puzzle.md.
Keep file handling in main() so the solvers remain easy to test.
"""

from pathlib import Path


def parse_input(raw: str) -> list[str]:
    """Convert raw puzzle input into the lines used by the solvers."""
    return raw.splitlines()


def solve_part1(data: list[str]) -> int | str:
    """Return the minimum total instruction count for all barcodes."""
    colors = frozenset("roygbv")
    total = 0

    for line in data:
        barcode = line.strip()
        if not barcode:
            continue
        if any(character not in colors and character != "?" for character in barcode):
            raise ValueError(f"Invalid barcode: {barcode!r}")
        total += _minimum_instruction_count(barcode)

    return total


def _minimum_instruction_count(barcode: str) -> int:
    """Find the shortest repeating instruction sequence compatible with a barcode."""
    for period in range(1, len(barcode) + 1):
        instruction_colors: dict[int, str] = {}
        for index, color in enumerate(barcode):
            if color == "?":
                continue

            position = index % period
            previous_color = instruction_colors.get(position)
            if previous_color is not None and previous_color != color:
                break
            instruction_colors[position] = color
        else:
            return period

    return len(barcode)


def solve_part2(data: list[str]) -> int | str:
    """Return the minimum instruction count for the single combined barcode."""
    barcode = "".join("".join(data).split())
    if not barcode:
        return 0

    colors = frozenset("roygbv")
    if any(character not in colors and character != "?" for character in barcode):
        raise ValueError(f"Invalid barcode: {barcode!r}")

    return _minimum_instruction_count(barcode)


def main() -> None:
    """Run both solvers against the personal puzzle input."""
    input_path = Path(__file__).with_name("input.txt")
    data = parse_input(input_path.read_text(encoding="utf-8"))

    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
