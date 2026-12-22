"""Tests for the Day 09 solution."""

from pathlib import Path
import unittest

from .solution import (
    _validate_single_loop,
    complete_loop,
    deduce_grid,
    parse_input,
    print_time,
    solve_part1,
    solve_part2,
)


EXAMPLE_6X6 = ["...#..", "......", "F...F.", "L..7..", "......", "...#.."]
EXAMPLE_6X6_DEDUCED = [
    "F-7#F7",
    "L.....",
    "F..JF.",
    "L..7..",
    "F.....",
    "L-J#LJ",
]

EXAMPLE_3X3 = ["F-7", "|#|", "L-J"]

EXAMPLE_6X6_COMPLETED = [
    "F-7#F7",
    "L7|FJ|",
    "FJLJFJ",
    "L7F7L7",
    "FJ|L7|",
    "L-J#LJ",
]

EXAMPLE_10X10 = [
    "..........",
    ".|.F..|...",
    "..|....-..",
    "...L.F-..J",
    "L...#...-.",
    ".....-...|",
    "..7#L..|..",
    "|.........",
    "..||..-.-.",
    "..........",
]
EXAMPLE_10X10_DEDUCED = [
    "F7F-.....7",
    "|||F..|L..",
    "..||FJL-..",
    "...LJF-..J",
    "L..7#L..-7",
    "F..JF-.F7|",
    "|F7#L..|||",
    "|||F...JLJ",
    "||||..---7",
    "LJLJL----J",
]


class ParseInputTests(unittest.TestCase):
    def test_preserves_lines_and_blank_lines(self) -> None:
        self.assertEqual(parse_input("first\n\nsecond\n"), ["first", "", "second"])

    def test_preserves_whitespace(self) -> None:
        self.assertEqual(parse_input("  value  \n"), ["  value  "])


class DeductionTests(unittest.TestCase):
    def test_deduces_the_6x6_example(self) -> None:
        self.assertEqual(deduce_grid(EXAMPLE_6X6), EXAMPLE_6X6_DEDUCED)

    def test_deduces_the_3x3_example_is_already_complete(self) -> None:
        self.assertEqual(deduce_grid(EXAMPLE_3X3), EXAMPLE_3X3)

    def test_deduces_the_10x10_example(self) -> None:
        self.assertEqual(deduce_grid(EXAMPLE_10X10), EXAMPLE_10X10_DEDUCED)

    def test_keeps_ambiguous_traces_damaged(self) -> None:
        deduced = deduce_grid(EXAMPLE_6X6)
        self.assertEqual(deduced[1][1], ".")

    def test_rejects_ragged_grid(self) -> None:
        with self.assertRaises(ValueError):
            deduce_grid(["...", ".."])

    def test_rejects_unknown_tile(self) -> None:
        with self.assertRaises(ValueError):
            deduce_grid(["?"])

    def test_rejects_a_lone_damaged_trace(self) -> None:
        with self.assertRaises(ValueError):
            deduce_grid(["."])

    def test_rejects_inconsistent_fixed_traces(self) -> None:
        # The two F tiles both connect right, so the middle tile would need two
        # left connections.
        with self.assertRaises(ValueError):
            deduce_grid(["FF."])


class PrintTimeTests(unittest.TestCase):
    def test_single_corner_tile(self) -> None:
        self.assertEqual(print_time(["F"]), 5)

    def test_position_factor_uses_row_and_column(self) -> None:
        self.assertEqual(print_time(["..", ".J"]), 13 * (1 + 1 + 1000))

    def test_obstructions_and_damaged_traces_cost_nothing(self) -> None:
        self.assertEqual(print_time(["#.", ".."]), 0)

    def test_6x6_example_total(self) -> None:
        self.assertEqual(print_time(EXAMPLE_6X6_DEDUCED), 290521)

    def test_3x3_example_total(self) -> None:
        self.assertEqual(print_time(EXAMPLE_3X3), 50104)

    def test_10x10_example_total(self) -> None:
        self.assertEqual(print_time(EXAMPLE_10X10_DEDUCED), 1853455)


class ExampleTests(unittest.TestCase):
    def test_part1_example(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = parse_input(example_path.read_text(encoding="utf-8"))
        self.assertEqual(solve_part1(data), 290521)


class PartTwoTests(unittest.TestCase):
    def test_completes_the_6x6_example(self) -> None:
        self.assertEqual(solve_part2(EXAMPLE_6X6), 662985)

    def test_completes_the_3x3_example(self) -> None:
        self.assertEqual(solve_part2(EXAMPLE_3X3), 50104)

    def test_completes_the_10x10_example(self) -> None:
        self.assertEqual(solve_part2(EXAMPLE_10X10), 2663193)

    def test_completes_the_example_file(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = parse_input(example_path.read_text(encoding="utf-8"))
        self.assertEqual(solve_part2(data), 662985)

    def test_single_2x2_loop(self) -> None:
        # The four damaged traces must close into one small square.
        self.assertEqual(solve_part2(["..", ".."]), 20060)

    def test_rejects_two_separate_loops(self) -> None:
        with self.assertRaises(ValueError):
            solve_part2(["..#..", "..#.."])

    def test_completed_grid_is_a_single_loop(self) -> None:
        completed = complete_loop(EXAMPLE_6X6)
        self.assertEqual(completed, EXAMPLE_6X6_COMPLETED)
        _validate_single_loop(completed)

    def test_incomplete_loop_is_rejected_by_validator(self) -> None:
        with self.assertRaises(ValueError):
            _validate_single_loop(["F."])


if __name__ == "__main__":
    unittest.main()
