"""Day 08 solution.

The seed is extended one step at a time.  On step N, the N letters starting at
the Nth letter (1-indexed) are copied in reverse to the end of the string.  The
password is then read from the extended string using a 1-indexed start and a
length.

Part 2 moves the start past 10^14, so the extended string cannot be stored.
Instead, ``char_at`` locates the copied block containing a position and maps it
back into the previous generation.  The generation shrinks quickly, so only a
handful of steps are needed per character.
"""

from math import isqrt
from pathlib import Path

PART_TWO_OFFSET = 100_000_000_000_000


def parse_input(raw: str) -> list[str]:
    """Convert raw puzzle input into the lines used by the solvers."""
    return raw.splitlines()


def parse_parameters(data: list[str]) -> tuple[str, int, int]:
    """Return ``(seed, password_start, password_length)`` from the input lines."""
    values: dict[str, str] = {}

    for line in data:
        stripped = line.strip()
        if not stripped:
            continue
        key, separator, value = stripped.partition(":")
        if not separator:
            raise ValueError(f"Malformed parameter line: {stripped!r}")
        values[key.strip().lower()] = value.strip()

    try:
        seed = values["seed"]
        start = int(values["password start"])
        length = int(values["password length"])
    except KeyError as missing:
        raise ValueError(f"Missing parameter: {missing.args[0]}") from None
    except ValueError:
        raise ValueError("Password start and length must be integers") from None

    if not seed:
        raise ValueError("Seed must not be empty")

    return seed, start, length


def _length_after(seed_length: int, steps: int) -> int:
    """Length of the string after ``steps`` extension steps."""
    return seed_length + steps * (steps + 1) // 2


def _steps_for_length(seed_length: int, required_length: int) -> int:
    """Smallest number of steps that makes the string at least long enough."""
    if required_length <= seed_length:
        return 0

    needed = required_length - seed_length
    steps = max(0, (isqrt(8 * needed + 1) - 1) // 2)
    while steps * (steps + 1) // 2 < needed:
        steps += 1
    while steps > 0 and (steps - 1) * steps // 2 >= needed:
        steps -= 1
    return steps


def extend_seed(seed: str, required_length: int) -> str:
    """Extend ``seed`` until it has at least ``required_length`` characters."""
    current = seed
    step = 1

    while len(current) < required_length:
        copied = current[step - 1 : step - 1 + step]
        current += copied[::-1]
        step += 1

    return current


def char_at(seed: str, steps: int, position: int) -> str:
    """Return the 0-indexed ``position`` in the string after ``steps`` steps."""
    if position < 0:
        raise ValueError("Position must not be negative")
    if position >= _length_after(len(seed), steps):
        raise ValueError("Position is beyond the extended string")

    seed_length = len(seed)

    while position >= seed_length:
        # Blocks 1..steps have lengths 1..steps.  Find the block containing
        # ``position`` among the characters that follow the seed.
        remaining = position - seed_length
        block = max(0, (isqrt(8 * remaining + 1) - 1) // 2)
        while block * (block + 1) // 2 <= remaining:
            block += 1
        while block > 1 and (block - 1) * block // 2 > remaining:
            block -= 1

        block_start = seed_length + (block - 1) * block // 2
        offset_in_block = position - block_start
        # Block ``block`` is the reverse of positions block-1 .. 2*block-2 of
        # the previous generation.
        position = 2 * block - 2 - offset_in_block

    return seed[position]


def extract_password(seed: str, start: int, length: int) -> str:
    """Return ``length`` characters starting at 1-indexed position ``start``."""
    if start < 1:
        raise ValueError("Password start must be at least 1")
    if length < 1:
        raise ValueError("Password length must be at least 1")

    required_length = start + length - 1
    steps = _steps_for_length(len(seed), required_length)
    return "".join(
        char_at(seed, steps, position)
        for position in range(start - 1, start - 1 + length)
    )


def solve_part1(data: list[str]) -> int | str:
    """Return the answer to part 1."""
    seed, start, length = parse_parameters(data)
    return extract_password(seed, start, length)


def solve_part2(data: list[str]) -> int | str:
    """Return the answer to part 2."""
    seed, start, length = parse_parameters(data)
    return extract_password(seed, start + PART_TWO_OFFSET, length)


def main() -> None:
    """Run both solvers against the personal puzzle input."""
    input_path = Path(__file__).with_name("input.txt")
    data = parse_input(input_path.read_text(encoding="utf-8"))

    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
