"""Tests for the Day 01 solution."""

from pathlib import Path
import unittest

from .solution import parse_input, solve_part1, solve_part2


# Expected answers from the puzzle statement.
EXAMPLE_PART_1: int | str | None = 186276
EXAMPLE_PART_2: int | str | None = 193050

# The example file is intentionally ignored by Git. Tests using it run locally
# when it is present and are skipped in environments without it.
EXAMPLE_INPUT_PATH = Path(__file__).with_name("example.txt")


class ParseInputTests(unittest.TestCase):
    def test_preserves_lines_and_blank_lines(self) -> None:
        self.assertEqual(parse_input("first\n\nsecond\n"), ["first", "", "second"])

    def test_preserves_whitespace(self) -> None:
        self.assertEqual(parse_input("  value  \n"), ["  value  "])


class ExampleTests(unittest.TestCase):
    @unittest.skipUnless(EXAMPLE_PART_1 is not None and EXAMPLE_INPUT_PATH.is_file(), "Set EXAMPLE_PART_1 and provide example.txt first")
    def test_part1_example(self) -> None:
        data = parse_input(EXAMPLE_INPUT_PATH.read_text(encoding="utf-8"))
        self.assertEqual(solve_part1(data), EXAMPLE_PART_1)

    @unittest.skipUnless(EXAMPLE_PART_2 is not None and EXAMPLE_INPUT_PATH.is_file(), "Set EXAMPLE_PART_2 and provide example.txt first")
    def test_part2_example(self) -> None:
        data = parse_input(EXAMPLE_INPUT_PATH.read_text(encoding="utf-8"))
        self.assertEqual(solve_part2(data), EXAMPLE_PART_2)


class SyntheticExampleTests(unittest.TestCase):
    def test_part1_synthetic_example(self) -> None:
        data = ["1", "1", "1", "2", "2", "3"]
        self.assertEqual(solve_part1(data), 6)

    def test_part2_synthetic_example(self) -> None:
        data = ["1", "1", "1", "2", "2", "3"]
        self.assertEqual(solve_part2(data), 6)


class PartOneTests(unittest.TestCase):
    def test_multiplies_the_ids_not_their_counts(self) -> None:
        # Counts are 2:3, 3:2, 4:1. The answer is 2 * 3 * 4, not 3 * 2 * 1.
        self.assertEqual(solve_part1(["2", "2", "2", "3", "3", "4"]), 24)

    def test_handles_exactly_three_distinct_ids(self) -> None:
        self.assertEqual(solve_part1(["2", "3", "4"]), 24)

    def test_treats_leading_zero_ids_as_integers(self) -> None:
        # 02 and 2 are the same numeric ID, giving 2 three occurrences.
        self.assertEqual(solve_part1(["02", "2", "2", "3", "3", "4"]), 24)

    def test_allows_ties_above_the_top_three_boundary(self) -> None:
        # 1 and 2 tie for first, but the top-three set is still unambiguous.
        self.assertEqual(solve_part1(["1", "1", "2", "2", "3"]), 6)

    def test_rejects_a_tie_for_third_place(self) -> None:
        # 1 and 2 are clear first/second; 3 and 4 tie for the final slot.
        with self.assertRaises(ValueError):
            solve_part1(["1", "1", "1", "2", "2", "3", "4"])

    def test_ignores_blank_lines_and_surrounding_whitespace(self) -> None:
        data = [" 2 ", "", "2", "2", " ", "3", "3", "4"]
        self.assertEqual(solve_part1(data), 24)

    def test_handles_crlf_line_endings(self) -> None:
        data = parse_input("2\r\n2\r\n2\r\n3\r\n3\r\n4\r\n")
        self.assertEqual(solve_part1(data), 24)

    def test_rejects_non_numeric_ids(self) -> None:
        with self.assertRaises(ValueError):
            solve_part1(["2", "2", "2", "3", "3", "not-a-number"])

    def test_rejects_fewer_than_three_distinct_ids(self) -> None:
        with self.assertRaises(ValueError):
            solve_part1(["2", "2", "3", "3"])

    def test_rejects_empty_input(self) -> None:
        with self.assertRaises(ValueError):
            solve_part1([])


class PartTwoTests(unittest.TestCase):
    def test_multiplies_the_least_common_ids(self) -> None:
        # Counts are 1:4, 2:3, 3:2, 4:1. Answer is 4 * 3 * 2.
        self.assertEqual(solve_part2(["1", "1", "1", "1", "2", "2", "2", "3", "3", "4"]), 24)

    def test_handles_exactly_three_distinct_ids(self) -> None:
        self.assertEqual(solve_part2(["2", "3", "4"]), 24)

    def test_treats_leading_zero_ids_as_integers(self) -> None:
        self.assertEqual(solve_part2(["02", "2", "2", "3", "3", "4"]), 24)

    def test_allows_ties_above_the_selected_boundary(self) -> None:
        # 1 and 2 tie for least, but the selected set is still unambiguous.
        self.assertEqual(solve_part2(["1", "2", "3", "3", "4", "4", "4"]), 6)

    def test_rejects_a_tie_for_third_least(self) -> None:
        # 1 is least; 2, 3, and 4 tie for the remaining two selected slots.
        with self.assertRaises(ValueError):
            solve_part2(["1", "2", "2", "3", "3", "4", "4"])

    def test_ignores_blank_lines_and_surrounding_whitespace(self) -> None:
        data = [" 4 ", "", "4", "3", " ", "3", "2", "2", "1", "1", "1", "1"]
        self.assertEqual(solve_part2(data), 24)

    def test_handles_crlf_line_endings(self) -> None:
        data = parse_input("1\r\n1\r\n1\r\n1\r\n2\r\n2\r\n2\r\n3\r\n3\r\n4\r\n")
        self.assertEqual(solve_part2(data), 24)

    def test_rejects_non_numeric_ids(self) -> None:
        with self.assertRaises(ValueError):
            solve_part2(["1", "1", "1", "1", "2", "2", "2", "3", "3", "not-a-number"])

    def test_rejects_fewer_than_three_distinct_ids(self) -> None:
        with self.assertRaises(ValueError):
            solve_part2(["1", "1", "2", "2"])

    def test_rejects_empty_input(self) -> None:
        with self.assertRaises(ValueError):
            solve_part2([])


if __name__ == "__main__":
    unittest.main()
