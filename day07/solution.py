"""Day 07 solution.

Location instructions form a constraint network.  A name may be described more
than once, so the solver propagates known coordinates in both directions through
offsets and midpoints.  Only the connected component containing SHOVEL is
evaluated; unrelated dangling or contradictory instructions are ignored.
"""

from dataclasses import dataclass
from fractions import Fraction
import re
from pathlib import Path


@dataclass(frozen=True)
class Absolute:
    name: str
    x: int
    y: int


@dataclass(frozen=True)
class Offset:
    name: str
    dx: int
    dy: int
    base: str


@dataclass(frozen=True)
class Midpoint:
    name: str
    first: str
    second: str


Definition = Absolute | Offset | Midpoint
Coordinate = tuple[int, int]

_ABSOLUTE_PATTERN = re.compile(r"([A-Z]+) is at ([+-]?\d+),([+-]?\d+)")
_OFFSET_PATTERN = re.compile(
    r"([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)"
)
_MIDPOINT_PATTERN = re.compile(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)")


def parse_input(raw: str) -> list[str]:
    """Split raw input into lines, leaving interpretation to the solver."""
    return raw.splitlines()


def parse_constraints(data: list[str]) -> list[Definition]:
    """Parse every location instruction, preserving repeated names."""
    constraints: list[Definition] = []

    for line_number, raw_line in enumerate(data, start=1):
        line = raw_line.strip()
        if not line:
            continue

        match = _ABSOLUTE_PATTERN.fullmatch(line)
        if match:
            name, x, y = match.groups()
            constraints.append(Absolute(name, int(x), int(y)))
            continue

        match = _OFFSET_PATTERN.fullmatch(line)
        if match:
            name, dx, dy, base = match.groups()
            constraints.append(Offset(name, int(dx), int(dy), base))
            continue

        match = _MIDPOINT_PATTERN.fullmatch(line)
        if match:
            name, first, second = match.groups()
            constraints.append(Midpoint(name, first, second))
            continue

        raise ValueError(f"Malformed location on line {line_number}: {line!r}")

    return constraints


def _names(definition: Definition) -> tuple[str, ...]:
    if isinstance(definition, Absolute):
        return (definition.name,)
    if isinstance(definition, Offset):
        return (definition.name, definition.base)
    return (definition.name, definition.first, definition.second)


def _assign(known: dict[str, Coordinate], name: str, value: Coordinate) -> bool:
    existing = known.get(name)
    if existing is not None:
        if existing != value:
            raise ValueError(
                f"Conflicting coordinates for {name}: {existing} and {value}"
            )
        return False
    known[name] = value
    return True


def _component(
    root: str, constraints: list[Definition]
) -> tuple[list[Definition], dict[str, list[int]]]:
    """Return the constraint/name component reachable from ``root``."""
    by_name: dict[str, list[int]] = {}
    for index, definition in enumerate(constraints):
        for name in _names(definition):
            by_name.setdefault(name, []).append(index)

    if root not in by_name:
        raise ValueError(f"Missing location: {root}")

    names = {root}
    seen: set[int] = set()
    queue = [root]
    component: list[Definition] = []

    while queue:
        name = queue.pop()
        for index in by_name[name]:
            if index in seen:
                continue
            seen.add(index)
            definition = constraints[index]
            component.append(definition)
            for related in _names(definition):
                if related not in names:
                    names.add(related)
                    queue.append(related)

    return component, by_name


def _propagate(component: list[Definition]) -> dict[str, Coordinate]:
    """Propagate coordinates until no further value can be derived."""
    known: dict[str, Coordinate] = {}

    for definition in component:
        if isinstance(definition, Absolute):
            _assign(known, definition.name, (definition.x, definition.y))

    changed = True
    while changed:
        changed = False
        for definition in component:
            if isinstance(definition, Absolute):
                continue

            if isinstance(definition, Offset):
                name_known = definition.name in known
                base_known = definition.base in known
                if base_known and not name_known:
                    base_x, base_y = known[definition.base]
                    changed |= _assign(
                        known,
                        definition.name,
                        (base_x + definition.dx, base_y + definition.dy),
                    )
                elif name_known and not base_known:
                    name_x, name_y = known[definition.name]
                    changed |= _assign(
                        known,
                        definition.base,
                        (name_x - definition.dx, name_y - definition.dy),
                    )
                continue

            first_known = definition.first in known
            second_known = definition.second in known
            name_known = definition.name in known
            if first_known and second_known and not name_known:
                first_x, first_y = known[definition.first]
                second_x, second_y = known[definition.second]
                x_sum = first_x + second_x
                y_sum = first_y + second_y
                if x_sum % 2 or y_sum % 2:
                    raise ValueError(
                        f"Midpoint for {definition.name} is not integral"
                    )
                changed |= _assign(
                    known, definition.name, (x_sum // 2, y_sum // 2)
                )
            elif name_known and first_known and not second_known:
                name_x, name_y = known[definition.name]
                first_x, first_y = known[definition.first]
                changed |= _assign(
                    known,
                    definition.second,
                    (2 * name_x - first_x, 2 * name_y - first_y),
                )
            elif name_known and second_known and not first_known:
                name_x, name_y = known[definition.name]
                second_x, second_y = known[definition.second]
                changed |= _assign(
                    known,
                    definition.first,
                    (2 * name_x - second_x, 2 * name_y - second_y),
                )

    _validate(component, known)
    return known


def _validate(component: list[Definition], known: dict[str, Coordinate]) -> None:
    """Check every constraint whose variables are all known."""
    for definition in component:
        if isinstance(definition, Absolute):
            value = known.get(definition.name)
            if value is not None and value != (definition.x, definition.y):
                raise ValueError(f"Conflicting coordinates for {definition.name}")
            continue

        if isinstance(definition, Offset):
            if definition.name in known and definition.base in known:
                base_x, base_y = known[definition.base]
                expected = (base_x + definition.dx, base_y + definition.dy)
                if known[definition.name] != expected:
                    raise ValueError(
                        f"Conflicting coordinates for {definition.name}"
                    )
            continue

        if all(
            name in known
            for name in (definition.name, definition.first, definition.second)
        ):
            first_x, first_y = known[definition.first]
            second_x, second_y = known[definition.second]
            name_x, name_y = known[definition.name]
            if (2 * name_x, 2 * name_y) != (
                first_x + second_x,
                first_y + second_y,
            ):
                raise ValueError(f"Conflicting coordinates for {definition.name}")


def resolve_locations(
    data: list[str], root: str = "SHOVEL"
) -> dict[str, Coordinate]:
    """Resolve the component containing ``root``, ignoring unrelated lines."""
    constraints = parse_constraints(data)
    component, _ = _component(root, constraints)
    known = _propagate(component)
    if root not in known:
        raise ValueError(f"Could not determine coordinates for {root}")
    return known


def _solve_target(
    equations: list[tuple[dict[str, int], int]], target: str
) -> Fraction:
    """Solve a sparse linear system for one uniquely determined variable."""
    rows: list[list[object]] = []
    for coefficients, rhs in equations:
        row = {name: Fraction(value) for name, value in coefficients.items() if value}
        if row:
            rows.append([row, Fraction(rhs)])
        elif rhs:
            raise ValueError("Inconsistent location constraints")

    variables = sorted({name for row, _ in rows for name in row})
    pivot_columns: list[str] = []
    pivot_row = 0

    for column in variables:
        pivot = next(
            (
                index
                for index in range(pivot_row, len(rows))
                if column in rows[index][0]
            ),
            None,
        )
        if pivot is None:
            continue

        rows[pivot_row], rows[pivot] = rows[pivot], rows[pivot_row]
        coefficients, rhs = rows[pivot_row]
        factor = coefficients[column]
        if factor != 1:
            for name in list(coefficients):
                coefficients[name] /= factor
            rows[pivot_row][1] = rhs / factor
            rhs = rows[pivot_row][1]

        for index, (other, other_rhs) in enumerate(rows):
            if index == pivot_row:
                continue
            other_factor = other.get(column)
            if not other_factor:
                continue
            for name, value in coefficients.items():
                new_value = other.get(name, 0) - other_factor * value
                if new_value:
                    other[name] = new_value
                elif name in other:
                    del other[name]
            rows[index][1] = other_rhs - other_factor * rhs

        pivot_columns.append(column)
        pivot_row += 1
        if pivot_row == len(rows):
            break

    for coefficients, rhs in rows:
        if not coefficients and rhs:
            raise ValueError("Inconsistent location constraints")

    for index, column in enumerate(pivot_columns):
        if column != target:
            continue
        coefficients, rhs = rows[index]
        if set(coefficients) != {target}:
            raise ValueError(f"Could not uniquely determine {target}")
        return rhs

    raise ValueError(f"Could not uniquely determine {target}")


def _solve_axis(component: list[Definition], axis: int, target: str) -> int:
    """Solve one coordinate axis for ``target`` using exact rational arithmetic."""
    parent: dict[str, str] = {}
    offset: dict[str, int] = {}

    def find(name: str) -> tuple[str, int]:
        parent.setdefault(name, name)
        offset.setdefault(name, 0)
        if parent[name] != name:
            root, parent_offset = find(parent[name])
            parent[name] = root
            offset[name] += parent_offset
        return parent[name], offset[name]

    def union(name: str, base: str, delta: int) -> None:
        name_root, name_offset = find(name)
        base_root, base_offset = find(base)
        if name_root == base_root:
            if name_offset - base_offset != delta:
                raise ValueError("Conflicting offset constraints")
            return
        parent[base_root] = name_root
        offset[base_root] = name_offset - base_offset - delta

    for definition in component:
        if isinstance(definition, Offset):
            union(
                definition.name,
                definition.base,
                definition.dx if axis == 0 else definition.dy,
            )

    equations: list[tuple[dict[str, int], int]] = []
    for definition in component:
        if isinstance(definition, Absolute):
            root, root_offset = find(definition.name)
            value = definition.x if axis == 0 else definition.y
            equations.append(({root: 1}, value - root_offset))
        elif isinstance(definition, Midpoint):
            name_root, name_offset = find(definition.name)
            first_root, first_offset = find(definition.first)
            second_root, second_offset = find(definition.second)
            coefficients: dict[str, int] = {}
            for root, coefficient in (
                (name_root, 2),
                (first_root, -1),
                (second_root, -1),
            ):
                coefficients[root] = coefficients.get(root, 0) + coefficient
            equations.append(
                (
                    {root: value for root, value in coefficients.items() if value},
                    first_offset + second_offset - 2 * name_offset,
                )
            )

    target_root, target_offset = find(target)
    value = _solve_target(equations, target_root) + target_offset
    if value.denominator != 1:
        raise ValueError(f"Non-integer coordinates for {target}")
    return int(value)


def solve_part1(data: list[str]) -> str:
    """Return the SHOVEL coordinates as an ``x,y`` string."""
    x, y = resolve_locations(data)["SHOVEL"]
    return f"{x},{y}"


def solve_part2(data: list[str], target: str = "X") -> str:
    """Return the target coordinates as an ``x,y`` string."""
    constraints = parse_constraints(data)
    component, _ = _component(target, constraints)
    x = _solve_axis(component, 0, target)
    y = _solve_axis(component, 1, target)
    return f"{x},{y}"


def main() -> None:
    """Read the personal input and print both answers."""
    input_path = Path(__file__).with_name("input.txt")
    data = parse_input(input_path.read_text(encoding="utf-8"))
    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
