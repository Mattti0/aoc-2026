"""Day 05 solution scaffold.

Replace the parser and solver functions with the logic required by puzzle.md.
Keep file handling in main() so the solvers remain easy to test.
"""

from pathlib import Path
import re


BUTTON_PATTERN = re.compile(
    r"\[(?:[0-9]+|\*[0-9]+|/[0-9]+|[0-9]+->[0-9]+|oct|bksp)\]"
)


def parse_input(raw: str) -> list[str]:
    """Convert raw puzzle input into the lines used by the solvers."""
    return raw.splitlines()


def parse_buttons(data: list[str]) -> list[str]:
    """Return validated button tokens from whitespace-separated input lines."""
    buttons = " ".join(data).split()
    for button in buttons:
        if BUTTON_PATTERN.fullmatch(button) is None:
            raise ValueError(f"Invalid button: {button}")
        if button.startswith("[/") and int(button[2:-1]) == 0:
            raise ValueError("Division button cannot divide by zero")
    return buttons


def apply_button(value: int, button: str) -> int:
    """Apply one validated button to the displayed value."""
    if BUTTON_PATTERN.fullmatch(button) is None:
        raise ValueError(f"Invalid button: {button}")

    if button == "[oct]":
        return int(format(value, "o"))
    if button == "[bksp]":
        return int(str(value)[:-1] or "0")

    contents = button[1:-1]
    if "->" in contents:
        source, replacement = contents.split("->")
        return int(str(value).replace(source, replacement) or "0")
    if contents.startswith("*"):
        return value * int(contents[1:])
    if contents.startswith("/"):
        divisor = int(contents[1:])
        if divisor == 0:
            raise ValueError("Division button cannot divide by zero")
        return value // divisor

    digits = contents
    return int(str(value) + digits) if value else int(digits)


def reachable_frontiers(
    buttons: list[str], max_presses: int = 3, start: int = 0
) -> list[set[int]]:
    """Return values reachable at each exact number of button presses."""
    if max_presses < 0:
        raise ValueError("max_presses must be non-negative")

    frontiers = [{start}]
    for _ in range(max_presses):
        next_frontier = {
            apply_button(value, button)
            for value in frontiers[-1]
            for button in buttons
        }
        frontiers.append(next_frontier)
    return frontiers


def reachable_closure(
    buttons: list[str], start: int = 0, max_value: int = 9999
) -> set[int]:
    """Return all values reachable without exceeding the display limit."""
    visited = {start}
    worklist = [start]

    while worklist:
        value = worklist.pop()
        for button in buttons:
            next_value = apply_button(value, button)
            if next_value > max_value or next_value in visited:
                continue
            visited.add(next_value)
            worklist.append(next_value)

    return visited


def solve_part1(data: list[str]) -> int | str:
    """Sum distinct values reachable in at most three button presses."""
    buttons = parse_buttons(data)
    return sum(set().union(*reachable_frontiers(buttons)))


def solve_part2(data: list[str]) -> int | str:
    """Sum distinct values reachable with any number of button presses."""
    buttons = parse_buttons(data)
    return sum(reachable_closure(buttons))


def main() -> None:
    """Run both solvers against the personal puzzle input."""
    input_path = Path(__file__).with_name("input.txt")
    data = parse_input(input_path.read_text(encoding="utf-8"))

    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
