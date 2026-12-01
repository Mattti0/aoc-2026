---
description: Create or update the daily Quarto learning page; use a zero-padded day
agent: build
model: opencode-go/step-5
---

Before creating or updating `docs/day$1.qmd`, ask 2-4 concise questions and wait
for the answers. Keep the questions scoped to the learning context for that day,
such as which terminal tools were used, what was confusing, what was learned
about the agentic workflow, and what should be emphasized.

Then read `day$1/solution.py` and `day$1/test_solution.py`. Do not modify
solution code.

Create or update `docs/day$1.qmd` as a wiki-style learning page for Day $1.

Use only original explanations and generic examples. Do not copy Advent of Code
puzzle text, example input, or personal input. Link to the official puzzle
instead.

The page must include:

- A short summary in your own words
- The approach and algorithm
- A code walkthrough
- Complexity analysis
- Edge cases and tests
- A "Context and setup learned" section covering repository workflow, tooling,
  terminal habits, agentic practices, and documentation/static-site setup used
  that day
- Reflection on implementation and review choices

Use `{python}` code blocks with `#| eval: false` for runnable-looking examples.
Keep the page concise enough to be useful as a learning note.
