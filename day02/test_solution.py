"""Tests for the Day 02 solution."""

from pathlib import Path
import unittest

from .solution import parse_input, solve_part1, solve_part2


# The local example.txt file illustrates the repeating waypoint sequence; it is
# not a complete program fixture. Tests use inline programs and synthetic cases
# so they remain runnable in CI without redistributing puzzle examples.
EXAMPLE_PART_1: int | str | None = 16
EXAMPLE_PART_2: int | str | None = 32


class ParseInputTests(unittest.TestCase):
    def test_preserves_lines_and_blank_lines(self) -> None:
        self.assertEqual(parse_input("first\n\nsecond\n"), ["first", "", "second"])

    def test_preserves_whitespace(self) -> None:
        self.assertEqual(parse_input("  value  \n"), ["  value  "])


class ExampleTests(unittest.TestCase):
    @unittest.skipUnless(EXAMPLE_PART_1 is not None, "Set EXAMPLE_PART_1 first")
    def test_part1_example(self) -> None:
        data = parse_input("obbvb")
        self.assertEqual(solve_part1(data), EXAMPLE_PART_1)

class SyntheticExampleTests(unittest.TestCase):
    def test_part1_synthetic_example(self) -> None:
        # Start at red: orange is one step ahead.
        self.assertEqual(solve_part1(["o"]), 1)

    def test_returning_to_the_current_color_moves_one_full_cycle(self) -> None:
        self.assertEqual(solve_part1(["r"]), 6)

    def test_follows_all_published_example_totals(self) -> None:
        examples = {
            "roygbv": 11,
            "vbgyor": 30,
            "vvvvvv": 35,
        }
        for program, expected in examples.items():
            with self.subTest(program=program):
                self.assertEqual(solve_part1([program]), expected)

    def test_empty_program_has_zero_distance(self) -> None:
        self.assertEqual(solve_part1([]), 0)

    def test_ignores_blank_lines_and_whitespace(self) -> None:
        self.assertEqual(solve_part1([" ", "o", "", "b"]), 4)

    def test_multiline_program_is_concatenated(self) -> None:
        self.assertEqual(solve_part1(parse_input("o\nb\n")), 4)

    def test_rejects_unknown_color(self) -> None:
        with self.assertRaises(ValueError):
            solve_part1(["x"])


class PartTwoTests(unittest.TestCase):
    def test_part2_synthetic_example(self) -> None:
        # With five violet and one yellow, the greedy order is vvvvv y:
        # 5 + (4 * 6) + 3 = 32.
        self.assertEqual(solve_part2(["yvvvvv"]), EXAMPLE_PART_2)

    def test_rearrangement_depends_on_counts_not_input_order(self) -> None:
        self.assertEqual(solve_part2(["yvvvvv"]), solve_part2(["vvvvvy"]))

    def test_greedy_selection_across_multiple_colors(self) -> None:
        cases = {
            "rrooyy": 31,
            "rryybb": 32,
            "rrggvv": 33,
        }
        for program, expected in cases.items():
            with self.subTest(program=program):
                self.assertEqual(solve_part2([program]), expected)

    def test_repeats_one_color_for_full_cycles(self) -> None:
        self.assertEqual(solve_part2(["rrrr"]), 24)

    def test_single_instruction(self) -> None:
        self.assertEqual(solve_part2(["o"]), 1)

    def test_empty_program_has_zero_distance(self) -> None:
        self.assertEqual(solve_part2([]), 0)

    def test_ignores_blank_lines_and_whitespace(self) -> None:
        self.assertEqual(solve_part2([" ", "yvv", "", "vvv "]), 32)

    def test_multiline_program_is_concatenated(self) -> None:
        self.assertEqual(solve_part2(parse_input("yvv\nvvv\n")), 32)

    def test_rejects_unknown_color(self) -> None:
        with self.assertRaises(ValueError):
            solve_part2(["x"])


if __name__ == "__main__":
    unittest.main()
