"""Tests for the Day 08 solution."""

from pathlib import Path
import unittest

from .solution import (
    char_at,
    extend_seed,
    extract_password,
    parse_input,
    parse_parameters,
    solve_part1,
    solve_part2,
)


EXAMPLE_PART_1: int | str | None = "dceacbed"
EXAMPLE_PART_2: int | str | None = "edebcaac"


class ParseInputTests(unittest.TestCase):
    def test_preserves_lines_and_blank_lines(self) -> None:
        self.assertEqual(parse_input("first\n\nsecond\n"), ["first", "", "second"])

    def test_preserves_whitespace(self) -> None:
        self.assertEqual(parse_input("  value  \n"), ["  value  "])


class ParseParameterTests(unittest.TestCase):
    def test_reads_seed_start_and_length(self) -> None:
        data = [
            "Seed: abcde",
            "Password start: 60",
            "Password length: 8",
        ]
        self.assertEqual(parse_parameters(data), ("abcde", 60, 8))

    def test_ignores_blank_lines_and_surrounding_whitespace(self) -> None:
        data = [
            "",
            "  Seed: xyz  ",
            "",
            "Password start: 1",
            "Password length: 2",
            "",
        ]
        self.assertEqual(parse_parameters(data), ("xyz", 1, 2))


class ExtendSeedTests(unittest.TestCase):
    def test_step_one_appends_the_first_letter(self) -> None:
        self.assertEqual(extend_seed("abcde", 6), "abcdea")

    def test_step_two_appends_two_reversed_letters(self) -> None:
        self.assertEqual(extend_seed("abcde", 8), "abcdeacb")

    def test_step_three_matches_the_documented_example(self) -> None:
        self.assertEqual(extend_seed("abcde", 11), "abcdeacbedc")

    def test_step_four_matches_the_documented_example(self) -> None:
        self.assertEqual(extend_seed("abcde", 15), "abcdeacbedccaed")

    def test_returns_seed_when_already_long_enough(self) -> None:
        self.assertEqual(extend_seed("abcde", 5), "abcde")
        self.assertEqual(extend_seed("abcde", 1), "abcde")

    def test_extends_to_at_least_the_requested_length(self) -> None:
        result = extend_seed("abcde", 67)
        self.assertGreaterEqual(len(result), 67)
        self.assertTrue(
            result.startswith("abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccde")
        )


class CharAtTests(unittest.TestCase):
    def test_matches_every_position_of_a_materialized_extension(self) -> None:
        seed = "abcde"
        steps = 11
        materialized = extend_seed(seed, 71)

        self.assertEqual(len(materialized), 71)
        for position in range(len(materialized)):
            self.assertEqual(
                char_at(seed, steps, position),
                materialized[position],
                msg=f"position {position}",
            )

    def test_seed_only_generation(self) -> None:
        self.assertEqual(char_at("abcde", 0, 0), "a")
        self.assertEqual(char_at("abcde", 0, 4), "e")

    def test_rejects_negative_position(self) -> None:
        with self.assertRaises(ValueError):
            char_at("abcde", 0, -1)

    def test_rejects_position_beyond_the_extension(self) -> None:
        with self.assertRaises(ValueError):
            char_at("abcde", 1, 6)


class ExtractPasswordTests(unittest.TestCase):
    def test_uses_one_indexed_start(self) -> None:
        self.assertEqual(extract_password("abcdef", 1, 3), "abc")

    def test_documented_example(self) -> None:
        self.assertEqual(extract_password("abcde", 60, 8), "dceacbed")

    def test_reads_from_seed_without_extension_when_possible(self) -> None:
        self.assertEqual(extract_password("abcdef", 2, 4), "bcde")

    def test_efficient_path_matches_naive_extension(self) -> None:
        seed = "abcde"
        for start in (1, 5, 6, 20, 60, 67, 100):
            for length in (1, 3, 8):
                extended = extend_seed(seed, start + length - 1)
                expected = extended[start - 1 : start - 1 + length]
                self.assertEqual(
                    extract_password(seed, start, length),
                    expected,
                    msg=f"start={start} length={length}",
                )

    def test_rejects_zero_start(self) -> None:
        with self.assertRaises(ValueError):
            extract_password("abcdef", 0, 2)

    def test_rejects_zero_length(self) -> None:
        with self.assertRaises(ValueError):
            extract_password("abcdef", 1, 0)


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


class PartTwoTests(unittest.TestCase):
    def test_applies_the_offset_to_the_start(self) -> None:
        data = ["Seed: abcde", "Password start: 60", "Password length: 8"]
        expected = extract_password("abcde", 100_000_000_000_060, 8)
        self.assertEqual(solve_part2(data), expected)

    def test_large_start_matches_naive_extension(self) -> None:
        seed = "abcde"
        start = 1_000_000
        length = 6
        extended = extend_seed(seed, start + length - 1)
        self.assertEqual(
            extract_password(seed, start, length),
            extended[start - 1 : start - 1 + length],
        )


if __name__ == "__main__":
    unittest.main()
