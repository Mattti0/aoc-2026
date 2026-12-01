---
description: Implement only part 2; use a zero-padded day such as 01
agent: build
model: opencode-go/gpt-6-luna
---

Confirm that `day$1/puzzle.md` contains Part Two. If it does not, stop and tell
the user to run `mise run aoc:part2 $1` after submitting Part 1. Then implement
`solve_part2` in `day$1/solution.py` while preserving the working Part 1 solution.
Add Part 2 tests where useful. Run `mise run test:day $1` and fix failures.
Explain any shared logic extracted from Part 1.
