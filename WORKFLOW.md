# Agentic Workflow for Advent of Code

The goal is not to get an answer as quickly as possible. The goal is to practice
a reliable loop: understand, plan, test, implement, review, and explain.

## Roles

- **You:** own the puzzle statement, expected answers, final verification, and
  submission to Advent of Code.
- **Agent:** investigate, propose approaches, write tests and code, run checks,
  and explain its reasoning.
- **Tests:** act as the executable specification. They should prove the example
  answers and important edge cases.
- **Review:** challenge the implementation independently instead of only
  confirming that it works.

## Model and agent selection

Treat model choice as an experiment, not a universal ranking. Start with the
project defaults below, then adjust them based on solution quality, speed, and
cost on your own puzzles.

| Phase | OpenCode agent | Model | Purpose |
| --- | --- | --- | --- |
| Analyze | `plan` | `opencode-go/claude-haiku-5-5#high` | Fast, low-cost comprehension and edge-case discovery |
| Plan | `plan` | `opencode-go/qwen4-max#xhigh` | Deeper reasoning for algorithms and trade-offs |
| Tests and implementation | `build` | `opencode-go/step-5` | Balanced default for editing and test-driven work |
| Independent review | `reviewer` | `opencode-go/glm-5.3#max` | Different model family, read-only review with test access |

The reviewer is intentionally read-only and cannot browse the web, which reduces
the risk of importing someone else's solution.

### Selection rules

- Use a fast model for reading, summarizing, and mechanical test updates.
- Use a stronger reasoning model for ambiguous rules, algorithm design, and
  optimization.
- Use a balanced coding model for ordinary implementation.
- Use a different model family for review to reduce shared blind spots.
- Escalate only when the current model is stuck; do not use the most expensive
  model for every step.
- Keep the personal `input.txt` out of analysis and planning sessions.

## Recommended loop

### 1. Analyze without coding

Give the agent the puzzle statement and example input. Ask for a summary, not an
implementation.

The agent should identify:

- What each part must return.
- Input format and parsing requirements.
- Rules that are easy to misread.
- Edge cases such as empty input, duplicates, boundaries, or ties.
- Ambiguities that need human confirmation.

Do not provide the personal `input.txt` during this phase.

### 2. Make a concrete plan

Ask for a small-function design before writing code.

A good plan includes:

- Function names and responsibilities.
- Data structures.
- Algorithm steps.
- Time and space complexity.
- Test cases derived from the statement.
- Assumptions that must be verified.

Reject plans that jump directly to a large code dump without explaining the
approach.

### 3. Write tests first

Fill the expected answer for the active part in `test_solution.py`, then add
edge cases. For Part 1, set `EXAMPLE_PART_1`; after Part 2 is fetched, set
`EXAMPLE_PART_2`. Run the tests before implementing the active solver.

Expected answers must come from the puzzle statement, not from the code under
test. If the agent proposes an expected value, verify it independently.

### 4. Implement one part at a time

Implement Part 1 first. Keep parsing and file handling separate from pure
calculation functions.

After each change:

1. Run the day's tests.
2. Read the diff.
3. Check that the implementation matches the plan.
4. Add a regression test for any bug found.

Only after Part 1 is correct and submitted should you fetch Part 2:

```bash
mise run aoc:part2 XX
```

This replaces the active `puzzle.md` and `example.txt` with Part 2. Regenerate
tasks, then repeat the analyze → plan → tests → implement loop for Part 2.

### 5. Review independently

Use a fresh agent session or explicitly ask for a critical review. A reviewer
should not simply trust the implementation session's conclusions.

Ask the reviewer to check:

- Does the code implement the written rules exactly?
- Are example answers proven by tests?
- Are edge cases covered?
- Are there off-by-one errors or incorrect assumptions?
- Is the code unnecessarily complex?
- Are function names and comments accurate?

### 6. Run the personal input last

Run the solution against `input.txt` only after the example and edge-case tests
pass. Treat the output as a candidate answer until you have verified it.

Never let the agent submit the answer automatically.

## Using the generated task files

After fetching and reviewing the active `dayXX/puzzle.md` and
`dayXX/example.txt`, run:

```bash
python scripts/aoc.py tasks XX
```

Tasks are stored under `dayXX/tasks/part1` or `dayXX/tasks/part2`, depending on
the active statement. Use the files in order:

1. `01-analyze.md` — understand the active part.
2. `02-plan.md` — design the active part.
3. `03-tests.md` — create the executable specification.
4. `04-part1.md` or `05-part2.md` — implement the active part.
5. `06-review.md` — verify and report.

Each file is a self-contained prompt. Start a fresh session when you want a
clean context, or continue the same session when the next phase depends on the
previous discussion.

## OpenCode TUI and CLI

The project includes slash commands that encode the model and agent mapping.
Use a zero-padded day number, for example `01`.

```text
/aoc-analyze 01
/aoc-plan 01
/aoc-tests 01
/aoc-part1 01
/aoc-part2 01
/aoc-review 01
/aoc-quarto 01
```

Run `mise run aoc:part2 1` after submitting Part 1 and before `/aoc-part2 01`.
The analyze, plan, tests, and review commands always use the currently active
`day01/puzzle.md`.

Use `/models` in the TUI to change the current session model interactively.
That selection does not rewrite `opencode.jsonc`.

For non-interactive runs, select the model and agent explicitly:

```bash
opencode run --agent plan \
  --model opencode-go/claude-haiku-5-5#high \
  "Analyze day01/puzzle.md and day01/example.txt without coding."

opencode run --agent build \
  --model opencode-go/step-5 \
  "Implement only solve_part1 in day01/solution.py, then run the Day 1 tests."

opencode run --agent plan \
  --model opencode-go/glm-5.3#max \
  "Review day01/solution.py against the puzzle and tests. Do not edit files."
```

Useful flags:

- `--file day01/puzzle.md` attaches a file to the prompt.
- `--continue` continues the last session; use it only when prior context should
  carry over.
- `--session <id>` continues or creates a named session.
- `--title "Day 01 analysis"` gives scripted sessions a useful name.
- `--format json` is useful for automation.
- Avoid `--auto` unless you understand and trust the permissions it auto-approves.

Start a fresh session for independent review so the reviewer does not inherit
the implementer's assumptions.

## Example prompts

### Analysis

```text
Read day01/puzzle.md and day01/example.txt. Do not implement anything.
Summarize the active part, list ambiguities, and propose edge cases for tests.
Do not use the personal input.txt.
```

### Planning

```text
Using the puzzle statement and your analysis, propose a small-function design.
Include data structures, complexity, assumptions, and a test plan.
Do not write code yet.
```

### Test-first implementation

```text
Add tests for the example answers and edge cases. Run them and confirm that
the solver tests fail because the implementation is missing. Do not implement
the solvers yet.
```

### Critical review

```text
Review the current implementation against puzzle.md. Be skeptical and look
for counterexamples. Run the full test suite. Report findings by severity and
do not change code until I approve the fixes.
```

## Definition of done

A day is complete when:

- The example tests pass.
- Relevant edge cases are covered.
- The full project test suite passes.
- The solution runs successfully with the personal input.
- Both answers have been independently checked.
- The code and tests are understandable without hidden agent context.

## Anti-patterns to avoid

- Asking for a complete solution in one prompt.
- Letting the agent invent expected test answers.
- Using the personal input to debug example logic.
- Accepting code without reading it.
- Skipping tests because the example output looks correct.
- Asking the same agent to rubber-stamp its own work.
- Letting an agent commit, push, or submit answers without permission.
- Exposing the Advent of Code session cookie to an agent or log.
