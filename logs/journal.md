# Run journal

New runs are recorded automatically in `runs.jsonl` by `tools/run_logged.py`.
This file keeps the history of runs made before the journal existed (2026-12-10 / 11),
reconstructed from the working session. Raw outputs that survived are in `results/2026-12-10/`.

| Date | What | Result | Status |
| --- | --- | --- | --- |
| 2026-12-10 | `ramsey_sat.py` on R(3,3), R(4,4), R(4,5) | n=5 SAT, 6 UNSAT; 17 SAT, 18 UNSAT; 24 SAT (5 s), 25 not finished in 4 min | valid (known answers) |
| 2026-12-10 | `circulant.c` (odd n only at that time) | n=17,k=4: 1 coloring; n=41,k=5: 10; n=39, 43, 45, k=5: 0 | valid for odd n |
| 2026-12-10 | `strategies.c` red-first vs both colors | R(3,3) n=6: 15 694 vs 987 nodes; R(3,4) n=9: 774 M vs 14.6 M; larger: both gave up at 2e9 | valid |
| 2026-12-10 | local search, random start, n = 30..38 | found up to 36; 38 stuck at 10 mono K5 | observation |
| 2026-12-10 | local search, n = 43..46, random starts, 20 000 steps | best 123 / 165 / 213 / 280 mono K5 | observation |
| 2026-12-10 | `ls42.c`: circulant 41 + greedy point, then search | good 42-point colorings found, verified on all 850 668 5-sets | valid; all are in McKay's list |
| 2026-12-10 | `ls43.c` modes 1 and 2, `ls_mirror.c` | 43 points: best always exactly 2 mono K5 (49 of 55 runs; mirror: 40 of 48) | observation |
| 2026-12-10 | `ls44.c`, `ls_circ.c`, 42+2 points | 44: 54 mono K5 (two different starts); 45: 209 | observation |
| 2026-12-10 | `ls_k.c`, K4 on 17..22 points | 17: 0; 18: 9; 19: 15; 20: 24; 21: 30; 22: 50 | 18 → 9 matches the known minimum (Piwakowski, Radziszowski 2001) |
| 2026-12-10 | `extend_check.py`, `ext_exact.py` on 7 good 42-point colorings | no extension to 43 points (exact SAT) | valid |
| 2026-12-10 | `ls43d.c` + `analyze_stuck.py` | 27 stuck 43-point colorings: 2 classes up to color swap; symmetry = reflection | valid after removing one 42-point file (bug, now fixed) |
| 2026-12-11 | `repair2.py` on the 27 stuck colorings, 6 problem points free | none repairable | valid |
| 2026-12-11 | `repair2.py`, 6 + 6 free points | not finished in 200 s | open |
| 2026-12-11 | `ls43b.c` (1+21+21 with frozen lines), `ls42deg.c` (frozen degree) | no result | INVALID: freezing breaks the search; moved to attic |
| 2026-12-11 | `ls_bal.c` balanced start | 42: 91, 43: 121 mono K5 | questionable: early stop (now fixed); rerun needed |
| 2026-12-11 | `deg_exact.py`: circulant 41 + one point, old lines fixed | no extension for any degree 17..24 | valid, but says nothing about degree windows |
| 2026-12-11 | `check_mckay.py` on McKay's 656 colorings | degrees 19..22 in all; our 6 colorings are in the list | valid |
| 2026-12-11 | `deg24.py`, `deg24b.py` counting test, degree 24 at n=42 | 0 of 5000 catalogue graphs excluded | valid: the method is too weak |
| 2026-12-11 | `baseline45.py`, `fixed45.py` R(4,5) n=25 by degree | not finished in 280 s | open |
| 2026-12-11 | `glue_lex.py` with lex ordering of the blue group | Paley control OK; McKay control and real case not finished in 450 s | valid encoding; too slow in this form |
| 2026-12-11 | P-1 diagnosis: best states of seeds 1–20 (`BENCH_DUMP_BEST`), `bench/analyze_states.py` | traps at 6 and 32 mono K5; 8 distinct states | valid; runs reproduce the baseline exactly (not via run_logged) |
| 2026-12-11 | `bench/repair_variants.py` on the 12 six-states | inside: impossible for all; touch: no answer (solver ignored the time limit, switched to Glucose4) | inside valid; touch open |
| 2026-12-11 | P-1 parameter sweep (`bench/sweep.sh`), validation on seeds 21–100 | 10% random moves: 26/80 vs 6/80 | valid, see BENCHMARKS.md |
| 2026-12-11 | Weighted search (`BS_WEIGHTED`), 5 settings on P-1 seeds 1–20 | best 8/20 (= V1), not better | valid |
| 2026-12-11 | Exact re-insertion of 1, 2, 3 points in the 17 stuck states | never possible; control solved in 1 move | valid |
| 2026-12-11 | V2 = V1 + incremental counts, held-out seeds 21–100 | 26/80, 8.7 CPU-s per success (10.0× baseline); identical to V1 | valid |
| 2026-12-11 | M2/E1: stuck 43 colorings minus each problem point (`bench/e1_neighbors.py` + `bench/coverage.py`) | core removed: 108 good, McKay #41 and #255 only; apex removed: 54 bad | valid |
| 2026-12-11 | `bench/keep_one.py`: structure of the 2 K5 and repair keeping one K5 | K6 minus one line in 27 of 27; keep-one repair impossible in 27 of 27 | valid |
| 2026-12-11 | `src/sym_sat.py` controls: n=17 k=4 and n=41 circulant SAT; n=18 k=4 and n=43 circulant UNSAT | as expected | valid |
| 2026-12-11 | Positive control 42 points, involution 2x21 (McKay #3 has one), full SAT search | not finished in 360 s (killed by an outer timeout, so missing from runs.jsonl); replaced by a model check | did not finish |
| 2026-12-11 | E2 whole formula, plain encoding | not finished in 560 s (killed by an outer timeout, missing from runs.jsonl) | did not finish |
| 2026-12-11 | `tools/run_logged.py --limit`: unfinished runs are journaled; the whole process group is stopped | self-test passes (control 14) | fixed |
| 2026-12-11 | E2 with degree bound 18..24 and symmetry breaking (a)-(c) | not finished in 540 s | did not finish |
| 2026-12-11 | E2 cube sample (12 random cubes, fresh solver) | all UNSAT, mean 1.2 s per cube | estimate |
| 2026-12-11 | E2 all cubes with rule (d), 2 processes, 60 s per cube, 10 min | 786 of 2352 UNSAT, 3 timeouts (cubes 233, 492, 737), 0 SAT | partial |
| 2026-12-11 | Correction: automorphisms counted per line of McKay's file (328 graphs), not per coloring | 116 of 328 graphs = 232 of 656 colorings have an involution (first reported as "116 of 656") | corrected |
| 2026-12-11 | M1/P8: verifier + `check_mckay.py` on all archived 42-point colorings | 8 of 8 good and in McKay's list; first good42.txt not recoverable | closed with limit |
| 2026-12-11 | M1/P2: `src/min_ext.py`, bound up to 12 on McKay #0 | more than 12 mono K5 for #0 and its swap; about 4 min each | valid, too slow for all |
| 2026-12-11 | M1/P2: bound 2 on all 656 McKay colorings | exactly 2 for #41, #255 and swaps; more than 2 for 652; 158 s | valid |
| 2026-12-11 | M1/P2: DRAT proofs for all 656 bounds, checked by drat-trim | 656 of 656 verified (first check loop misparsed drat-trim output, fixed) | valid |
| 2026-12-11 | `bench/p2_min2.py`: all exactly-2 extensions of #41, #255 | 8 extensions, 2 classes, equal to the 2 classes of the 27 stuck colorings | valid |
| 2026-12-11 | M1/P7: literature (DS1 rev. 18, arXiv 2212.12630, 2409.15709, 1703.08768) | see LITERATURE.md; R(6,6) <= 160 confirmed; no published degree window beyond 18..24 | valid |
| 2026-12-11 | M1/P4: `bench/p4_degree.py` seeds 7 and 8 (30 cubes each), 42-point 2x21 both ways 240 s | degree bound faster on E2 cubes; 2x21 not solved either way | observation |
| 2026-12-11 | M1/P5: `bench/p5_balanced.sh` (ls_bal modes 0/1/2, 42 and 43 points, seeds 1-8) | no gain from a balanced start | observation |
| 2026-12-11 | M1/P1: `bench/p1_center.sh` (bench_search soft center degree) | same 2-K5 level and classes; 12 good 42-colorings verified, all in the list | observation |
| 2026-12-11 | M1/P3: `bench/p3_wide.py` 12/18 points, controls 12/18/24 | 12 points open after 470 s; control 12 in 3 s | needs a real machine |
| 2026-12-11 | M4: edge counts over the full R(4,5,24) catalog | 116..132, equal to the published e(4,5,24), E(4,5,24) | valid (reproduction) |
| 2026-12-11 | M4: `src/excess_lp.py` (triangle-count identity + e/E table) for n = 42, 43, 46, 49 | no degree excluded at 42/43 | valid, too weak |
