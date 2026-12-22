"""Day 11 solution: simulate the two-instruction logistics software."""

from pathlib import Path
import re

ADD_PATTERN = re.compile(r"^acc = acc \+ (-?\d+)(?: if acc ([<>]) (-?\d+))?$")
SUB_PATTERN = re.compile(r"^acc = (-?\d+) - acc(?: if acc ([<>]) (-?\d+))?$")


def parse_input(raw: str) -> list[str]:
    """Convert raw puzzle input into the lines used by the solvers."""
    return raw.splitlines()


def parse_instruction(line: str) -> tuple[str, int, tuple[str, int] | None]:
    """Parse one instruction into (operation, operand, optional condition)."""
    text = line.strip()
    match = ADD_PATTERN.match(text)
    if match:
        value = int(match.group(1))
        condition = _parse_condition(match.group(2), match.group(3))
        return "add", value, condition

    match = SUB_PATTERN.match(text)
    if match:
        value = int(match.group(1))
        condition = _parse_condition(match.group(2), match.group(3))
        return "sub", value, condition

    raise ValueError(f"Invalid instruction: {line!r}")


def _parse_condition(operator: str | None, threshold: str | None) -> tuple[str, int] | None:
    if operator is None:
        return None
    assert threshold is not None
    return operator, int(threshold)


def parse_program(data: list[str]) -> list[tuple[str, int, tuple[str, int] | None]]:
    """Parse all non-blank lines into instructions."""
    return [parse_instruction(line) for line in data if line.strip()]


def run_program(
    program: list[tuple[str, int, tuple[str, int] | None]], initial: int = 2026
) -> int:
    """Execute instructions top to bottom and return the accumulator."""
    acc = initial
    for operation, value, condition in program:
        if condition is not None:
            operator, threshold = condition
            if operator == "<" and not acc < threshold:
                continue
            if operator == ">" and not acc > threshold:
                continue
        if operation == "add":
            acc += value
        else:
            acc = value - acc
    return acc


def solve_part1(data: list[str]) -> int | str:
    """Return the answer to part 1."""
    return run_program(parse_program(data), 2026)


def _merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge overlapping or adjacent inclusive integer intervals."""
    if not intervals:
        return []
    ordered = sorted(intervals)
    merged = [list(ordered[0])]
    for low, high in ordered[1:]:
        if low <= merged[-1][1] + 1:
            if high > merged[-1][1]:
                merged[-1][1] = high
        else:
            merged.append([low, high])
    return [(low, high) for low, high in merged]


def _inverse_transform(
    intervals: list[tuple[int, int]], operation: str, value: int
) -> list[tuple[int, int]]:
    """Apply the inverse of an accumulator transformation to a set of inputs."""
    if operation == "add":
        return [(low - value, high - value) for low, high in intervals]
    return [(value - high, value - low) for low, high in reversed(intervals)]


def _keep_condition(
    intervals: list[tuple[int, int]], operator: str, threshold: int, result: bool
) -> list[tuple[int, int]]:
    """Keep inputs whose condition evaluates to result (True or False)."""
    kept: list[tuple[int, int]] = []
    for low, high in intervals:
        if operator == "<":
            if result:
                bound = threshold - 1
                new_low, new_high = low, min(high, bound)
            else:
                new_low, new_high = max(low, threshold), high
        else:
            if result:
                new_low, new_high = max(low, threshold + 1), high
            else:
                new_low, new_high = low, min(high, threshold)
        if new_low <= new_high:
            kept.append((new_low, new_high))
    return kept


def count_preimages(
    program: list[tuple[str, int, tuple[str, int] | None]], target: int
) -> int:
    """Count initial accumulator values that produce target.

    Working backward from the single target value, each instruction either
    preserves an input (skipped branch) or applies the inverse transformation
    (executed branch).  Sets of inputs are kept as merged integer intervals.
    """
    intervals = [(target, target)]
    for operation, value, condition in reversed(program):
        if condition is None:
            intervals = _inverse_transform(intervals, operation, value)
            continue

        operator, threshold = condition
        skipped = _keep_condition(intervals, operator, threshold, False)
        executed = _inverse_transform(intervals, operation, value)
        executed = _keep_condition(executed, operator, threshold, True)
        intervals = _merge_intervals(skipped + executed)

    return sum(high - low + 1 for low, high in intervals)


def solve_part2(data: list[str]) -> int | str:
    """Return the answer to part 2."""
    return count_preimages(parse_program(data), 2026)


def main() -> None:
    """Run both solvers against the personal puzzle input."""
    input_path = Path(__file__).with_name("input.txt")
    data = parse_input(input_path.read_text(encoding="utf-8"))

    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
