"""Tests for the active Part One of the Day 05 solution."""

from pathlib import Path
import unittest

from . import solution


EXAMPLE_PART_1 = 4268
EXAMPLE_PART_2 = 35332647


class ParseInputTests(unittest.TestCase):
    """Input parsing handles common line endings."""

    def test_parses_crlf_lines(self) -> None:
        self.assertEqual(solution.parse_input("a\r\nb\r\n"), ["a", "b"])


class ParseButtonsTests(unittest.TestCase):
    """Button parsing accepts whitespace-separated input and all button forms."""

    def test_parses_multi_digit_button_forms(self) -> None:
        buttons = ["[12]", "[12->3]", "[*12]", "[/12]"]
        self.assertEqual(solution.parse_buttons(buttons), buttons)

    def test_parses_space_separated_buttons_and_blank_lines(self) -> None:
        data = ["[3] [*11] [/7]", "", "[1->8] [oct] [bksp]"]
        self.assertEqual(
            solution.parse_buttons(data),
            ["[3]", "[*11]", "[/7]", "[1->8]", "[oct]", "[bksp]"],
        )

    def test_parses_line_separated_buttons_with_crlf(self) -> None:
        data = ["[3]\r\n", "[*11]\r\n", "\r\n", "[/7]\r\n"]
        self.assertEqual(
            solution.parse_buttons(data),
            ["[3]", "[*11]", "[/7]"],
        )

    def test_rejects_invalid_button_text(self) -> None:
        with self.assertRaises(ValueError):
            solution.parse_buttons(["[not-a-button]"])


class ApplyButtonTests(unittest.TestCase):
    """Each button applies its stated numeric transformation."""

    def test_append_replaces_zero_and_appends_to_nonzero(self) -> None:
        self.assertEqual(solution.apply_button(0, "[3]"), 3)
        self.assertEqual(solution.apply_button(12, "[3]"), 123)

    def test_multi_digit_append_replaces_zero_and_appends(self) -> None:
        self.assertEqual(solution.apply_button(0, "[12]"), 12)
        self.assertEqual(solution.apply_button(3, "[12]"), 312)

    def test_multi_digit_replacement(self) -> None:
        self.assertEqual(solution.apply_button(1212, "[12->3]"), 33)

    def test_multi_digit_multiplication_and_division(self) -> None:
        self.assertEqual(solution.apply_button(2, "[*12]"), 24)
        self.assertEqual(solution.apply_button(25, "[/12]"), 2)

    def test_division_by_zero_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            solution.apply_button(12, "[/0]")

    def test_multiply_by_zero_and_eleven(self) -> None:
        self.assertEqual(solution.apply_button(123, "[*0]"), 0)
        self.assertEqual(solution.apply_button(0, "[*11]"), 0)
        self.assertEqual(solution.apply_button(123, "[*11]"), 1353)

    def test_appending_zero_to_nonzero(self) -> None:
        self.assertEqual(solution.apply_button(5, "[0]"), 50)

    def test_division_rounds_down(self) -> None:
        self.assertEqual(solution.apply_button(118, "[/7]"), 16)

    def test_replace_and_normalize_leading_zeroes(self) -> None:
        self.assertEqual(solution.apply_button(101, "[1->8]"), 808)
        self.assertEqual(solution.apply_button(101, "[1->0]"), 0)
        self.assertEqual(solution.apply_button(0, "[0->8]"), 8)

    def test_octal_conversion_can_be_applied_twice(self) -> None:
        once = solution.apply_button(123, "[oct]")
        self.assertEqual(once, 173)
        self.assertEqual(solution.apply_button(once, "[oct]"), 255)

    def test_backspace_handles_multiple_digits_single_digit_and_zero(self) -> None:
        self.assertEqual(solution.apply_button(26, "[bksp]"), 2)
        self.assertEqual(solution.apply_button(7, "[bksp]"), 0)
        self.assertEqual(solution.apply_button(0, "[bksp]"), 0)

    def test_rejects_invalid_button_text(self) -> None:
        with self.assertRaises(ValueError):
            solution.apply_button(12, "[invalid]")


class ReachableFrontiersTests(unittest.TestCase):
    """Reachability is reported separately for each exact press count."""

    def test_empty_buttons_have_empty_frontiers_after_start(self) -> None:
        self.assertEqual(
            solution.reachable_frontiers([], max_presses=2),
            [{0}, set(), set()],
        )

    def test_zero_presses_contains_only_the_start(self) -> None:
        self.assertEqual(
            solution.reachable_frontiers(["[9]"], max_presses=0),
            [{0}],
        )

    def test_single_button_frontiers_at_depths_zero_through_three(self) -> None:
        self.assertEqual(
            solution.reachable_frontiers(["[9]"], max_presses=3),
            [{0}, {9}, {99}, {999}],
        )

    def test_value_revisited_at_a_later_depth_is_kept(self) -> None:
        self.assertEqual(
            solution.reachable_frontiers(["[*0]"], max_presses=2),
            [{0}, {0}, {0}],
        )

    def test_duplicate_buttons_do_not_change_frontiers(self) -> None:
        self.assertEqual(
            solution.reachable_frontiers(["[9]", "[9]"], max_presses=3),
            solution.reachable_frontiers(["[9]"], max_presses=3),
        )

    def test_value_requiring_four_presses_is_excluded(self) -> None:
        frontiers = solution.reachable_frontiers(["[9]"], max_presses=3)
        self.assertNotIn(9999, set().union(*frontiers))


class SolvePart1Tests(unittest.TestCase):
    """Part One sums distinct values reachable in at most three presses."""

    def test_empty_buttons_total_is_zero(self) -> None:
        self.assertEqual(solution.solve_part1([]), 0)

    def test_part1_example(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = solution.parse_input(example_path.read_text(encoding="utf-8"))
        self.assertEqual(solution.solve_part1(data), EXAMPLE_PART_1)

    def test_synthetic_single_button_total(self) -> None:
        self.assertEqual(solution.solve_part1(["[9]"]), 1107)


class ReachableClosureTests(unittest.TestCase):
    """Part Two closure includes every value reachable within the display limit."""

    def test_single_append_button_reaches_all_repeated_nines(self) -> None:
        self.assertEqual(
            solution.reachable_closure(["[9]"]),
            {0, 9, 99, 999, 9999},
        )

    def test_multiplication_overflow_is_a_no_op(self) -> None:
        self.assertEqual(
            solution.reachable_closure(["[*2]"], start=4096),
            {4096, 8192},
        )

    def test_octal_overflow_is_a_no_op(self) -> None:
        self.assertEqual(
            solution.reachable_closure(["[oct]"], start=4096),
            {4096},
        )

    def test_append_overflow_is_a_no_op(self) -> None:
        self.assertEqual(
            solution.reachable_closure(["[99]"], start=100),
            {100},
        )

    def test_replacement_growth_is_a_no_op(self) -> None:
        self.assertEqual(
            solution.reachable_closure(["[1->11]"], start=1000),
            {1000},
        )

    def test_replacement_normalizes_leading_zeroes(self) -> None:
        self.assertEqual(
            solution.reachable_closure(["[1->0]"], start=105),
            {105, 5},
        )
        self.assertEqual(
            solution.reachable_closure(["[1->0]"], start=1),
            {1, 0},
        )

    def test_no_op_self_loops_terminate(self) -> None:
        self.assertEqual(
            solution.reachable_closure(["[*1]"], start=123),
            {123},
        )
        self.assertEqual(
            solution.reachable_closure(["[*0]"], start=123),
            {123, 0},
        )

    def test_empty_buttons_only_reach_the_start(self) -> None:
        self.assertEqual(solution.reachable_closure([]), {0})

    def test_closure_values_respect_the_four_digit_limit(self) -> None:
        buttons = solution.parse_buttons(
            solution.parse_input(
                Path(__file__).with_name("example.txt").read_text(
                    encoding="utf-8"
                )
            )
        )
        self.assertTrue(
            all(value <= 9999 for value in solution.reachable_closure(buttons))
        )

    def test_part_one_three_press_values_are_in_part_two_closure(self) -> None:
        buttons = solution.parse_buttons(
            solution.parse_input(
                Path(__file__).with_name("example.txt").read_text(
                    encoding="utf-8"
                )
            )
        )
        part_one_values = set().union(*solution.reachable_frontiers(buttons))
        self.assertLessEqual(
            part_one_values,
            solution.reachable_closure(buttons),
        )

    def test_duplicate_buttons_do_not_change_closure(self) -> None:
        self.assertEqual(
            solution.reachable_closure(["[9]", "[9]"]),
            solution.reachable_closure(["[9]"]),
        )


class SolvePart2Tests(unittest.TestCase):
    """Part Two sums distinct values reachable with any number of presses."""

    def test_empty_buttons_total_is_zero(self) -> None:
        self.assertEqual(solution.solve_part2([]), 0)

    def test_synthetic_single_button_total(self) -> None:
        self.assertEqual(solution.solve_part2(["[9]"]), 11106)

    def test_part_two_example(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = solution.parse_input(example_path.read_text(encoding="utf-8"))
        self.assertEqual(solution.solve_part2(data), EXAMPLE_PART_2)


if __name__ == "__main__":
    unittest.main()
