# Project rules (R(5,5) experiments)

These rules apply to every working session on this repository.

## Backlog rule: note it, then keep going

Anything that needs re-checking and anything interesting found along the way is written down at once
and the current milestone continues; do not switch tasks to chase it.

- Add it to the end of the milestones in the plan document ("R(5,5): план проверок", section "Проверить потом").
- Add the same line to `BACKLOG.md` in this repository with the next commit.
- Then continue with the milestone that was in progress.

## Verification rules

1. Every found coloring is checked by `src/verify_coloring.py` (independent brute force) and saved.
2. Every "impossible" comes with two controls run by the same encoder: one instance known to have a
   solution and one known to have none. Final claims also get a solver certificate (DRAT) checked
   independently.
3. A negative statement names its limits: which class, which symmetry, which lines were fixed.
4. Numbers from local search are observations, not facts.
5. Every run goes through `tools/run_logged.py` (journal in `logs/runs.jsonl`).
6. An improvement is compared with the baseline on the same seeds and budget and must give the same
   answers; a tuned setting is confirmed on held-out seeds before it is reported (see `BENCHMARKS.md`).
7. Before calling anything new, check the literature (Radziszowski's survey, McKay's papers).
8. Runs longer than 10 minutes do not belong in a cloud chat session; run them on a real machine.
9. `tests/controls.py` must pass before a push.
