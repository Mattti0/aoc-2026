---
description: Run an independent read-only review; use a zero-padded day such as 01
agent: reviewer
model: opencode-go/step-5
subagent: true
---

Review `day$1/puzzle.md`, `day$1/example.txt`, `day$1/solution.py`, and
`day$1/test_solution.py` for the active part. Run the allowed local tests. Look
for correctness bugs, missing edge cases, and unclear assumptions. Do not edit
files. Report findings by severity with file and line references, and explain
any recommended fixes.
