# Check later

Copy of the "Проверить потом" list at the end of the milestones in the plan document.
New items go to the end of both; work then continues with the current milestone (see `CLAUDE.md`).

- [ ] Literature: has anyone published, after 2022, colorings of K43 with two or one monochromatic K5?
      (Exoo mentioned an example with two in unpublished work, see arXiv 2212.12630.)
- [ ] A coloring of K43 with one monochromatic K5: wide repair on 12–18 points, search aiming at 1,
      repair that may keep any one K5 (not only one of the two original ones).
- [ ] Write up the 27 colorings of K43 with exactly two monochromatic K5 (2 classes up to color swap)
      and their structure, a monochromatic K6 minus one line, as a short note; look for other classes.
- [ ] Red degrees 19–22 in all 656 McKay colorings: check the literature, try to prove it.
- [ ] The "K6 minus one line" motif in the 42-point traps: is it in all 8 trap states, how does it
      relate to the 43-point near-misses?
- [ ] 42-point traps: re-insertion of 4 or more points at once; why are there only 8 distinct traps?
- [ ] Coverage of McKay's list with V2: can search find all 328 colorings, and how long does it take?
- [ ] Weighted search: other weighting schemes (currently loses to V1).
- [ ] Adaptive share of random moves: noise helps only near a solution and hurts from a random start.
- [ ] Exact repair at 42 points with all ~600 lines of the problem points free: give the solver more time.
- [x] The 43-point near-misses are McKay colorings #41 and #255 plus one point (M2/E1). Compute exactly the
      fewest mono K5 when one point is added to each of the 656 colorings: if it is never below 2, every
      43-point coloring that contains a McKay coloring has at least 2 mono K5 (related to M1/P2).
      Done (M1/P2): never below 2; exactly 2 only for #41, #255 and their color swaps.
- [ ] 116 of McKay's 328 graphs (232 of the 656 colorings) have an involution with no fixed point (21 two-cycles). Check the
      literature; then the 2x21 search at 42 points (441 line orbits) as a benchmark with known solutions:
      how many of the 116 does a full search find, and are there others? (did not finish in 6 min here)
- [ ] E2: three cubes took over 60 s (233, 492, 737); see what makes them hard (inner patterns 010/101).
- [ ] Literature: Lieby and McKay (unpublished, 2014, cited in arXiv 1703.08768) - any (5,5,42)-graph
      outside the 656 shares no 37-point subgraph with them. Relate to our coverage and near-miss results.
- [ ] Literature: results on (5,5,43)-graphs with a nontrivial automorphism (prime order p), before E2/E3
      are called new.
- [ ] Consequence of P2: a 2-coloring of K43 with exactly one mono K5 would contain a good 42-point coloring
      outside McKay's list (remove a point of that K5). So if the list is complete, the fewest mono K5 in a
      coloring of K43 is exactly 2 (open question in arXiv 2212.12630). Check whether this is known (McKay,
      Radziszowski, Exoo); is Exoo's unpublished two-K5 example one of our 2 classes?
- [ ] P2: exact minimum for the other 652 McKay colorings (all above 2; #0 is above 12): the distribution.
- [ ] M5 large steps: with a known solution, 12 free points are repaired in 3 s but 18 and 24 not in 90 s.
      Measure the solve time for 12..18 free points on controls before planning repairs of 12-18 points.
- [ ] P4: the degree bound is faster in total but not on every cube (33 of 60); look at which cubes it slows.
- [ ] C6: R(5,5) <= 46 rests on the dense parts of R(4,5,21..24), not on all of R(4,5,24) (see LITERATURE.md, C1).
      Decide which census C6 should reproduce.
- [ ] C5: estimate the size of R(3,9,30,e=99) (13 edges above the minimum) and of the other sets a (3,10,40)-graph
      needs, before starting C5.
- [ ] Literature: Pandey and Ravi, arXiv 2601.03572 (Jan 2026): structure of a hypothetical (3,10,40)-graph of
      diameter 2 (minimum degree >= 6, connectivity equal to it); some proofs are incomplete. Check before C5.
- [ ] C4 inputs: r3k is 2.4x slower than geng + hook on small censuses but only 1.09x on R(3,7,17), e <= 30;
      about 74% of its time is in nauty, 72% of the calls for children end in an orbit rejection, and the
      parent's group is recomputed. See which cheap invariants geng uses before changing the engine.
- [ ] C4: after step 1 r3k beats geng + hook on R(3,6,15..17) and R(3,7,17), e <= 30 (up to 1.9x) but is still
      1.6x slower on R(3,7,16), e <= 24. Find out why before the next step (where in the levels the time goes).
