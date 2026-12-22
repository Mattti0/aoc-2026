"""Tests for the Day 11 solution."""

from pathlib import Path
import unittest

from .solution import (
    count_preimages,
    parse_instruction,
    parse_input,
    parse_program,
    run_program,
    solve_part1,
    solve_part2,
)


# Fill these with the expected answers from the puzzle statement.
EXAMPLE_PART_1: int | str | None = 3545
EXAMPLE_PART_2: int | str | None = 40


class ParseInputTests(unittest.TestCase):
    def test_preserves_lines_and_blank_lines(self) -> None:
        self.assertEqual(parse_input("first\n\nsecond\n"), ["first", "", "second"])

    def test_preserves_whitespace(self) -> None:
        self.assertEqual(parse_input("  value  \n"), ["  value  "])


class ParseInstructionTests(unittest.TestCase):
    def test_add(self) -> None:
        self.assertEqual(parse_instruction("acc = acc + 48"), ("add", 48, None))

    def test_subtract(self) -> None:
        self.assertEqual(parse_instruction("acc = 1538 - acc"), ("sub", 1538, None))

    def test_add_with_less_than_condition(self) -> None:
        self.assertEqual(
            parse_instruction("acc = acc + -3 if acc < 10"),
            ("add", -3, ("<", 10)),
        )

    def test_subtract_with_greater_than_condition(self) -> None:
        self.assertEqual(
            parse_instruction("acc = 93 - acc if acc > -5"),
            ("sub", 93, (">", -5)),
        )

    def test_rejects_invalid_instruction(self) -> None:
        with self.assertRaises(ValueError):
            parse_instruction("acc = acc * 2")


class RunProgramTests(unittest.TestCase):
    def test_unconditional_add_and_subtract(self) -> None:
        program = [
            parse_instruction("acc = acc + 5"),
            parse_instruction("acc = 20 - acc"),
        ]
        self.assertEqual(run_program(program, 11), 4)

    def test_conditions_skip_or_execute(self) -> None:
        program = [
            parse_instruction("acc = acc + 10 if acc < 10"),
            parse_instruction("acc = acc + 10 if acc > 10"),
            parse_instruction("acc = acc + 10 if acc < 10"),
        ]
        self.assertEqual(run_program(program, 5), 25)

    def test_equality_is_not_less_or_greater(self) -> None:
        program = [
            parse_instruction("acc = acc + 1 if acc < 5"),
            parse_instruction("acc = acc + 2 if acc > 5"),
        ]
        self.assertEqual(run_program(program, 5), 5)


class CountPreimagesTests(unittest.TestCase):
    def test_unconditional_add_has_one_preimage(self) -> None:
        program = parse_program(["acc = acc + 5"])
        self.assertEqual(count_preimages(program, 2026), 1)

    def test_conditional_add_can_create_two_preimages(self) -> None:
        program = parse_program(["acc = acc + 10 if acc < 20"])
        self.assertEqual(count_preimages(program, 25), 2)

    def test_conditional_reflection_can_create_two_preimages(self) -> None:
        program = parse_program(["acc = 100 - acc if acc > 50"])
        self.assertEqual(count_preimages(program, 40), 2)

    def test_conditional_reflection_can_have_no_preimages(self) -> None:
        program = parse_program(["acc = 100 - acc if acc > 50"])
        self.assertEqual(count_preimages(program, 80), 0)

    def test_example_preimages_match_statement(self) -> None:
        data = parse_input(Path(__file__).with_name("example.txt").read_text(encoding="utf-8"))
        self.assertEqual(count_preimages(parse_program(data), 2026), 40)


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


class SyntheticExampleTests(unittest.TestCase):
    def test_part1_starts_from_item_2026(self) -> None:
        data = ["acc = acc + 1", "acc = 2030 - acc"]
        self.assertEqual(solve_part1(data), 3)

    def test_blank_lines_are_ignored(self) -> None:
        data = ["acc = acc + 1", "", "acc = acc + 2"]
        self.assertEqual(solve_part1(data), 2029)


if __name__ == "__main__":
    unittest.main()
