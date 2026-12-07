# Fixed-policy evaluation summary

Policy: hit below 20, stick at 20 or 21. Gamma 1.0, TD alpha 0.1, model tolerance 1e-06, max 10000 sweeps.

## Seed 11
Games: 10000, safety cut-offs excluded: 0

- after 100 games: 96 states visited, model converged in 6 sweeps, policy pair missing 0, affected by missing successor 0, unobserved (state, action) pairs 96 of 192
- after 1000 games: 243 states visited, model converged in 12 sweeps, policy pair missing 0, affected by missing successor 0, unobserved (state, action) pairs 243 of 486
- after 10000 games: 280 states visited, model converged in 11 sweeps, policy pair missing 0, affected by missing successor 0, unobserved (state, action) pairs 280 of 560

## Seed 22
Games: 10000, safety cut-offs excluded: 0

- after 100 games: 116 states visited, model converged in 6 sweeps, policy pair missing 0, affected by missing successor 0, unobserved (state, action) pairs 116 of 232
- after 1000 games: 245 states visited, model converged in 10 sweeps, policy pair missing 0, affected by missing successor 0, unobserved (state, action) pairs 245 of 490
- after 10000 games: 280 states visited, model converged in 11 sweeps, policy pair missing 0, affected by missing successor 0, unobserved (state, action) pairs 280 of 560

## Seed 33
Games: 10000, safety cut-offs excluded: 0

- after 100 games: 118 states visited, model converged in 5 sweeps, policy pair missing 0, affected by missing successor 0, unobserved (state, action) pairs 118 of 236
- after 1000 games: 247 states visited, model converged in 11 sweeps, policy pair missing 0, affected by missing successor 0, unobserved (state, action) pairs 247 of 494
- after 10000 games: 280 states visited, model converged in 11 sweeps, policy pair missing 0, affected by missing successor 0, unobserved (state, action) pairs 280 of 560

## Frequent vs rare states (selected by seed 11 visits)

| State (sum, dealer, ace) | Seed | Games | Visits | Model | MC | TD |
|---|---|---|---|---|---|---|
| (20, 10, 0) | 11 | 100 | 6 | +0.33 | +0.33 | +0.17 |
| (20, 10, 0) | 11 | 1000 | 60 | +0.47 | +0.47 | +0.51 |
| (20, 10, 0) | 11 | 10000 | 606 | +0.42 | +0.42 | +0.44 |
| (20, 10, 0) | 22 | 100 | 4 | +0.50 | +0.50 | +0.17 |
| (20, 10, 0) | 22 | 1000 | 65 | +0.40 | +0.40 | +0.29 |
| (20, 10, 0) | 22 | 10000 | 633 | +0.42 | +0.42 | +0.09 |
| (20, 10, 0) | 33 | 100 | 5 | +0.80 | +0.80 | +0.33 |
| (20, 10, 0) | 33 | 1000 | 70 | +0.37 | +0.37 | +0.52 |
| (20, 10, 0) | 33 | 10000 | 616 | +0.45 | +0.45 | +0.49 |
| (19, 10, 0) | 11 | 100 | 7 | -0.30 | -0.29 | -0.28 |
| (19, 10, 0) | 11 | 1000 | 61 | -0.66 | -0.69 | -0.78 |
| (19, 10, 0) | 11 | 10000 | 447 | -0.73 | -0.74 | -0.72 |
| (19, 10, 0) | 22 | 100 | 2 | -0.25 | -0.50 | -0.08 |
| (19, 10, 0) | 22 | 1000 | 46 | -0.83 | -0.80 | -0.93 |
| (19, 10, 0) | 22 | 10000 | 441 | -0.77 | -0.78 | -0.83 |
| (19, 10, 0) | 33 | 100 | 4 | -0.55 | -0.50 | -0.23 |
| (19, 10, 0) | 33 | 1000 | 49 | -0.68 | -0.65 | -0.69 |
| (19, 10, 0) | 33 | 10000 | 496 | -0.75 | -0.74 | -0.79 |
| (18, 10, 0) | 11 | 100 | 6 | -0.18 | +0.00 | -0.16 |
| (18, 10, 0) | 11 | 1000 | 43 | -0.65 | -0.58 | -0.82 |
| (18, 10, 0) | 11 | 10000 | 415 | -0.76 | -0.74 | -0.94 |
| (18, 10, 0) | 22 | 100 | 4 | -1.00 | -1.00 | -0.34 |
| (18, 10, 0) | 22 | 1000 | 43 | -0.77 | -0.79 | -0.84 |
| (18, 10, 0) | 22 | 10000 | 444 | -0.72 | -0.72 | -0.78 |
| (18, 10, 0) | 33 | 100 | 2 | -1.00 | -1.00 | -0.19 |
| (18, 10, 0) | 33 | 1000 | 40 | -0.74 | -0.70 | -0.64 |
| (18, 10, 0) | 33 | 10000 | 441 | -0.73 | -0.73 | -0.83 |
| (4, 6, 0) | 11 | 100 | 0 | — | — | — |
| (4, 6, 0) | 11 | 1000 | 1 | -0.62 | -1.00 | +0.00 |
| (4, 6, 0) | 11 | 10000 | 1 | -0.69 | -1.00 | +0.00 |
| (4, 6, 0) | 22 | 100 | 0 | — | — | — |
| (4, 6, 0) | 22 | 1000 | 1 | -0.60 | +1.00 | -0.02 |
| (4, 6, 0) | 22 | 10000 | 6 | -0.40 | -0.17 | -0.17 |
| (4, 6, 0) | 33 | 100 | 0 | — | — | — |
| (4, 6, 0) | 33 | 1000 | 1 | -0.63 | -1.00 | -0.00 |
| (4, 6, 0) | 33 | 10000 | 3 | -0.46 | -0.33 | -0.09 |
| (4, 9, 0) | 11 | 100 | 0 | — | — | — |
| (4, 9, 0) | 11 | 1000 | 1 | -0.65 | +1.00 | +0.00 |
| (4, 9, 0) | 11 | 10000 | 1 | -0.49 | +1.00 | +0.00 |
| (4, 9, 0) | 22 | 100 | 0 | — | — | — |
| (4, 9, 0) | 22 | 1000 | 2 | -0.89 | -1.00 | +0.00 |
| (4, 9, 0) | 22 | 10000 | 9 | -0.51 | -0.56 | -0.21 |
| (4, 9, 0) | 33 | 100 | 0 | — | — | — |
| (4, 9, 0) | 33 | 1000 | 0 | — | — | — |
| (4, 9, 0) | 33 | 10000 | 5 | -0.48 | -0.20 | -0.13 |
| (12, 4, 1) | 11 | 100 | 0 | — | — | — |
| (12, 4, 1) | 11 | 1000 | 0 | — | — | — |
| (12, 4, 1) | 11 | 10000 | 1 | -0.67 | -1.00 | -0.07 |
| (12, 4, 1) | 22 | 100 | 0 | — | — | — |
| (12, 4, 1) | 22 | 1000 | 0 | — | — | — |
| (12, 4, 1) | 22 | 10000 | 2 | -0.62 | -0.50 | -0.04 |
| (12, 4, 1) | 33 | 100 | 0 | — | — | — |
| (12, 4, 1) | 33 | 1000 | 1 | -0.50 | +1.00 | +0.00 |
| (12, 4, 1) | 33 | 10000 | 4 | -0.57 | +0.00 | -0.10 |

