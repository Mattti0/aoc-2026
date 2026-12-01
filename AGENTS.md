# AGENTS.md — Advent of Code 2026

## Project goal

Practice agentic workflows: breaking problems down, planning, test-driven
implementation, review, and concise reporting. Solutions should be understandable
and repeatably runnable.

This repository is the user's sandbox for exploring how to work effectively with
coding agents. Treat each puzzle as a collaborative learning exercise, not only
as a problem to finish.

While solving together:

- Explain the reasoning behind important decisions and the agentic best practice
  being demonstrated.
- Make plans, assumptions, and trade-offs visible before implementing.
- Connect each phase to a reusable practice: scoping prompts, test-first
  development, incremental implementation, verification, or critical review.
- Keep explanations concise and relevant to the current step rather than giving
  long lectures.
- Invite the user to review, question, or adjust the plan instead of taking over
  the whole task.
- After each meaningful phase, summarize what worked well and what to improve in
  the next agent interaction.

## Language and communication

- Respond to the user in English.
- Use English for code identifiers, comments, tests, and generated task prompts.
- Briefly report what you inspected, what you changed, and how you tested it.
- If the puzzle statement or input is ambiguous, ask before implementing.

## Puzzle statements and inputs

- Always read `dayXX/puzzle.md`, `dayXX/example.txt`, and any day-specific
  instructions before starting. `scripts/aoc.py day XX` fetches Part 1 and the
  personal input. After Part 1 is submitted and Part 2 unlocks, run
  `scripts/aoc.py part2 XX` to replace the active puzzle/example files.
- Use `example.txt` and its expected answers during development.
- Do not search the web, other people's code, or model memory for a solution.
  Derive the solution from the puzzle statement and tests.
- Do not edit or replace `dayXX/input.txt` manually. Automatic fetching with
  `scripts/aoc.py` is allowed when requested by the user.
- If `input.txt` is missing or empty, use `python scripts/aoc.py fetch XX` when
  appropriate. If fetching fails, ask the user to add the input manually.
- Never print `.env` contents or the `AOC_SESSION` value.
- Never guess a final answer or claim a task is solved without real tests and
  execution.

## Agentic workflow

1. **Investigate:** read the puzzle statement, example, and current code.
2. **Summarize:** explain in your own words what each part must calculate.
3. **Plan:** split the problem into small functions and list edge cases.
4. **Test first:** add tests based on the example before implementing the solver.
5. **Implement:** solve one part at a time and keep calculation functions pure
   (no file handling inside them).
6. **Run tests:** use the commands below and fix failures.
7. **Review:** check empty inputs, edge cases, and the shared interpretation of
   both parts.
8. **Report:** list changed files, test results, and any open questions.

## Shared tools

- Create a day scaffold and fetch its puzzle, example, and input:
  `python scripts/aoc.py day XX`
- Fetch only the input: `python scripts/aoc.py fetch XX`
- Fetch only the puzzle and example: `python scripts/aoc.py puzzle XX`
- Append unlocked Part 2 details to the active puzzle:
  `python scripts/aoc.py part2 XX`
- Create agent task prompts: `python scripts/aoc.py tasks XX`
- Test the helper script: `python -m pytest scripts/test_aoc.py -q`
- OpenCode phase commands are defined in `.opencode/commands/`; the model map and
  CLI guidance are in `WORKFLOW.md`.
- Generate a daily learning page with `/aoc-quarto XX`. Keep AoC puzzle text and
  inputs out of the published site.

## Testing and execution

- Test one day: `python -m pytest dayXX -q`
- Test the whole project: `python -m pytest -q`
- Run a solution: `python dayXX/solution.py`
- Mise equivalents: `mise run test:day XX`, `mise run test`, and `mise run check`
- Tests must use the small example input, not the personal `input.txt`.
- Do not delete or skip a test merely to make the suite pass.
- If pytest is missing, run `mise run install` or install the development
  dependencies as described in `README.md`.

## Git and files

- Do not commit, push, or otherwise change Git history without an explicit user
  request.
- Preserve the existing directory structure and follow surrounding code style.
- Investigate existing user changes before overwriting them.

## Workflow documentation

Read `WORKFLOW.md` for the recommended agent workflow, review checklist, and
example prompts.
