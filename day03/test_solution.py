"""Tests for the Day 03 solution."""

from pathlib import Path
import unittest

from .solution import parse_input, solve_part1, solve_part2


# The map in day03/example.txt contains one square.
EXAMPLE_PART_1: int | str | None = 1
EXAMPLE_PART_2: int | str | None = 1


class ParseInputTests(unittest.TestCase):
    def test_preserves_lines_and_blank_lines(self) -> None:
        self.assertEqual(parse_input("first\n\nsecond\n"), ["first", "", "second"])

    def test_preserves_whitespace(self) -> None:
        self.assertEqual(parse_input("  value  \n"), ["  value  "])


class ExampleTests(unittest.TestCase):
    @unittest.skipUnless(
        EXAMPLE_PART_1 is not None and Path(__file__).with_name("example.txt").is_file(),
        "Set EXAMPLE_PART_1 and provide example.txt first",
    )
    def test_part1_example(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = parse_input(example_path.read_text(encoding="utf-8"))
        self.assertEqual(solve_part1(data), EXAMPLE_PART_1)

    @unittest.skipUnless(
        EXAMPLE_PART_2 is not None and Path(__file__).with_name("example.txt").is_file(),
        "Set EXAMPLE_PART_2 and provide example.txt first",
    )
    def test_part2_example(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = parse_input(example_path.read_text(encoding="utf-8"))
        self.assertEqual(solve_part2(data), EXAMPLE_PART_2)


class SyntheticExampleTests(unittest.TestCase):
    def test_fully_occupied_2_by_2_grid_has_one_square(self) -> None:
        self.assertEqual(solve_part1(["##", "##"]), 1)

    def test_dense_4_by_4_grid_has_14_squares(self) -> None:
        # For side length d, there are (4 - d)^2 placements.
        grid = ["####" for _ in range(4)]
        self.assertEqual(solve_part1(grid), 14)

    def test_counts_overlapping_squares_of_different_sizes(self) -> None:
        # Four 1x1 squares and one larger square share corners.
        self.assertEqual(solve_part1(["###", "###", "###"]), 5)

    def test_only_corners_matter_not_interior_cells(self) -> None:
        self.assertEqual(solve_part1(["#.#", "...", "#.#"]), 1)
        self.assertEqual(solve_part1(["#.#", ".#.", "#.#"]), 1)

    def test_rectangular_map_without_square_has_zero(self) -> None:
        self.assertEqual(solve_part1(["##", "..", "##"]), 0)

    def test_empty_or_one_dimensional_maps_have_zero(self) -> None:
        self.assertEqual(solve_part1([]), 0)
        self.assertEqual(solve_part1(["#####"]), 0)
        self.assertEqual(solve_part1(["#", ".", "#"]), 0)

    def test_rejects_ragged_rows(self) -> None:
        with self.assertRaises(ValueError):
            solve_part1(["##", "#"])

    def test_rejects_characters_other_than_tree_and_ground(self) -> None:
        with self.assertRaises(ValueError):
            solve_part1(["#x", "##"])


class PartTwoTests(unittest.TestCase):
    def test_counts_a_diamond(self) -> None:
        self.assertEqual(solve_part2([".#.", "#.#", ".#."]), 1)

    def test_counts_a_square_with_non_diagonal_slope(self) -> None:
        grid = [".#..", "...#", "#...", "..#."]
        self.assertEqual(solve_part2(grid), 1)

    def test_counts_axis_aligned_and_rotated_squares(self) -> None:
        # A dense 3x3 map contains four unit squares, one larger aligned
        # square, and one diamond.
        self.assertEqual(solve_part2(["###", "###", "###"]), 6)

    def test_empty_or_one_dimensional_maps_have_zero(self) -> None:
        self.assertEqual(solve_part2([]), 0)
        self.assertEqual(solve_part2(["#####"]), 0)
        self.assertEqual(solve_part2(["#", ".", "#"]), 0)


if __name__ == "__main__":
    unittest.main()
