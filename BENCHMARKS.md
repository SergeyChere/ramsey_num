# Benchmarks and checks

Success is measured on instances with a known answer: search where good colorings are known to exist,
exact methods where it is known that none exist. A find at 43 points is a separate outcome, not a measure
of quality: if R(5,5) = 43, there is nothing to find there.

Protocol: seeds 1–20, fixed step budget, 2 cores, every run recorded in `logs/runs.jsonl`.
Raw per-seed results: `results/baseline/2026-12-11/`. An improvement is compared on the same seeds and
budgets and must give the same answers.

## Progress against the baseline

Add a column for every new measured version; keep the baseline column unchanged.

| ID | Benchmark | Protocol | Baseline 2026-12-11 (e93b07f) | Goal |
| --- | --- | --- | --- | --- |
| P-1 | 42 points, start: good circulant K41 + greedy new point | `bench/run_baseline.py p1 50000`, seeds 1–20 | 3 of 20 reach 0 mono K5; steps to solution median 44 476 (29 325–44 563); the rest stop at 6 (12 runs) or 32 (5 runs); 4.6 CPU-s per run | 10× faster |
| P-2 | 42 points, uniformly random start | `run_baseline.py p2 200000`, seeds 1–20 | 0 of 20; best reached median 92 mono K5 (89–98); 37.3 CPU-s per run | first success |
| P-3 | Coverage of McKay's 328 colorings (up to relabeling and color swap) | `bench/coverage.py` on the P-1 colorings | 3 distinct classes in 92.8 CPU-s; all-time 9 of 328; none outside the list | all 328; one outside the list = discovery |
| P-4 | 43 points, start: one of the 30 best circulant K43 | `run_baseline.py p4 150000`, seeds 1–20 | 0 of 20 reach 0; 16 stop at exactly 2 mono K5, 4 at 125–130; 14.1 CPU-s per run | 1 = new observation, 0 = discovery |
| T-1 | R(4,4) = 18: no good K18 | `src/ramsey_sat.py 4 4 18` | 0.97 s, UNSAT | regression check |
| T-2 | R(4,5) = 25: no good K25 | `src/ramsey_sat.py 4 5 25`, limit 300 s | not finished in 300 s | prove it; then under 1 hour on 2 cores |
| T-3 | One-point extension of all 656 McKay colorings | `src/ext_all.py` | 0 of 656 extend; 2.1 s in total | done |
| T-4 | Gluing control: McKay coloring, degree-22 point and its red group fixed, 19 points free (a solution exists) | `src/glue_lex.py mckay`, limit 450 s | not finished in 450 s | under 60 s (100×) |

## Our checks against known results

| Check | Our result | Known result | Agrees |
| --- | --- | --- | --- |
| R(3,3) = 6 | good K5 found, K6 UNSAT | Greenwood, Gleason 1955 | yes |
| R(3,4) = 9 | good K8 found, K9 UNSAT | Greenwood, Gleason 1955 | yes |
| R(4,4) = 18 | good K17 found, K18 UNSAT in 0.97 s | Greenwood, Gleason 1955 | yes |
| Critical (4,4) coloring of K17 | exactly 1 circulant coloring: Paley, red steps 1, 2, 4, 8 | Paley(17) is the unique one | yes |
| Fewest mono K4 on 18 points | local search reaches 9 (674 runs), never fewer | exactly 9 (Piwakowski, Radziszowski 2001) | yes |
| R(5,5) ≥ 43 | 10 good K42 colorings found, all pass the independent verifier | Exoo 1989 | yes |
| Our K42 colorings vs McKay's list | all 10 are in the list (9 distinct classes) | McKay, Radziszowski: 656 known | yes |
| One-point extension of the 656 | none extends (exact SAT) | none extends (McKay, Radziszowski) | yes |
| List closed under one-line recoloring | 4080 recolorings stay good, all are in the list | consistent with McKay's conjecture that the list is complete | consistent |
| Circulant good colorings, K5 forbidden | 41 points: 10 (step 1 red); 42, 43, 44, 45 points: 0 | the 656 have at most 2 automorphisms, so none is circulant | consistent |
| Red degrees in the 656 | 19–22 in every coloring (theory allows 17–24) | not found in the sources checked so far | our observation |
| Automorphism groups of the 328 | size 1 for 212, size 2 for 116 | not checked against the literature | our observation |
| Stuck 43-point colorings | exactly 2 mono K5, same color, 4 shared points, swapped by a reflection; 2 classes up to color swap (27 samples) | none known to us | our observation |
| Local repair of the 27 stuck colorings | none repairable with all lines at the 6 problem points free (exact SAT) | none known to us | our result |

Every row marked "our observation" or "our result" still needs a literature check before it is called new
(plan item P7).
