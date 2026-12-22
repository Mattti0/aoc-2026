"""Tests for the Day 10 solution."""

from pathlib import Path
import unittest

from .solution import (
    bfs_distances,
    broadcast_minimum,
    parse_input,
    parse_regions,
    region_minimum,
    solve_part1,
    solve_part2,
)


EXAMPLE_PART_1: int | str | None = 48384
EXAMPLE_PART_2: int | str | None = 11424


class ParseInputTests(unittest.TestCase):
    def test_preserves_lines_and_blank_lines(self) -> None:
        self.assertEqual(parse_input("first\n\nsecond\n"), ["first", "", "second"])

    def test_preserves_whitespace(self) -> None:
        self.assertEqual(parse_input("  value  \n"), ["  value  "])


class ParseRegionTests(unittest.TestCase):
    def test_splits_on_blank_lines(self) -> None:
        self.assertEqual(
            parse_regions(["###", "#@#", "", "###", "#S#"]),
            [["###", "#@#"], ["###", "#S#"]],
        )

    def test_ignores_leading_trailing_and_repeated_blank_lines(self) -> None:
        self.assertEqual(
            parse_regions(["", "###", "", "", "###", ""]),
            [["###"], ["###"]],
        )

    def test_keeps_whitespace_inside_region_rows(self) -> None:
        self.assertEqual(parse_regions(["  ###  "]), [["  ###  "]])


class DistanceTests(unittest.TestCase):
    def test_corridor_distance(self) -> None:
        grid = ["#####", "#@.S#", "#####"]
        self.assertEqual(bfs_distances(grid, (1, 1))[(1, 3)], 2)

    def test_walls_block_movement(self) -> None:
        grid = ["#####", "#@#S#", "#####"]
        distances = bfs_distances(grid, (1, 1))
        self.assertNotIn((1, 3), distances)

    def test_robots_and_shelters_are_passable(self) -> None:
        grid = ["#####", "#@.S#", "#####"]
        distances = bfs_distances(grid, (1, 3))
        self.assertEqual(distances[(1, 1)], 2)

    def test_rejects_ragged_grid(self) -> None:
        with self.assertRaises(ValueError):
            bfs_distances(["###", "##"], (0, 0))


class RegionMinimumTests(unittest.TestCase):
    def test_single_robot_and_shelter(self) -> None:
        self.assertEqual(region_minimum(["#####", "#@.S#", "#####"]), 2)

    def test_assigns_each_robot_to_a_distinct_shelter(self) -> None:
        grid = [
            "#######",
            "#@...S#",
            "#.....#",
            "#S...@#",
            "#######",
        ]
        self.assertEqual(region_minimum(grid), 4)

    def test_region_without_robots_costs_nothing(self) -> None:
        self.assertEqual(region_minimum(["###", "#.#", "###"]), 0)

    def test_rejects_mismatched_robot_and_shelter_counts(self) -> None:
        with self.assertRaises(ValueError):
            region_minimum(["#####", "#@@S#", "#####"])

    def test_rejects_unreachable_shelter(self) -> None:
        with self.assertRaises(ValueError):
            region_minimum(["#####", "#@#S#", "#####"])


class ExampleRegionTests(unittest.TestCase):
    def setUp(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = parse_input(example_path.read_text(encoding="utf-8"))
        self.regions = parse_regions(data)

    def test_three_example_regions(self) -> None:
        self.assertEqual(len(self.regions), 3)
        self.assertEqual([region_minimum(region) for region in self.regions], [28, 36, 48])


class ExampleTests(unittest.TestCase):
    @unittest.skipUnless(
        EXAMPLE_PART_1 is not None
        and Path(__file__).with_name("example.txt").is_file(),
        "Set EXAMPLE_PART_1 and provide example.txt first",
    )
    def test_part1_example(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = parse_input(example_path.read_text(encoding="utf-8"))
        self.assertEqual(solve_part1(data), EXAMPLE_PART_1)

    @unittest.skipUnless(
        EXAMPLE_PART_2 is not None
        and Path(__file__).with_name("example.txt").is_file(),
        "Set EXAMPLE_PART_2 and provide example.txt first",
    )
    def test_part2_example(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = parse_input(example_path.read_text(encoding="utf-8"))
        self.assertEqual(solve_part2(data), EXAMPLE_PART_2)


class ProductTests(unittest.TestCase):
    def test_multiplies_region_minima(self) -> None:
        data = [
            "#####",
            "#@.S#",
            "#####",
            "",
            "#####",
            "#@S.#",
            "#####",
        ]
        self.assertEqual(solve_part1(data), 2)

    def test_rejects_input_without_regions(self) -> None:
        with self.assertRaises(ValueError):
            solve_part1(["", ""])


class BroadcastTests(unittest.TestCase):
    def test_single_robot_corridor(self) -> None:
        self.assertEqual(broadcast_minimum(["#####", "#@.S#", "#####"]), 2)

    def test_independent_components_share_one_instruction_sequence(self) -> None:
        # Two separate corridors: both robots need exactly two rights.
        grid = [
            "#########",
            "#@.S#@.S#",
            "#########",
        ]
        self.assertEqual(broadcast_minimum(grid), 2)

    def test_rejects_component_with_two_robots(self) -> None:
        with self.assertRaises(ValueError):
            broadcast_minimum(["######", "#@@.S#", "######"])

    def test_ignores_components_without_robots_or_shelters(self) -> None:
        grid = [
            "#######",
            "#@.S#.#",
            "#######",
        ]
        self.assertEqual(broadcast_minimum(grid), 2)

    def test_region_without_robots_costs_nothing(self) -> None:
        self.assertEqual(broadcast_minimum(["###", "#.#", "###"]), 0)


class BroadcastExampleTests(unittest.TestCase):
    def setUp(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = parse_input(example_path.read_text(encoding="utf-8"))
        self.regions = parse_regions(data)

    def test_three_example_regions(self) -> None:
        self.assertEqual(
            [broadcast_minimum(region) for region in self.regions],
            [21, 16, 34],
        )


if __name__ == "__main__":
    unittest.main()
