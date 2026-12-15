# R(5,5) experiments

Computer experiments around the Ramsey number R(5,5), known to lie between 43 and 46.
The aim is checkable partial results and a pipeline that can be scaled, not a full solution.

Current goal (from 2026-12-14): decide R(3,10) (40 or 41) and reproduce the census of R(4,5,24) faster, with our
own engine; see [GOAL.md](GOAL.md). The analysis of the published methods (C1) is in [LITERATURE.md](LITERATURE.md).

## Layout

| Folder | What is there |
| --- | --- |
| `src/` | Tools whose output backs stated results: the independent verifier, exact SAT checks, McKay-list comparison, gluing |
| `explore/` | Search heuristics and experiments; their "not found" is never a result |
| `attic/` | Superseded or invalid experiments, kept for the record |
| `data/colorings42/` | Our good 2-colorings of K42 (all are in McKay's list) |
| `data/stuck43/` | 27 colorings of K43 where local search stopped at 2 monochromatic K5 |
| `data/external/` | `fetch.sh` downloads McKay's catalogues and checks their SHA-256; `r3k.sha256` pins McKay's R(3,k) files |
| `logs/` | `runs.jsonl` (automatic run journal) and `journal.md` (history before the journal) |
| `engine/` | Goal of 2026-12-14: census engine for Ramsey (3,k)-graphs (`r3k.c`, needs nauty), the geng baseline hook, independent checks |
| `tests/` | `controls.py`: known-answer controls for every core tool (90 of 90 pass) |
| `bench/` | Benchmark harness: one deterministic run per seed, coverage of McKay's list |
| `results/` | Raw outputs; `results/baseline/2026-12-11/` holds the baseline measurement |

Coloring files are n lines of n characters: `-` on the diagonal, `R` red, `B` blue.

Benchmarks, the baseline and a comparison of our checks with known results: [BENCHMARKS.md](BENCHMARKS.md).

## Use

```
./build.sh                                   # compile C programs into bin/ (builds nauty into third_party/ if missing)
data/external/fetch.sh                       # McKay's catalogues (r55_42some.g6, r45_24.g6)
python3 tools/run_logged.py --tag controls -- python3 tests/controls.py
python3 src/verify_coloring.py FILE --k 5    # independent check of any coloring
python3 src/sym_sat.py 43 5 1x1,7x6 --degree 18 24 --break   # colorings with a given symmetry (M2)
bench/run_e2.sh                              # E2 on a real machine: all cubes, then a DRAT-checked run
python3 src/min_ext.py --max 2 --both --g6 data/external/r55_42some.g6   # fewest mono K5 when a point is added (P2)
bench/p2_certify.sh                          # DRAT proofs for P2, checked by drat-trim
bench/run_p3.sh                              # P3 wide repair on a real machine (CaDiCaL + drat-trim)
bin/r3k 6 17                                 # census of Ramsey (3,6)-graphs, counts for every n (C2)
bin/r3k 7 17 -e 30 -o out.g6                 # graphs of R(3,7,17) with at most 30 edges
R3K_K=6 bin/geng_r3k -t -u 17                # the same census by geng with an alpha hook (baseline)
engine/check_mckay_r3k.sh 6 17               # compare with McKay's catalogues as sets of canonical forms
```

Project rules are in [CLAUDE.md](CLAUDE.md); literature checks in [LITERATURE.md](LITERATURE.md); ideas and re-checks waiting their turn are in [BACKLOG.md](BACKLOG.md).

Rules: every found coloring goes through `src/verify_coloring.py`; every "impossible" comes with
controls of known answer run by the same encoder; every run goes through `tools/run_logged.py`.

## Sources

- Angeltveit, McKay, *R(5,5) ≤ 46*: https://arxiv.org/abs/2409.15709
- McKay's Ramsey graph catalogues: https://users.cecs.anu.edu.au/~bdm/data/ramsey.html
- Piwakowski, Radziszowski, *The Ramsey multiplicity of K4*: https://www.cs.rit.edu/~spr/PUBL/paper40.pdf
