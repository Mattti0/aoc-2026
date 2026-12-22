"""Tests for the Day 12 solution."""

from pathlib import Path
import unittest

from .solution import (
    INF,
    base_distances,
    compose_matrix,
    parse_input,
    parse_rooms,
    solve_part1,
    solve_part2,
)


# Fill these with the expected answers from the puzzle statement.
EXAMPLE_PART_1: int | str | None = 19472200
EXAMPLE_PART_2: int | str | None = 0


class ParseInputTests(unittest.TestCase):
    def test_preserves_lines_and_blank_lines(self) -> None:
        self.assertEqual(parse_input("first\n\nsecond\n"), ["first", "", "second"])

    def test_preserves_whitespace(self) -> None:
        self.assertEqual(parse_input("  value  \n"), ["  value  "])


class ParseRoomsTests(unittest.TestCase):
    def test_parses_recursive_and_mundane_diagrams(self) -> None:
        data = [
            'Room "A":',
            "",
            "AAA",
            "AAA",
            "AAA",
            "",
            "#.#",
            "...",
            "#.#",
            "",
        ]
        rooms = parse_rooms(data)
        self.assertEqual(
            rooms["A"],
            (["AAA", "AAA", "AAA"], ["#.#", "...", "#.#"]),
        )

    def test_rejects_input_without_rooms(self) -> None:
        with self.assertRaises(ValueError):
            parse_rooms(["not a room"])


class BaseDistanceTests(unittest.TestCase):
    def test_cross_room_connects_every_side(self) -> None:
        distances = base_distances(["#.#", "...", "#.#"])
        self.assertEqual(distances[0][1], 2)
        self.assertEqual(distances[0][2], 2)
        self.assertEqual(distances[2][3], 2)

    def test_isolated_openings_are_unreachable_from_each_other(self) -> None:
        distances = base_distances(["#.#", ".#.", "#.#"])
        self.assertEqual(distances[0][0], 0)
        self.assertEqual(distances[0][1], INF)

    def test_rejects_missing_center_opening(self) -> None:
        with self.assertRaises(ValueError):
            base_distances(["###", "#.#", "###"])


class ComposeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cross = base_distances(["#.#", "...", "#.#"])
        self.blocked = base_distances(["#.#", ".#.", "#.#"])

    def test_row_of_three_cross_rooms(self) -> None:
        matrices = {"C": self.cross, "B": self.blocked}
        result = compose_matrix(matrices, ["BBB", "CCC", "BBB"])
        self.assertEqual(result[0][1], 8)
        self.assertEqual(result[2][3], INF)

    def test_blocked_outer_row_does_not_connect_top_to_bottom(self) -> None:
        matrices = {"C": self.cross, "B": self.blocked}
        result = compose_matrix(matrices, ["BBB", "CCC", "BBB"])
        self.assertEqual(result[0][2], INF)
        self.assertEqual(result[0][3], INF)


class ExampleTests(unittest.TestCase):
    @unittest.skipUnless(EXAMPLE_PART_1 is not None and Path(__file__).with_name("example.txt").is_file(), "Set EXAMPLE_PART_1 and provide example.txt first")
    def test_part1_example(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = parse_input(example_path.read_text(encoding="utf-8"))
        self.assertEqual(solve_part1(data), EXAMPLE_PART_1)

    @unittest.skipUnless(EXAMPLE_PART_2 is not None and Path(__file__).with_name("example.txt").is_file(), "Set EXAMPLE_PART_2 and provide example.txt first")
    def test_part2_example(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = parse_input(example_path.read_text(encoding="utf-8"))
        self.assertEqual(solve_part2(data), EXAMPLE_PART_2)


class PartTwoTests(unittest.TestCase):
    def test_final_delivery_needs_no_steps(self) -> None:
        self.assertEqual(solve_part2([]), 0)


if __name__ == "__main__":
    unittest.main()
