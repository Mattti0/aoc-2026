"""Tests for the Day 07 Part One solution."""

from pathlib import Path
import unittest

from .solution import parse_input, resolve_locations, solve_part1, solve_part2


EXAMPLE_PART_1 = "10185,13797"


class ExampleTests(unittest.TestCase):
    def test_part1_example(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = parse_input(example_path.read_text(encoding="utf-8"))
        self.assertEqual(solve_part1(data), EXAMPLE_PART_1)


class ParsingAndResolutionTests(unittest.TestCase):
    def test_parses_absolute_location(self) -> None:
        self.assertEqual(solve_part1(["SHOVEL is at 12,34"]), "12,34")

    def test_parses_offset_location(self) -> None:
        self.assertEqual(
            solve_part1(["BASE is at 10,20", "SHOVEL is +3,-4 from BASE"]),
            "13,16",
        )

    def test_parses_midpoint_location(self) -> None:
        self.assertEqual(
            solve_part1(
                [
                    "LEFT is at 2,4",
                    "RIGHT is at 8,10",
                    "SHOVEL is between LEFT and RIGHT",
                ]
            ),
            "5,7",
        )

    def test_accepts_negative_and_plus_signed_numbers(self) -> None:
        self.assertEqual(
            solve_part1(
                [
                    "BASE is at -10,+20",
                    "SHOVEL is +3,-4 from BASE",
                ]
            ),
            "-7,16",
        )

    def test_ignores_blank_lines(self) -> None:
        self.assertEqual(
            solve_part1(["", "SHOVEL is at 1,2", "   ", ""]),
            "1,2",
        )

    def test_rejects_malformed_line(self) -> None:
        with self.assertRaises(ValueError):
            solve_part1(["SHOVEL lives at 1,2"])

    def test_formats_coordinates_without_spaces(self) -> None:
        self.assertEqual(solve_part1(["SHOVEL is at -12,+34"]), "-12,34")


class PropagationTests(unittest.TestCase):
    def test_offset_propagates_backwards_to_the_base(self) -> None:
        known = resolve_locations(
            ["SHOVEL is at 13,16", "SHOVEL is +3,-4 from BASE"]
        )
        self.assertEqual(known["BASE"], (10, 20))

    def test_midpoint_propagates_backwards_to_a_missing_endpoint(self) -> None:
        known = resolve_locations(
            [
                "SHOVEL is at 5,7",
                "SHOVEL is between LEFT and RIGHT",
                "LEFT is at 2,4",
            ]
        )
        self.assertEqual(known["RIGHT"], (8, 10))

    def test_midpoint_handles_negative_coordinates(self) -> None:
        self.assertEqual(
            solve_part1(
                [
                    "LEFT is at -4,-8",
                    "RIGHT is at 2,4",
                    "SHOVEL is between LEFT and RIGHT",
                ]
            ),
            "-1,-2",
        )

    def test_midpoint_handles_identical_points(self) -> None:
        self.assertEqual(
            solve_part1(
                [
                    "POINT is at -5,7",
                    "SHOVEL is between POINT and POINT",
                ]
            ),
            "-5,7",
        )

    def test_rejects_midpoint_with_odd_coordinate_sum(self) -> None:
        with self.assertRaises(ValueError):
            solve_part1(
                [
                    "LEFT is at 0,0",
                    "RIGHT is at 1,2",
                    "SHOVEL is between LEFT and RIGHT",
                ]
            )

    def test_resolves_diamond_with_shared_dependency(self) -> None:
        self.assertEqual(
            solve_part1(
                [
                    "BASE is at 10,20",
                    "LEFT is +2,+4 from BASE",
                    "RIGHT is +4,+2 from BASE",
                    "SHOVEL is between LEFT and RIGHT",
                ]
            ),
            "13,23",
        )

    def test_repeated_consistent_definitions_are_accepted(self) -> None:
        self.assertEqual(
            solve_part1(
                [
                    "BASE is at 10,20",
                    "OTHER is at 7,16",
                    "BASE is +3,+4 from OTHER",
                    "SHOVEL is +0,+0 from BASE",
                ]
            ),
            "10,20",
        )

    def test_identical_repeated_absolute_definition_is_accepted(self) -> None:
        self.assertEqual(
            solve_part1(["SHOVEL is at 1,2", "SHOVEL is at 1,2"]),
            "1,2",
        )

    def test_rejects_conflicting_repeated_absolute_definition(self) -> None:
        with self.assertRaises(ValueError):
            solve_part1(
                [
                    "BASE is at 10,20",
                    "BASE is at 11,20",
                    "SHOVEL is +0,+0 from BASE",
                ]
            )

    def test_rejects_conflicting_offset_definitions(self) -> None:
        with self.assertRaises(ValueError):
            solve_part1(
                [
                    "BASE is at 10,20",
                    "OTHER is +5,+5 from BASE",
                    "OTHER is +6,+5 from BASE",
                    "SHOVEL is +0,+0 from OTHER",
                ]
            )

    def test_resolves_reverse_ordered_chain_with_repeated_passes(self) -> None:
        data = [
            "SHOVEL is +1,+0 from D",
            "D is +1,+0 from C",
            "C is +1,+0 from B",
            "B is +1,+0 from A",
            "A is at 0,0",
        ]
        self.assertEqual(solve_part1(data), "4,0")

    def test_resolves_long_chain_without_recursion(self) -> None:
        def name_for(index: int) -> str:
            letters = ""
            index += 1
            while index:
                index, remainder = divmod(index - 1, 26)
                letters = chr(ord("A") + remainder) + letters
            return "N" + letters

        previous = name_for(0)
        definitions = [f"{previous} is at 0,0"]
        for index in range(1, 1500):
            current = name_for(index)
            definitions.append(f"{current} is +1,+0 from {previous}")
            previous = current
        definitions.append(f"SHOVEL is +1,+0 from {previous}")

        self.assertEqual(solve_part1(definitions), "1500,0")


class MissingAndDecoyTests(unittest.TestCase):
    def test_ignores_unrelated_dangling_reference(self) -> None:
        self.assertEqual(
            solve_part1(
                [
                    "SHOVEL is at 1,2",
                    "UNUSED is +3,+4 from MISSING",
                ]
            ),
            "1,2",
        )

    def test_ignores_unrelated_conflicting_component(self) -> None:
        self.assertEqual(
            solve_part1(
                [
                    "SHOVEL is at 1,2",
                    "UNUSED is at 3,4",
                    "UNUSED is at 5,6",
                ]
            ),
            "1,2",
        )

    def test_rejects_missing_shovel(self) -> None:
        with self.assertRaises(ValueError):
            solve_part1(["OTHER is at 1,2"])

    def test_rejects_missing_dependency_on_shovel_path(self) -> None:
        with self.assertRaises(ValueError):
            solve_part1(["SHOVEL is +1,+2 from UNKNOWN"])

    def test_rejects_missing_midpoint_dependency(self) -> None:
        with self.assertRaises(ValueError):
            solve_part1(["KNOWN is at 1,2", "SHOVEL is between KNOWN and ABSENT"])

    def test_rejects_cycle_without_absolute_anchor(self) -> None:
        with self.assertRaises(ValueError):
            solve_part1(
                [
                    "SHOVEL is +1,+2 from OTHER",
                    "OTHER is +3,+4 from SHOVEL",
                ]
            )


class PartTwoTests(unittest.TestCase):
    def test_example_has_no_x_location(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = parse_input(example_path.read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):
            solve_part2(data)

    def test_cycle_implies_x_equals_a_known_location(self) -> None:
        # The two midpoint equations share A and B, so X and C are equal.
        # Simple forward/backward propagation cannot derive that automatically.
        data = [
            "BASE is at 10,10",
            "C is +3,+4 from BASE",
            "A is between X and B",
            "A is between C and B",
        ]
        self.assertEqual(solve_part2(data), "13,14")

    def test_underdetermined_x_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            solve_part2(["A is between X and B"])

    def test_inconsistent_cycle_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            solve_part2(
                [
                    "A is between X and B",
                    "A is between C and B",
                    "C is at 0,0",
                    "X is at 1,1",
                ]
            )

    def test_missing_target_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            solve_part2(["A is at 1,2"], target="X")


if __name__ == "__main__":
    unittest.main()
