"""Tests for scripts/aoc.py. Network access is mocked in all fetch tests."""

from __future__ import annotations

import argparse
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

from scripts.aoc import (
    AocError,
    create_scaffold,
    create_tasks,
    fetch_input,
    fetch_puzzle,
    load_session,
    parse_day,
    parse_puzzle_html,
    parse_puzzle_parts,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = PROJECT_ROOT / "templates" / "day"

PUZZLE_HTML = """<!doctype html>
<html><body><main>
<article class="day-desc">
<h2>--- Day 1: Test Puzzle ---</h2>
<p>Use <code>x</code> &amp; y.</p>
<pre><code>abc
123
</code></pre>
<p>Expected <code>6</code>.</p>
</article>
<article class="day-details">
<h2>--- Part Two ---</h2>
<p>Second part.</p>
<pre><code>xyz
</code></pre>
</article>
</main></body></html>
"""

PART_ONE_HTML = """<!doctype html>
<html><body><main>
<article class="day-desc">
<h2>--- Day 1: Test Puzzle ---</h2>
<p>Use <code>x</code> &amp; y.</p>
<pre><code>abc
123
</code></pre>
<p>Expected <code>6</code>.</p>
</article>
</main></body></html>
"""


class DayParsingTests(unittest.TestCase):
    def test_accepts_valid_days(self) -> None:
        self.assertEqual(parse_day("1"), 1)
        self.assertEqual(parse_day("25"), 25)

    def test_rejects_invalid_days(self) -> None:
        for value in ("0", "26", "-1", "one"):
            with self.subTest(value=value), self.assertRaises(argparse.ArgumentTypeError):
                parse_day(value)


class PuzzleParsingTests(unittest.TestCase):
    def test_extracts_markdown_and_first_example(self) -> None:
        puzzle, example = parse_puzzle_html(PUZZLE_HTML, 1)

        self.assertTrue(puzzle.startswith("# Day 1: Test Puzzle\n"))
        self.assertIn("## Part One", puzzle)
        self.assertIn("Use `x` & y.", puzzle)
        self.assertIn("## Part Two", puzzle)
        self.assertIn("```text\nabc\n123\n```", puzzle)
        self.assertEqual(example, "abc\n123\n")

    def test_splits_available_parts_and_examples(self) -> None:
        parts = parse_puzzle_parts(PUZZLE_HTML, 1)

        self.assertEqual([part.number for part in parts], [1, 2])
        self.assertEqual(parts[0].heading, "Part One")
        self.assertEqual(parts[0].example, "abc\n123\n")
        self.assertEqual(parts[1].heading, "Part Two")
        self.assertEqual(parts[1].example, "xyz\n")

    def test_rejects_pages_without_puzzle_articles(self) -> None:
        with self.assertRaises(AocError):
            parse_puzzle_html("<html><body>Login required</body></html>", 1)


class SessionTests(unittest.TestCase):
    def test_reads_session_from_dotenv(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            env_path = Path(temporary) / ".env"
            env_path.write_text(
                "# local secrets\n"
                "export AOC_SESSION='abc123'\n",
                encoding="utf-8",
            )
            self.assertEqual(load_session(env_path, environ={}), "abc123")

    def test_environment_overrides_dotenv(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            env_path = Path(temporary) / ".env"
            env_path.write_text("AOC_SESSION=file-token\n", encoding="utf-8")
            self.assertEqual(
                load_session(env_path, environ={"AOC_SESSION": "env-token"}),
                "env-token",
            )

    def test_missing_session_has_clear_error(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            env_path = Path(temporary) / ".env"
            with self.assertRaises(AocError):
                load_session(env_path, environ={})

    def test_rejects_unterminated_quote(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            env_path = Path(temporary) / ".env"
            env_path.write_text("AOC_SESSION='abc123\n", encoding="utf-8")
            with self.assertRaises(AocError):
                load_session(env_path, environ={})


class ScaffoldTests(unittest.TestCase):
    def test_creates_rendered_day_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            created = create_scaffold(root, 2, template_dir=TEMPLATE_DIR)

            self.assertEqual(len(created), 5)
            self.assertIn("# Day 02", (root / "day02" / "puzzle.md").read_text())
            self.assertIn("Day 02", (root / "day02" / "solution.py").read_text())

    def test_preserves_existing_user_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            create_scaffold(root, 2, template_dir=TEMPLATE_DIR)
            solution = root / "day02" / "solution.py"
            solution.write_text("# user implementation\n", encoding="utf-8")

            created = create_scaffold(root, 2, template_dir=TEMPLATE_DIR)

            self.assertEqual(created, [])
            self.assertEqual(solution.read_text(encoding="utf-8"), "# user implementation\n")


class FetchPuzzleTests(unittest.TestCase):
    @staticmethod
    def response(payload: bytes) -> MagicMock:
        response = MagicMock()
        response.read.return_value = payload
        response.__enter__.return_value = response
        return response

    def test_downloads_puzzle_and_example(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with patch(
                "scripts.aoc.urlopen",
                return_value=self.response(PUZZLE_HTML.encode("utf-8")),
            ) as request:
                puzzle_path, example_path, downloaded = fetch_puzzle(root, 1, "secret-token")

            self.assertTrue(downloaded)
            self.assertEqual(puzzle_path, root / "day01" / "puzzle.md")
            self.assertEqual(example_path, root / "day01" / "example.txt")
            self.assertIn("# Day 1: Test Puzzle", puzzle_path.read_text(encoding="utf-8"))
            self.assertNotIn("## Part Two", puzzle_path.read_text(encoding="utf-8"))
            self.assertEqual(example_path.read_text(encoding="utf-8"), "abc\n123\n")
            called_request = request.call_args.args[0]
            self.assertEqual(called_request.get_header("Cookie"), "session=secret-token")

    def test_downloads_part2_separately(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            day_dir = root / "day01"
            day_dir.mkdir()
            (day_dir / "puzzle.md").write_text(
                "# Day 01\n\n## Part One\n\nPart one text.\n",
                encoding="utf-8",
            )
            (day_dir / "example.txt").write_text("abc\n123\n", encoding="utf-8")
            with patch(
                "scripts.aoc.urlopen",
                return_value=self.response(PUZZLE_HTML.encode("utf-8")),
            ):
                puzzle_path, example_path, downloaded = fetch_puzzle(
                    root,
                    1,
                    "secret-token",
                    force=True,
                    part=2,
                )

            self.assertTrue(downloaded)
            puzzle = puzzle_path.read_text(encoding="utf-8")
            self.assertIn("## Part One", puzzle)
            self.assertIn("## Part Two", puzzle)
            self.assertEqual(example_path.read_text(encoding="utf-8"), "abc\n123\n")

    def test_part2_is_not_downloaded_twice(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            day_dir = root / "day01"
            day_dir.mkdir()
            (day_dir / "puzzle.md").write_text(
                "# Day 01\n\n## Part One\n\nPart one text.\n",
                encoding="utf-8",
            )
            (day_dir / "example.txt").write_text("abc\n123\n", encoding="utf-8")

            with patch(
                "scripts.aoc.urlopen",
                return_value=self.response(PUZZLE_HTML.encode("utf-8")),
            ):
                _, _, first = fetch_puzzle(root, 1, "secret-token", force=True, part=2)
                _, _, second = fetch_puzzle(root, 1, "secret-token", force=True, part=2)

            self.assertTrue(first)
            self.assertFalse(second)
            puzzle = (day_dir / "puzzle.md").read_text(encoding="utf-8")
            self.assertEqual(puzzle.count("## Part Two"), 1)

    def test_reports_when_part2_is_still_locked(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with patch(
                "scripts.aoc.urlopen",
                return_value=self.response(PART_ONE_HTML.encode("utf-8")),
            ):
                with self.assertRaises(AocError):
                    fetch_puzzle(root, 1, "secret-token", force=True, part=2)

            self.assertFalse((root / "day01" / "puzzle.md").exists())

    def test_keeps_existing_real_content(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            day_dir = root / "day01"
            day_dir.mkdir()
            puzzle_path = day_dir / "puzzle.md"
            example_path = day_dir / "example.txt"
            puzzle_path.write_text("# Existing puzzle\n", encoding="utf-8")
            example_path.write_text("existing example\n", encoding="utf-8")

            with patch("scripts.aoc.urlopen") as request:
                _, _, downloaded = fetch_puzzle(root, 1, "secret-token")

            self.assertFalse(downloaded)
            self.assertEqual(puzzle_path.read_text(encoding="utf-8"), "# Existing puzzle\n")
            self.assertEqual(
                example_path.read_text(encoding="utf-8"), "existing example\n"
            )
            request.assert_not_called()

    def test_replaces_placeholder_content(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            day_dir = root / "day01"
            day_dir.mkdir()
            puzzle_path = day_dir / "puzzle.md"
            example_path = day_dir / "example.txt"
            puzzle_path.write_text(
                "# Day 01\n\n> Fill in today's puzzle statement.\n",
                encoding="utf-8",
            )
            example_path.write_text("", encoding="utf-8")

            with patch(
                "scripts.aoc.urlopen",
                return_value=self.response(PUZZLE_HTML.encode("utf-8")),
            ):
                _, _, downloaded = fetch_puzzle(root, 1, "secret-token")

            self.assertTrue(downloaded)
            self.assertIn("# Day 1: Test Puzzle", puzzle_path.read_text(encoding="utf-8"))
            self.assertEqual(example_path.read_text(encoding="utf-8"), "abc\n123\n")

    def test_force_replaces_real_content(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            day_dir = root / "day01"
            day_dir.mkdir()
            puzzle_path = day_dir / "puzzle.md"
            example_path = day_dir / "example.txt"
            puzzle_path.write_text("# Existing puzzle\n", encoding="utf-8")
            example_path.write_text("existing example\n", encoding="utf-8")

            with patch(
                "scripts.aoc.urlopen",
                return_value=self.response(PUZZLE_HTML.encode("utf-8")),
            ):
                _, _, downloaded = fetch_puzzle(root, 1, "secret-token", force=True)

            self.assertTrue(downloaded)
            self.assertIn("# Day 1: Test Puzzle", puzzle_path.read_text(encoding="utf-8"))
            self.assertEqual(example_path.read_text(encoding="utf-8"), "abc\n123\n")


class FetchInputTests(unittest.TestCase):
    @staticmethod
    def response(payload: bytes) -> MagicMock:
        response = MagicMock()
        response.read.return_value = payload
        response.__enter__.return_value = response
        return response

    def test_downloads_and_writes_input(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with patch("scripts.aoc.urlopen", return_value=self.response(b"1\n2\n")) as request:
                target, downloaded = fetch_input(root, 3, "secret-token")

            self.assertTrue(downloaded)
            self.assertEqual(target, root / "day03" / "input.txt")
            self.assertEqual(target.read_bytes(), b"1\n2\n")
            called_request = request.call_args.args[0]
            self.assertEqual(called_request.get_header("Cookie"), "session=secret-token")

    def test_keeps_existing_nonempty_input(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            target = root / "day03" / "input.txt"
            target.parent.mkdir()
            target.write_bytes(b"original\n")

            with patch("scripts.aoc.urlopen") as request:
                returned, downloaded = fetch_input(root, 3, "secret-token")

            self.assertEqual(returned, target)
            self.assertFalse(downloaded)
            self.assertEqual(target.read_bytes(), b"original\n")
            request.assert_not_called()

    def test_force_replaces_existing_input(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            target = root / "day03" / "input.txt"
            target.parent.mkdir()
            target.write_bytes(b"original\n")

            with patch("scripts.aoc.urlopen", return_value=self.response(b"new\n")):
                _, downloaded = fetch_input(root, 3, "secret-token", force=True)

            self.assertTrue(downloaded)
            self.assertEqual(target.read_bytes(), b"new\n")

    def test_rejects_html_login_response(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with patch(
                "scripts.aoc.urlopen",
                return_value=self.response(b"<!doctype html><html>login</html>"),
            ):
                with self.assertRaises(AocError):
                    fetch_input(root, 3, "bad-token")

            self.assertFalse((root / "day03" / "input.txt").exists())

    def test_reports_http_errors(self) -> None:
        error = HTTPError("https://adventofcode.com", 404, "Not Found", {}, None)
        with tempfile.TemporaryDirectory() as temporary:
            with patch("scripts.aoc.urlopen", side_effect=error):
                with self.assertRaises(AocError):
                    fetch_input(Path(temporary), 3, "secret-token")

    def test_reports_network_errors(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            with patch("scripts.aoc.urlopen", side_effect=URLError("offline")):
                with self.assertRaises(AocError):
                    fetch_input(Path(temporary), 3, "secret-token")


class TaskTests(unittest.TestCase):
    def test_creates_part1_tasks(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            day_dir = root / "day04"
            day_dir.mkdir()
            (day_dir / "puzzle.md").write_text(
                "# Day 04\n\n## Part One\n\nReal puzzle text.\n",
                encoding="utf-8",
            )

            created = create_tasks(root, 4)

            self.assertEqual(len(created), 5)
            self.assertIn("day04/puzzle.md", created[0].read_text(encoding="utf-8"))
            self.assertTrue((day_dir / "tasks" / "part1" / "04-part1.md").is_file())
            self.assertTrue((day_dir / "tasks" / "part1" / "06-review.md").is_file())
            self.assertFalse((day_dir / "tasks" / "part1" / "05-part2.md").exists())

    def test_creates_part2_tasks_without_overwriting_part1(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            day_dir = root / "day04"
            day_dir.mkdir()
            puzzle_path = day_dir / "puzzle.md"
            puzzle_path.write_text(
                "# Day 04\n\n## Part One\n\nReal puzzle text.\n",
                encoding="utf-8",
            )
            create_tasks(root, 4)
            puzzle_path.write_text(
                "# Day 04\n\n## Part Two\n\nSecond puzzle text.\n",
                encoding="utf-8",
            )

            created = create_tasks(root, 4)

            self.assertEqual(len(created), 5)
            self.assertTrue((day_dir / "tasks" / "part1" / "04-part1.md").is_file())
            self.assertTrue((day_dir / "tasks" / "part2" / "05-part2.md").is_file())
            self.assertFalse((day_dir / "tasks" / "part2" / "04-part1.md").exists())

    def test_requires_real_puzzle_statement(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            day_dir = root / "day04"
            day_dir.mkdir()
            (day_dir / "puzzle.md").write_text(
                "# Day 04\n\n> Fill in today's puzzle statement.\n",
                encoding="utf-8",
            )

            with self.assertRaises(AocError):
                create_tasks(root, 4)

    def test_preserves_tasks_unless_forced(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            day_dir = root / "day04"
            day_dir.mkdir()
            (day_dir / "puzzle.md").write_text(
                "# Day 04\n\n## Part One\n\nReal puzzle text.\n",
                encoding="utf-8",
            )
            create_tasks(root, 4)
            task = day_dir / "tasks" / "part1" / "01-analyze.md"
            task.write_text("# user edits\n", encoding="utf-8")

            self.assertEqual(create_tasks(root, 4), [])
            self.assertEqual(task.read_text(encoding="utf-8"), "# user edits\n")

            create_tasks(root, 4, force=True)
            self.assertIn("Day 04", task.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
