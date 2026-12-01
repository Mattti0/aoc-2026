"""Tests for the Day XX solution."""

from pathlib import Path
import unittest

from .solution import parse_input, solve_part1, solve_part2


# Fill these with the expected answers from the puzzle statement.
EXAMPLE_PART_1: int | str | None = None
EXAMPLE_PART_2: int | str | None = None


class ParseInputTests(unittest.TestCase):
    def test_preserves_lines_and_blank_lines(self) -> None:
        self.assertEqual(parse_input("first\n\nsecond\n"), ["first", "", "second"])

    def test_preserves_whitespace(self) -> None:
        self.assertEqual(parse_input("  value  \n"), ["  value  "])


class ExampleTests(unittest.TestCase):
    @unittest.skipUnless(EXAMPLE_PART_1 is not None, "Set EXAMPLE_PART_1 first")
    def test_part1_example(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = parse_input(example_path.read_text(encoding="utf-8"))
        self.assertEqual(solve_part1(data), EXAMPLE_PART_1)

    @unittest.skipUnless(EXAMPLE_PART_2 is not None, "Set EXAMPLE_PART_2 first")
    def test_part2_example(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = parse_input(example_path.read_text(encoding="utf-8"))
        self.assertEqual(solve_part2(data), EXAMPLE_PART_2)


if __name__ == "__main__":
    unittest.main()
