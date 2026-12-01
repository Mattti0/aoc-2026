"""Shared command-line tools for Advent of Code 2026."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from html.parser import HTMLParser
import os
from pathlib import Path
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


AOC_YEAR = 2026
AOC_BASE_URL = f"https://adventofcode.com/{AOC_YEAR}"
REQUEST_TIMEOUT_SECONDS = 30
USER_AGENT = "aoc-2026-agentic-workflow/0.1"

TEMPLATE_FILES = (
    "__init__.py",
    "puzzle.md",
    "example.txt",
    "solution.py",
    "test_solution.py",
)

TASK_FILES = {
    "01-analyze.md": """# Day {day:02d} — Analyze Part {part}

> Read `day{day:02d}/puzzle.md` and `day{day:02d}/example.txt`.
> Do not search the web for a solution and do not implement code yet.
>
> Summarize the active part in your own words. Identify the input, requested
> output, and any ambiguities. List edge cases that the tests need to cover.
""",
    "02-plan.md": """# Day {day:02d} — Plan Part {part}

> Read `day{day:02d}/puzzle.md`, `day{day:02d}/example.txt`, and the current
> `day{day:02d}/solution.py`.
>
> Propose a small-function implementation plan for Part {part}. Describe data
> structures, algorithms, and test cases. Do not write the solution code yet.
""",
    "03-tests.md": """# Day {day:02d} — Tests first for Part {part}

> Update `day{day:02d}/test_solution.py` with the expected Part {part} example
> answer in `EXAMPLE_PART_{part}`. Add edge-case tests where useful.
>
> Include at least one synthetic example test with a known expected answer, because
> `example.txt` may be unavailable in CI due to Advent of Code redistribution
> restrictions.
>
> Run `python -m pytest day{day:02d} -q`. Do not implement the active part's
> solver yet.
""",
    "06-review.md": """# Day {day:02d} — Review Part {part}

> Review `day{day:02d}/solution.py` and `day{day:02d}/test_solution.py` against
> the active Part {part} puzzle statement. Look for edge cases, duplication, and
> unclear names.
>
> Run `python -m pytest -q`. If the personal `day{day:02d}/input.txt` is present,
> also run `python day{day:02d}/solution.py`.
>
> Report changed files, test results, and the Part {part} answer. Do not commit
> or push without an explicit request.
""",
}

PART_TASK_FILES = {
    1: {
        "04-part1.md": """# Day {day:02d} — Implement Part 1

> Implement only `solve_part1` in `day{day:02d}/solution.py`. Keep the logic in
> pure, testable functions and do not modify `input.txt`.
>
> Run `python -m pytest day{day:02d} -q` and fix any failures. Do not implement
> Part 2 yet.
""",
    },
    2: {
        "05-part2.md": """# Day {day:02d} — Implement Part 2

> Implement `solve_part2` in `day{day:02d}/solution.py` while preserving the
> working Part 1 solution. Add Part 2 tests where useful.
>
> Run `python -m pytest day{day:02d} -q` and fix any failures.
""",
    },
}


class AocError(Exception):
    """An expected command-line or Advent of Code error."""


class PuzzleHtmlParser(HTMLParser):
    """Extract text and code blocks from Advent of Code puzzle articles."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.articles: list[list[tuple[str, str]]] = []
        self._current_article: list[tuple[str, str]] | None = None
        self._capture_tag: str | None = None
        self._capture_parts: list[str] = []
        self._inline_code = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        classes = set((attributes.get("class") or "").split())
        if tag == "article" and classes & {"day-desc", "day-details"}:
            self._current_article = []
            return

        if self._current_article is None:
            return

        if tag in {"h2", "p", "pre", "li"} and self._capture_tag is None:
            self._capture_tag = tag
            self._capture_parts = []
        elif tag == "code" and self._capture_tag not in {None, "pre"}:
            self._capture_parts.append("`")
            self._inline_code = True
        elif tag == "br" and self._capture_tag is not None:
            self._capture_parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if self._current_article is None:
            return

        if tag == "code" and self._inline_code:
            self._capture_parts.append("`")
            self._inline_code = False
            return

        if tag == "article":
            if self._capture_tag is not None:
                self._finish_capture()
            self.articles.append(self._current_article)
            self._current_article = None
            return

        if tag == self._capture_tag:
            self._finish_capture()

    def handle_data(self, data: str) -> None:
        if self._current_article is not None and self._capture_tag is not None:
            self._capture_parts.append(data)

    def _finish_capture(self) -> None:
        if self._current_article is None or self._capture_tag is None:
            return
        self._current_article.append((self._capture_tag, "".join(self._capture_parts)))
        self._capture_tag = None
        self._capture_parts = []
        self._inline_code = False


def _normalize_inline_text(text: str) -> str:
    return " ".join(text.split())


def _clean_heading(text: str) -> str:
    heading = text.strip()
    if heading.startswith("---") and heading.endswith("---"):
        heading = heading[3:-3].strip()
    return heading


@dataclass(frozen=True)
class PuzzlePart:
    """One unlocked Advent of Code puzzle part."""

    number: int
    title: str
    heading: str
    body: str
    example: str

    def render(self) -> str:
        return f"# {self.title}\n\n## {self.heading}\n\n{self.body}\n"


def parse_puzzle_parts(html: str, day: int) -> list[PuzzlePart]:
    """Convert AoC Day HTML into separately addressable puzzle parts."""
    parser = PuzzleHtmlParser()
    parser.feed(html)
    parser.close()

    if not parser.articles:
        raise AocError(
            "Could not find puzzle articles on the Advent of Code page. "
            "Check that the day has been released and the session is valid."
        )

    title = f"Day {day:02d}"
    parts: list[PuzzlePart] = []

    for article_index, blocks in enumerate(parser.articles):
        heading_index = next(
            (index for index, (tag, _) in enumerate(blocks) if tag == "h2"),
            None,
        )
        heading = (
            _clean_heading(blocks[heading_index][1])
            if heading_index is not None
            else ""
        )

        if article_index == 0:
            if heading.startswith("Day "):
                title = heading
                blocks = [
                    block
                    for index, block in enumerate(blocks)
                    if index != heading_index
                ]
                heading = "Part One"
            elif not heading:
                heading = "Part One"
        elif not heading:
            heading = f"Part {article_index + 1}"

        body: list[str] = []
        example = ""
        for tag, text in blocks:
            if tag == "pre":
                code = text.strip("\n")
                if not example:
                    example = code
                body.append(f"```text\n{code}\n```")
            elif tag == "li":
                body.append(f"- {_normalize_inline_text(text)}")
            elif tag == "h2":
                body.append(f"## {_clean_heading(text)}")
            else:
                normalized = _normalize_inline_text(text)
                if normalized:
                    body.append(normalized)

        parts.append(
            PuzzlePart(
                number=article_index + 1,
                title=title,
                heading=heading,
                body="\n\n".join(body),
                example=f"{example}\n" if example else "",
            )
        )

    return parts


def parse_puzzle_html(html: str, day: int) -> tuple[str, str]:
    """Convert all available AoC parts into combined markdown and the first example."""
    parts = parse_puzzle_parts(html, day)
    first = parts[0]
    sections = [first.render()]
    sections.extend(f"## {part.heading}\n\n{part.body}" for part in parts[1:])
    return "\n\n".join(sections) + "\n", first.example


def project_root() -> Path:
    """Return the repository root regardless of the current directory."""
    return Path(__file__).resolve().parents[1]


def parse_day(value: str) -> int:
    """Parse and validate an Advent of Code day number."""
    try:
        day = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("day must be an integer from 1 to 25") from exc

    if not 1 <= day <= 25:
        raise argparse.ArgumentTypeError("day must be an integer from 1 to 25")
    return day


def day_directory(root: Path, day: int) -> Path:
    """Return the canonical directory name for a day."""
    if not 1 <= day <= 25:
        raise AocError("day must be between 1 and 25")
    return root / f"day{day:02d}"


def _parse_env_value(raw_value: str) -> str:
    value = raw_value.strip()
    if not value:
        return ""

    if value[0] in {"'", '"'}:
        quote = value[0]
        closing_quote = value.find(quote, 1)
        if closing_quote == -1:
            raise AocError("Invalid .env value: missing closing quote")
        return value[1:closing_quote]

    return value.split(" #", 1)[0].strip()


def load_session(env_path: Path | None = None, environ: dict[str, str] | None = None) -> str:
    """Load the AoC session token from the environment or a local .env file."""
    environment = os.environ if environ is None else environ
    session = environment.get("AOC_SESSION", "").strip()
    if session:
        return session.removeprefix("session=")

    path = project_root() / ".env" if env_path is None else env_path
    if not path.is_file():
        raise AocError(
            f"Missing {path}. Copy .env.example to .env and add AOC_SESSION."
        )

    session = ""
    for line_number, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].lstrip()

        key, separator, raw_value = line.partition("=")
        if not separator or key.strip() != "AOC_SESSION":
            continue

        session = _parse_env_value(raw_value)

    if not session:
        raise AocError(f"AOC_SESSION is missing or empty in {path}")
    return session.removeprefix("session=")


def create_scaffold(root: Path, day: int, template_dir: Path | None = None) -> list[Path]:
    """Create missing day files from templates without overwriting user work."""
    target_dir = day_directory(root, day)
    source_dir = root / "templates" / "day" if template_dir is None else template_dir
    target_dir.mkdir(parents=True, exist_ok=True)

    created: list[Path] = []
    for filename in TEMPLATE_FILES:
        source = source_dir / filename
        target = target_dir / filename
        if not source.is_file():
            raise AocError(f"Missing template: {source}")
        if target.exists():
            continue

        content = source.read_text(encoding="utf-8")
        target.write_text(content.replace("Day XX", f"Day {day:02d}"), encoding="utf-8")
        created.append(target)

    return created


def _write_text_atomic(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.tmp")
    try:
        temporary.write_text(content, encoding="utf-8")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def _puzzle_needs_update(path: Path) -> bool:
    if not path.is_file():
        return True
    content = path.read_text(encoding="utf-8")
    return not content.strip() or "Fill in today's puzzle statement" in content


def fetch_puzzle(
    root: Path,
    day: int,
    session: str,
    *,
    force: bool = False,
    part: int = 1,
) -> tuple[Path, Path, bool]:
    """Download one unlocked puzzle part into puzzle.md and example.txt."""
    if part not in {1, 2}:
        raise AocError("part must be 1 or 2")

    day_dir = day_directory(root, day)
    puzzle_path = day_dir / "puzzle.md"
    example_path = day_dir / "example.txt"

    puzzle_needs_update = force or _puzzle_needs_update(puzzle_path)
    example_needs_update = force or not example_path.is_file() or example_path.stat().st_size == 0
    if part == 1 and not puzzle_needs_update and not example_needs_update:
        return puzzle_path, example_path, False

    if not session:
        raise AocError("AoC session token is empty")

    request = Request(
        f"{AOC_BASE_URL}/day/{day}",
        headers={
            "Cookie": f"session={session}",
            "User-Agent": USER_AGENT,
        },
    )

    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            payload = response.read()
    except HTTPError as exc:
        raise AocError(
            f"Advent of Code returned HTTP {exc.code}. Check the session token, "
            "day number, and whether the challenge has been released."
        ) from exc
    except (URLError, TimeoutError) as exc:
        raise AocError(f"Could not fetch day {day:02d} puzzle: {exc}") from exc

    try:
        html = payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AocError("Advent of Code returned a non-UTF-8 puzzle page") from exc

    parts = parse_puzzle_parts(html, day)
    if len(parts) < part:
        raise AocError(
            f"Part {part} is not available yet. Complete Part {part - 1} first."
        )

    selected = parts[part - 1]
    changed = False

    if part == 1:
        if puzzle_needs_update:
            _write_text_atomic(puzzle_path, selected.render())
            changed = True
        if example_needs_update and selected.example.strip():
            _write_text_atomic(example_path, selected.example)
            changed = True
    else:
        current_puzzle = puzzle_path.read_text(encoding="utf-8") if puzzle_path.is_file() else ""
        if "## Part Two" not in current_puzzle:
            append_text = f"\n\n{selected.body}\n"
            _write_text_atomic(puzzle_path, current_puzzle.rstrip("\n") + append_text)
            changed = True
        # Part 2 usually references Part 1's example. Keep a non-empty example.
        if example_needs_update and selected.example.strip() and not example_path.is_file():
            _write_text_atomic(example_path, selected.example)
            changed = True

    return puzzle_path, example_path, changed


def fetch_input(
    root: Path,
    day: int,
    session: str,
    *,
    force: bool = False,
) -> tuple[Path, bool]:
    """Download a day's personal input and write it atomically to input.txt."""
    target = day_directory(root, day) / "input.txt"
    if target.is_file() and target.stat().st_size > 0 and not force:
        return target, False

    if not session:
        raise AocError("AoC session token is empty")

    request = Request(
        f"{AOC_BASE_URL}/day/{day}/input",
        headers={
            "Cookie": f"session={session}",
            "User-Agent": USER_AGENT,
        },
    )

    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            payload = response.read()
    except HTTPError as exc:
        raise AocError(
            f"Advent of Code returned HTTP {exc.code}. Check the session token, "
            "day number, and whether the challenge has been released."
        ) from exc
    except (URLError, TimeoutError) as exc:
        raise AocError(f"Could not fetch day {day:02d} input: {exc}") from exc

    if not payload.strip():
        raise AocError("Advent of Code returned an empty input file")
    if payload.lstrip().lower().startswith((b"<!doctype html", b"<html")):
        raise AocError("Advent of Code returned HTML instead of puzzle input")

    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(f".{target.name}.tmp")
    try:
        temporary.write_bytes(payload)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)

    return target, True


def active_part(puzzle: str) -> int:
    """Return the last puzzle part named in the combined statement."""
    part = 1
    for line in puzzle.splitlines():
        heading = line.strip()
        if heading.startswith("## Part Two"):
            part = 2
        elif heading.startswith("## Part One"):
            part = 1
    return part


def create_tasks(root: Path, day: int, *, force: bool = False) -> list[Path]:
    """Create agent task prompts for the active puzzle part."""
    day_dir = day_directory(root, day)
    puzzle_path = day_dir / "puzzle.md"
    if not puzzle_path.is_file():
        raise AocError(f"Missing {puzzle_path}. Create the day scaffold first.")

    puzzle = puzzle_path.read_text(encoding="utf-8")
    if not puzzle.strip() or "Fill in today's puzzle statement" in puzzle:
        raise AocError(
            f"Fill {puzzle_path} with the real puzzle statement before creating tasks."
        )

    part = active_part(puzzle)
    templates = {**TASK_FILES, **PART_TASK_FILES[part]}
    tasks_dir = day_dir / "tasks" / f"part{part}"
    tasks_dir.mkdir(parents=True, exist_ok=True)
    created: list[Path] = []

    for filename, template in templates.items():
        target = tasks_dir / filename
        if target.exists() and not force:
            continue
        target.write_text(template.format(day=day, part=part), encoding="utf-8")
        created.append(target)

    return created


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Advent of Code 2026 helper")
    subparsers = parser.add_subparsers(dest="command", required=True)

    day_parser = subparsers.add_parser(
        "day", help="Create a day scaffold and fetch Part 1 and the personal input"
    )
    day_parser.add_argument("day", type=parse_day)
    day_parser.add_argument(
        "--no-fetch",
        action="store_true",
        help="Create files without downloading Part 1 or the input",
    )
    day_parser.add_argument(
        "--force-input", action="store_true", help="Replace an existing non-empty input.txt"
    )
    day_parser.add_argument(
        "--force-puzzle",
        action="store_true",
        help="Replace existing Part 1 puzzle.md and example.txt files",
    )

    fetch_parser = subparsers.add_parser("fetch", help="Fetch a day's input.txt")
    fetch_parser.add_argument("day", type=parse_day)
    fetch_parser.add_argument(
        "--force", action="store_true", help="Replace an existing non-empty input.txt"
    )

    puzzle_parser = subparsers.add_parser(
        "puzzle", help="Refresh the active Part 1 puzzle statement and example"
    )
    puzzle_parser.add_argument("day", type=parse_day)
    puzzle_parser.add_argument(
        "--force",
        action="store_true",
        help="Replace existing Part 1 puzzle.md and example.txt files",
    )

    part2_parser = subparsers.add_parser(
        "part2",
        help="Replace puzzle.md and example.txt with unlocked Part 2 content",
    )
    part2_parser.add_argument("day", type=parse_day)

    tasks_parser = subparsers.add_parser(
        "tasks", help="Create agent task prompts from a day's puzzle.md"
    )
    tasks_parser.add_argument("day", type=parse_day)
    tasks_parser.add_argument(
        "--force", action="store_true", help="Replace existing task prompt files"
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    root = project_root()

    try:
        if args.command == "day":
            created = create_scaffold(root, args.day)
            print(f"Created {len(created)} file(s) in {day_directory(root, args.day)}")

            if args.no_fetch:
                print("Part 1 puzzle, example, and input fetch skipped (--no-fetch).")
            else:
                session = load_session()
                puzzle_path, example_path, puzzle_downloaded = fetch_puzzle(
                    root,
                    args.day,
                    session,
                    force=args.force_puzzle,
                    part=1,
                )
                puzzle_action = "Downloaded" if puzzle_downloaded else "Kept existing"
                print(f"Part 1: {puzzle_action} {puzzle_path} and {example_path}")

                target, downloaded = fetch_input(
                    root,
                    args.day,
                    session,
                    force=args.force_input,
                )
                action = "Downloaded" if downloaded else "Kept existing"
                print(f"{action} {target}")

            print("Next: review Part 1, then run:")
            print(f"  python scripts/aoc.py tasks {args.day}")
            return 0

        if args.command == "fetch":
            target, downloaded = fetch_input(
                root,
                args.day,
                load_session(),
                force=args.force,
            )
            action = "Downloaded" if downloaded else "Kept existing"
            print(f"{action} {target}")
            return 0

        if args.command == "puzzle":
            puzzle_path, example_path, downloaded = fetch_puzzle(
                root,
                args.day,
                load_session(),
                force=args.force,
                part=1,
            )
            action = "Downloaded" if downloaded else "Kept existing"
            print(f"Part 1: {action} {puzzle_path} and {example_path}")
            return 0

        if args.command == "part2":
            puzzle_path, example_path, downloaded = fetch_puzzle(
                root,
                args.day,
                load_session(),
                force=True,
                part=2,
            )
            action = "Downloaded" if downloaded else "Kept existing"
            print(f"Part 2: {action} {puzzle_path} and {example_path}")
            print("Part 2 details were appended to the active puzzle statement.")
            print("Regenerate tasks with:")
            print(f"  python scripts/aoc.py tasks {args.day} --force")
            return 0

        if args.command == "tasks":
            created = create_tasks(root, args.day, force=args.force)
            puzzle = (day_directory(root, args.day) / "puzzle.md").read_text(encoding="utf-8")
            tasks_dir = day_directory(root, args.day) / "tasks" / f"part{active_part(puzzle)}"
            print(f"Created {len(created)} task file(s) in {tasks_dir}")
            return 0
    except AocError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
