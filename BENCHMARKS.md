# Benchmarks and checks

Success is measured on instances with a known answer: search where good colorings are known to exist,
exact methods where it is known that none exist. A find at 43 points is a separate outcome, not a measure
of quality: if R(5,5) = 43, there is nothing to find there.

Protocol: seeds 1–20, fixed step budget, 2 cores, every run recorded in `logs/runs.jsonl`.
Raw per-seed results: `results/baseline/2026-12-11/`. An improvement is compared on the same seeds and
budgets and must give the same answers.

## Progress against the baseline

Add a column for every new measured version; keep the baseline column unchanged.

| ID | Benchmark | Protocol | Baseline 2026-12-11 (e93b07f) | V1: 10% random moves (`BS_NOISE=10`) | V2: V1 + incremental counts (`BS_FAST=1`) | Goal |
| --- | --- | --- | --- | --- | --- | --- |
| P-1 | 42 points, start: good circulant K41 + greedy new point | `bench/run_baseline.py p1 50000`, seeds 1–20 | 3 of 20 reach 0 mono K5; steps to solution median 44 476 (29 325–44 563); the rest stop at 6 (12 runs) or 32 (5 runs); 4.6 CPU-s per run | 8 of 20. Held-out seeds 21–100: 26 of 80 vs 6 of 80 for the baseline (Fisher p = 0.0001); 22.6 CPU-s per good coloring vs 87.1 (3.9×) | same runs as V1 (identical trajectories, 26 of 80 held-out); 8.7 CPU-s per good coloring: **10.0× the baseline** (same-session calibration: 4.3× more successes × 2.35× cheaper steps ≈ 10.2×) | 10× faster |
| P-2 | 42 points, uniformly random start | `run_baseline.py p2 200000`, seeds 1–20 | 0 of 20; best reached median 92 mono K5 (89–98); 37.3 CPU-s per run | 0 of 20; best reached median 105 (worse than baseline) | — | first success |
| P-3 | Coverage of McKay's 328 colorings (up to relabeling and color swap) | `bench/coverage.py` on the P-1 colorings | 3 distinct classes in 92.8 CPU-s; all-time 9 of 328; none outside the list | 26 colorings from the held-out runs: 21 distinct classes; all-time 40 of 328; none outside the list | same as V1 | all 328; one outside the list = discovery |
| P-4 | 43 points, start: one of the 30 best circulant K43 | `run_baseline.py p4 150000`, seeds 1–20 | 0 of 20 reach 0; 16 stop at exactly 2 mono K5, 4 at 125–130; 14.1 CPU-s per run | unchanged: 16 of 20 stop at exactly 2; the others at 132–147 | with V2 code but 3% random moves: identical trajectories, about 5× less CPU per run (seeds 1–4) | 1 = new observation, 0 = discovery |
| T-1 | R(4,4) = 18: no good K18 | `src/ramsey_sat.py 4 4 18` | 0.97 s, UNSAT | — | — | regression check |
| T-2 | R(4,5) = 25: no good K25 | `src/ramsey_sat.py 4 5 25`, limit 300 s | not finished in 300 s | — | — | prove it; then under 1 hour on 2 cores |
| T-3 | One-point extension of all 656 McKay colorings | `src/ext_all.py` | 0 of 656 extend; 2.1 s in total | — | — | done |
| T-4 | Gluing control: McKay coloring, degree-22 point and its red group fixed, 19 points free (a solution exists) | `src/glue_lex.py mckay`, limit 450 s | not finished in 450 s | — | — | under 60 s (100×) |

## Experiments on P-1, 2026-12-11

Why runs fail (`bench/analyze_states.py` on the 17 failed baseline seeds, best states in `results/p1-diagnosis/best/`):

- 5 runs stop at 32 mono K5: the new 42nd point lies in 24–26 of them; its greedily colored lines are the trap.
- 12 runs stop at 6 mono K5 spread over 19–21 points, with two pairs of K5 sharing 4 points each (as at 43 points).
- All 17 failures are only 8 distinct states up to relabeling and color swap.
- Exact repair with only the lines among the problem points free is impossible for all 12 six-states;
  with every line touching them free (about 600 lines) the solver does not finish in 15 s.

Variants on seeds 1–20 (50 000 steps; `bench/sweep.sh`, raw results in `results/p1-tuning/`):

| Variant | Parameters | Successes of 20 |
| --- | --- | --- |
| Baseline | 3% random moves, tabu 3–24 steps | 3 |
| Restart when stuck 5000 / 2000 steps | `BS_STALL`, `BS_KICK=1` | 1 / 0 |
| Kick 8 lines after 2000 stuck steps | `BS_KICK=2 BS_KICKN=8` | 2 |
| Kick 4 lines after 1000 stuck steps | `BS_KICK=2 BS_KICKN=4` | 4 |
| Best of 10 greedy attachments of the new point | `BS_GTRIES=10` | 0 |
| Longer tabu, 10–49 steps | `BS_TMIN=10 BS_TRANGE=40` | 5 |
| 1% random moves | `BS_NOISE=1` | 0 |
| 6% / 8% / 10% / 12% random moves | `BS_NOISE` | 5 / 4 / 8 / 6 |
| 15% / 20% / 30% random moves | `BS_NOISE` | 3 / 1 / 0 |
| 10% or 15% random moves with longer tabu | both | 0 / 0 |

The winner was chosen on seeds 1–20 and confirmed on seeds 21–100, which were not used for tuning
(`results/p1-validation/`). It helps only near a solution: from a random start (P-2) it is worse,
and at 43 points (P-4) the wall of 2 mono K5 does not move.

Further experiments on P-1 (seeds 1–20, 50 000 steps):

| Variant | Successes of 20 | CPU-s per success |
| --- | --- | --- |
| V1 (10% random moves) | 8 | about 17 |
| Weighted K5 (breakout), smoothing every 3 bumps, 0% / 3% / 10% random moves | 3 / 3 / 8 | 46.6 / 56.5 / 22.1 |
| Weighted K5, smoothing every 2 / 5 bumps, 0% random moves | 1 / 7 | 149.7 / 30.1 |

Weighting does not beat V1. Exact re-insertion (`bench/reinsert.py`, `bench/reinsert_k.py`): recolor all lines
of a set of points by SAT so that no mono K5 touches them. In all 17 stuck states no single point, no pair
and (in the two states tried) no triple of problem points can be re-inserted, while the positive control
(a good coloring with 4 lines of one point recolored) is solved in one move. The traps are rigid: leaving
them needs at least 4 points rewired at once.

V2 changes only the bookkeeping: per-line counts of mono K5 are updated for the lines of the K5 a flip
destroys or creates, instead of being recomputed for all 861 lines. Iteration order and random calls are
unchanged, so every run is identical to the slow code (checked on all seeds of P-1 baseline, V1, restart
variant and P-4 seeds 1–4, with an invariant check every 50 steps; three cases are in `tests/controls.py`).


## Our checks against known results

| Check | Our result | Known result | Agrees |
| --- | --- | --- | --- |
| R(3,3) = 6 | good K5 found, K6 UNSAT | Greenwood, Gleason 1955 | yes |
| R(3,4) = 9 | good K8 found, K9 UNSAT | Greenwood, Gleason 1955 | yes |
| R(4,4) = 18 | good K17 found, K18 UNSAT in 0.97 s | Greenwood, Gleason 1955 | yes |
| Critical (4,4) coloring of K17 | exactly 1 circulant coloring: Paley, red steps 1, 2, 4, 8 | Paley(17) is the unique one | yes |
| Fewest mono K4 on 18 points | local search reaches 9 (674 runs), never fewer | exactly 9 (Piwakowski, Radziszowski 2001) | yes |
| R(5,5) ≥ 43 | 81 good K42 colorings found, all pass the independent verifier | Exoo 1989 | yes |
| Our K42 colorings vs McKay's list | all 81 are in the list (40 distinct classes of 328) | McKay, Radziszowski: 656 known | yes |
| One-point extension of the 656 | none extends (exact SAT) | none extends (McKay, Radziszowski) | yes |
| List closed under one-line recoloring | 4080 recolorings stay good, all are in the list | consistent with McKay's conjecture that the list is complete | consistent |
| Circulant good colorings, K5 forbidden | 41 points: 10 (step 1 red); 42, 43, 44, 45 points: 0 | the 656 have at most 2 automorphisms, so none is circulant | consistent |
| Red degrees in the 656 | 19–22 in every coloring (theory allows 17–24) | not found in the sources checked so far | our observation |
| Automorphism groups of the 328 | size 1 for 212, size 2 for 116; each of the 116 involutions has no fixed point (21 two-cycles) | not checked against the literature | our observation |
| Stuck 43-point colorings | exactly 2 mono K5, same color, 4 shared points, swapped by a reflection; 2 classes up to color swap (27 samples) | none known to us | our observation |
| Local repair of the 27 stuck colorings | none repairable with all lines at the 6 problem points free (exact SAT) | none known to us | our result |
| The 27 stuck colorings minus one point (M2/E1) | minus a point of both K5: all 108 good, all in McKay's list, only 2 classes (#41, #255); minus a point of one K5: that K5 stays (54 of 54) | none known to us | our observation |
| The two K5 of every stuck coloring | same color, 4 shared points, the line between the other two points has the other color: a monochromatic K6 minus one line (27 of 27) | Exoo mentioned an example with two mono K5, unpublished (arXiv 2212.12630) | our observation |
| Symmetric encoder `src/sym_sat.py` (M2) | accepts known invariant good colorings (circulant 35 under shift 5, circulant 21 + fixed point, McKay #3 under its involution); finds SAT for them; UNSAT for K18 (k=4) and circulant 43; `--break` keeps every isomorphism class in 7 enumerated cases; DRAT proofs verified by drat-trim | R(4,4)=18; no circulant (5,5)-good on 43 (Harborth-Krause) | yes |
| E2: 43 points, automorphism of order 7, 1 fixed point + 6 cycles of 7 | not finished: whole formula > 9 min; 786 of 2352 cubes UNSAT, 3 cubes > 60 s, 0 SAT in 10 min on 2 cores; estimate about 1 CPU-hour | none known to us | open (needs a real machine: `bench/run_e2.sh`) |
| Fewest mono K5 when one point is added to a McKay coloring (M1/P2, `src/min_ext.py`) | McKay #41, #255 and their color swaps: exactly 2; the other 652 colorings: more than 2; 656 DRAT proofs verified by drat-trim (`bench/p2_certify.sh`) | open question in arXiv 2212.12630 (fewest mono K5 in K43); multiplicities are outside the survey DS1 | our result |
| All 43-point colorings with exactly 2 mono K5 that contain a McKay coloring (`bench/p2_min2.py`) | 8 extensions (2 for each of #41, #255 and their swaps) = 2 colorings up to relabeling and color swap; each contains both #41 and #255; the 27 stuck colorings of our search are exactly these 2 classes (14 + 13) | Exoo mentions an unpublished example with two mono K5 | our result |
| P8: archived 42-point colorings | all 8 (incl. the ls42 control run, seed 11) are in McKay's list; the very first good42.txt cannot be restored: its run parameters were not kept | | closed with this limit |
| P4: degree bound 18..24 vs none, same symmetry breaking (`bench/p4_degree.py`) | E2 cubes, two samples of 30: total 27.5 s vs 67.2 s and 21.2 s vs 178.6 s (4 timeouts at 30 s without the bound); medians 0.10 vs 0.21 s and 0.21 vs 0.46 s; same answers; 42 points with involution 2x21 (known to exist): neither finds it in 240 s | earlier claim "the degree bound slows the solver" (runs with different breaking) | earlier claim withdrawn for this class (observation) |
| P5: balanced start, same search and seeds (`bench/p5_balanced.sh`, 50 000 steps, seeds 1-8) | best mono K5, median: 42 points plain 98.5, balanced + balanced moves 97.5, balanced any move 98.0; 43 points 128.5, 137.5, 130.0 | | no gain from the balanced start; keeping the balance hurts at 43 (observation) |
| P1: soft 1+21+21 (penalty on one point's degree, `bench/p1_center.sh`, seeds 1-20) | control, 42 points: 8/20 good without, 5/20 with target 20, 7/20 with target 21 (12 colorings, all verified, all in McKay's list); 43 points from circulant starts: 16/20 reach exactly 2 mono K5 with or without the penalty, all 16 penalised states in the 2 known classes | earlier frozen-line test broke the search | frozen-line result withdrawn; the split gives the same level (observation) |
| P3: wide exact repair of the two 2-K5 colorings (`bench/p3_wide.py`) | 12 free points: not finished in 470 s (both classes); 18: not in 90 s; control (scrambled McKay coloring): 12 points repaired in 3 s, 18 and 24 not in 90 s | | open: `bench/run_p3.sh` on a real machine |
| M4: red lines in all 352,366 (4,5)-good colorings of K24 (McKay's catalog) | 116 to 132 (9 colorings with 116, 2 with 132); `results/m4/r45_24_edges.txt` | e(4,5,24) = 116, E(4,5,24) = 132 (Angeltveit-McKay, Table 1) | yes |
| M4: counting identity with the published e/E(4,5,n) table (`src/excess_lp.py`) | excludes no degree at 42 or 43 points (every degree 17..24 / 18..24 passes) | the same identity gives the known consequences for 46 and 49 points | reproduces; stronger tools needed |

Every row marked "our observation" or "our result" still needs a literature check before it is called new
(plan item P7).

## Census engine `engine/r3k.c` (goal of 2026-12-14, C2 and the start of C3)

One-point extension with canonical augmentation; canonical forms by nauty 2.8.8 (`tools/get_nauty.sh`).
Baseline: nauty's `geng -t` with a PREPRUNE hook that rejects an independent k-set through the new vertex
(`engine/geng_r3k_prune.c`). Same machine, one core each, every run in `logs/runs.jsonl` (tags `c2-*`).

| Check | Our result | Known | Agrees |
| --- | --- | --- | --- |
| R(3,3,n), n = 1..5 | 1 2 2 3 1 | brute force over all labelled graphs, no nauty (`engine/verify_r3k.py count`) | yes |
| R(3,4,n), n = 1..8 | 1 2 3 6 9 15 9 3; the same graphs as McKay's files | McKay's catalogue | yes |
| R(3,5,n), n = 1..13 | 1029 graphs; the same graphs as McKay's files | McKay's catalogue | yes |
| R(3,6,n), n = 1..17 | 761,692 graphs; the same graphs as McKay's files | McKay's catalogue | yes |
| R(3,7,16), at most 24 edges | 46,514 | Angeltveit, R(3,10) <= 41, Table 1 | yes |
| R(3,7,17), at most 30 edges | 3,131,580 | Angeltveit, Table 1 | yes |
| Output properties | no triangle and no independent k-set in all of R(3,5,9..13), 200-graph samples of R(3,6,13) and R(3,6,15), all of R(3,6,17) | brute force, no nauty (`engine/verify_r3k.py check`) | yes |

Speed, CPU seconds (r3k counts every order up to N in one run, geng only N; both go through the same orders):

| Instance | r3k | geng + hook | r3k / geng |
| --- | --- | --- | --- |
| R(3,6,13) | 1.44 | 0.59 | 2.4 |
| R(3,6,14) | 3.32 | 1.74 | 1.9 |
| R(3,6,15) | 3.64 | 2.38 | 1.5 |
| R(3,6,16) | 3.76 | 2.67 | 1.4 |
| R(3,6,17) | 3.74 | 2.78 | 1.3 |
| R(3,7,16), e <= 24 | 1.30 | 0.63 | 2.1 |
| R(3,7,17), e <= 30 | 45.9 | 42.2 | 1.09 |

Where r3k spends its time (gprof on R(3,7,16), e <= 24): about 74% inside nauty. On R(3,7,17), e <= 30: 27.7
million nauty calls for 9.3 million accepted graphs (about 3 per graph); 72% of the calls for children end in an
orbit rejection; the parent's group is computed again although the call that accepted the parent already knew it.
Published costs exist only for sets that take CPU-years, so these small censuses are compared with geng only.

### C4, step 1: fewer nauty calls (2026-12-15)

Two changes; the output stays the same (same counts everywhere, and R(3,4,n), R(3,6,n) are again exactly
McKay's graphs as sets of canonical forms):

- the parent's automorphism group is taken from the nauty call that accepted the parent, or is trivial when
  the parent was accepted without nauty, instead of a new call per parent (`-G` restores the old way);
- the vertex to delete has the largest (degree, sum of the neighbours' degrees) instead of the largest degree
  (`-I 0` restores the old rule): most candidates are now rejected or accepted without nauty
  (R(3,6,17): 0.75 million calls for children instead of 2.29 million).

`engine/bench_c4.py`, CPU seconds, minimum over 3 repeats (1 for the last row); "tune" instances were used to
choose the changes, "held-out" ones were not looked at before:

| Instance | Role | v0 | group reuse | + invariant | geng + hook | new / v0 | new / geng |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R(3,6,17) | tune | 4.18 | 3.17 | 2.04 | 2.69 | 0.49 | 0.76 |
| R(3,7,16), e <= 24 | tune | 1.50 | 1.42 | 0.89 | 0.55 | 0.59 | 1.61 |
| R(3,6,15) | held-out | 3.73 | 3.25 | 1.84 | 2.69 | 0.49 | 0.69 |
| R(3,6,14) | held-out | 2.99 | 2.78 | 1.70 | 1.69 | 0.57 | 1.01 |
| R(3,7,17), e <= 30 | held-out | 51.57 | 47.01 | 23.46 | 44.93 | 0.45 | 0.52 |

The new version is 1.7 to 2.2 times faster than v0. Against geng with the alpha hook it is 1.9 times faster on
the largest held-out census, about equal on R(3,6,14) and still 1.6 times slower on R(3,7,16), e <= 24.
These are timings on one shared cloud machine (about 10% noise between sessions), so they are observations.
