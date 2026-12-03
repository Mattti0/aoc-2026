# Advent of Code 2026

A small Python foundation for Advent of Code and agentic workflow practice. The
project includes a ready-made `day01` scaffold, shared tooling, and reusable
templates for future days.

## Structure

```text
.
├── AGENTS.md          # Shared rules for coding agents
├── README.md          # This guide
├── WORKFLOW.md        # Recommended agent workflow and prompts
├── pyproject.toml     # Python and pytest configuration
├── scripts/
│   └── aoc.py         # Day scaffolding, input fetching, and task generation
├── templates/
│   └── day/           # Templates for new days
├── docs/
│   ├── _quarto.yml    # Quarto website configuration
│   ├── index.qmd      # Learning site home page
│   └── day01.qmd      # Day 1 learning page
├── .github/
│   └── workflows/
│       └── pages.yml  # GitHub Pages deployment
└── day01/
    ├── __init__.py
    ├── puzzle.md      # Day's puzzle statement
    ├── example.txt    # Example input from the puzzle statement
    ├── input.txt      # Personal input (ignored by Git)
    ├── solution.py    # Solution code
    └── test_solution.py
```

`input.txt`, `puzzle.md`, and `example.txt` are intentionally ignored by
`.gitignore`. Advent of Code puzzle text and examples are copyrighted and must
not be redistributed, including in public repositories. Keep them local only.
`example.txt` and `puzzle.md` are still useful for local development and tests.

## Installation

Python 3.11 or newer is required. The project pins Python 3.13 and uv through
Mise and automatically creates a project-local `.venv`.

### Mise (recommended)

Install [Mise](https://mise.jdx.dev/), then run:

```bash
mise install
mise run install
mise run test
```

If Mise asks you to trust the project configuration, review `mise.toml` and run
`mise trust`.

Common Mise tasks:

```bash
mise run check              # Compile Python files and run all tests
mise run test:scripts       # Test the shared AoC helper
mise run test:day 1         # Test Day 1
mise run aoc:day 2          # Initialize Day 2 and fetch Part 1 plus input
mise run aoc:part2 1        # Refresh Day 1 with unlocked Part 2
mise run aoc:tasks 1        # Generate tasks for the active part
mise run solve 1            # Run Day 1 with personal input
```

### Manual fallback

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
```

If creating the virtual environment fails because `ensurepip` is missing,
install your system's Python venv support (for example, `python3-venv` on
Debian/Ubuntu) and try again.

## AoC helper

`scripts/aoc.py` is the shared tool for creating days, downloading Part 1,
refreshing unlocked Part 2 content, fetching personal input, and generating
part-specific agent task prompts. It uses only the Python standard library.

### Session cookie

1. Sign in to Advent of Code in your browser.
2. Find the value of the site's `session` cookie.
3. Copy `.env.example` to `.env` and add the value:

```dotenv
AOC_SESSION=your_session_cookie_here
```

`.env` is ignored by Git. Never commit it or print its contents. The
`AOC_SESSION` environment variable can also override the `.env` value.

### Commands

```bash
# Create a day scaffold, fetch Part 1, and fetch input.txt
python scripts/aoc.py day 2

# Create files without network access
python scripts/aoc.py day 2 --no-fetch

# Refresh Part 1 later
python scripts/aoc.py puzzle 2
python scripts/aoc.py puzzle 2 --force

# After submitting Part 1, append unlocked Part 2 details to puzzle.md
python scripts/aoc.py part2 2

# Fetch or replace input later
python scripts/aoc.py fetch 2
python scripts/aoc.py fetch 2 --force

# Generate tasks for the currently active part
python scripts/aoc.py tasks 2
```

`day` initializes and fetches Part 1 only. It does not overwrite existing real
puzzle/example files or a non-empty `input.txt`. Placeholder puzzle files and
empty examples are replaced automatically. Use `--force-puzzle`,
`puzzle --force`, or `fetch --force` when replacement is intended.

`part2` appends Part 2 details to the existing `puzzle.md`. It preserves a
non-empty `example.txt`, because Part 2 usually references Part 1's example.
Run it only after Part 1 is complete and Part 2 has unlocked on Advent of Code.

Tasks are written to `dayXX/tasks/part1` or `dayXX/tasks/part2` depending on the
active puzzle heading, so refreshing Part 2 does not overwrite Part 1 tasks.
Each part gets five task files:

```text
01-analyze.md
02-plan.md
03-tests.md
04-part1.md    # Part 1 only
05-part2.md    # Part 2 only
06-review.md
```

## Testing and execution

```bash
# Test one day
python -m pytest day01 -q

# Test the whole project
python -m pytest -q

# Run a solution with personal input
python day01/solution.py
```

`day01/test_solution.py` includes generic input-parsing tests and example-test
scaffolds. The example tests activate when `EXAMPLE_PART_1` and `EXAMPLE_PART_2`
are filled with the expected answers.

GitHub Actions runs the Python test suite separately in `.github/workflows/tests.yml`
before the Pages deployment workflow renders the site.

## Starting a new day

1. Create the scaffold and fetch Part 1 plus the personal input with
   `python scripts/aoc.py day XX`.
2. Review the fetched Part 1 `puzzle.md` and `example.txt`.
3. Generate Part 1 tasks with `python scripts/aoc.py tasks XX`.
4. Implement, test, and submit Part 1.
5. After Part 2 unlocks, run `python scripts/aoc.py part2 XX`.
6. Review Part 2, regenerate tasks with `python scripts/aoc.py tasks XX`, then
   implement and test Part 2.

Commands take the day number without the `day` prefix:

```bash
python scripts/aoc.py day 2
python scripts/aoc.py tasks 2
```

## Agentic workflow

Follow `WORKFLOW.md` for the recommended sequence:

1. Analyze the puzzle without implementing.
2. Produce a concrete implementation and test plan.
3. Write example and edge-case tests first.
4. Implement part 1, then part 2.
5. Review, run the full suite, and report results.

The agent should not submit answers to Advent of Code or perform Git operations
without an explicit request.

## OpenCode model workflow

`opencode.jsonc` sets `opencode-go/step-5` as the balanced default. Project slash
commands select specialized models for each phase:

```text
/aoc-analyze 01
/aoc-plan 01
/aoc-tests 01
/aoc-part1 01
/aoc-part2 01
/aoc-review 01
```

Before `/aoc-part2 01`, fetch the unlocked statement with `mise run aoc:part2 1`.
The analyze, plan, tests, and review commands operate on whichever part is
currently in `day01/puzzle.md`.

The mapping is:

| Phase | Agent | Model |
| --- | --- | --- |
| Analyze | `plan` | `opencode-go/claude-haiku-5-5#high` |
| Plan | `plan` | `opencode-go/qwen4-max#xhigh` |
| Tests and implementation | `build` | `opencode-go/step-5` |
| Independent review | `reviewer` | `opencode-go/glm-5.3#max` |

Use `/models` in the TUI for a one-off session change, or `--model` with
`opencode run` for a single CLI run. See `WORKFLOW.md` for CLI examples and the
model-selection checklist.

## Learning site

Published site: https://mattti0.github.io/aoc-2026/

The `docs/` directory contains a Quarto website. It publishes a public,
explanation-focused learning site to GitHub Pages.

Generate or update a daily page with:

```text
/aoc-quarto 01
```

Build locally after installing Quarto:

```bash
quarto render docs
```

The GitHub Pages workflow is in `.github/workflows/pages.yml`. It renders
`docs/` and deploys the generated `_site` directory.

Do not include Advent of Code puzzle text, examples, or personal input in the
published site. The site should link to the official puzzle and use original
explanations with generic examples.

## License

Original code and documentation are licensed under the MIT License. Advent of
Code puzzle text, examples, and personal inputs are not included and are not
covered by that license.
