# Progress, NLH 9-max straddle 200bb

- 4 Dec: plan (../NLH_STRADDLE_PLAN.md); engine copied to ../nlh_straddle; stage 1 started: generalised preflop tree (mandatory 2bb straddle, limps, STR option, iso-raises): 346,431 nodes (212,103 decisions, 14,937 flop and 83,705 all-in terminals), 20 s to build; 14,224 4-bet nodes turned all-in by the 40% rule (e.g. 2.8 x 30bb = 84bb > 80bb).
- 4 Dec: preflop solver generalised (seat count and names from tree.txt); 50 iterations on 4 cores in 155 s (about 50 min per 1,000). Spot lines for the 20 straddle spots (limp_SB_vs_BB is structurally 3-way: the straddler checks its option for free). Stage 3 (fixed R, 4,000 iterations) started.
