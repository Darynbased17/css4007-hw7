| Method | State / action | Sweep / pass | Paper | Program | Difference | Explanation |
|---|---|---|---|---|---|---|
| model | A | V1 | -0.333333 | -0.333333 | +0.00e+00 | match |
| model | B | V1 | 0.000000 | 0.000000 | +0.00e+00 | match |
| model | C | V1 | 0.000000 | 0.000000 | +0.00e+00 | match |
| model | D | V1 | 0.000000 | 0.000000 | +0.00e+00 | match |
| model | E | V1 | 0.000000 | 0.000000 | +0.00e+00 | match |
| model | A | V2 | -0.333333 | -0.333333 | +0.00e+00 | match |
| model | B | V2 | 0.000000 | 0.000000 | +0.00e+00 | match |
| model | C | V2 | 0.000000 | 0.000000 | +0.00e+00 | match |
| model | D | V2 | 0.000000 | 0.000000 | +0.00e+00 | match |
| model | E | V2 | 0.000000 | 0.000000 | +0.00e+00 | match |
| mc | A | final | -0.333333 | -0.333333 | +0.00e+00 | match |
| mc | B | final | 0.000000 | 0.000000 | +0.00e+00 | match |
| mc | C | final | 0.000000 | 0.000000 | +0.00e+00 | match |
| mc | D | final | 0.000000 | 0.000000 | +0.00e+00 | match |
| mc | E | final | 0.000000 | 0.000000 | +0.00e+00 | match |
| td | A | pass 1 | -0.080000 | -0.080000 | +0.00e+00 | match |
| td | B | pass 1 | -0.010000 | -0.010000 | -8.67e-18 | match |
| td | A | pass 2 | -0.140030 | -0.140030 | -2.78e-17 | match |
| td | B | pass 2 | -0.018100 | -0.018100 | -3.47e-18 | match |
| td | C | pass 2 | 0.000000 | 0.000000 | +0.00e+00 | match |
| td | D | pass 2 | 0.000000 | 0.000000 | +0.00e+00 | match |
| td | E | pass 2 | 0.000000 | 0.000000 | +0.00e+00 | match |
| q | A,hit | pass 1 | -0.080000 | -0.080000 | +0.00e+00 | match |
| q | B,stick | pass 1 | -0.080000 | -0.010000 | +7.00e-02 | paper slip at update 8: copied -0.08 from the row above; correct 0.1 + 0.1*(-1 - 0.1) = -0.01, which the paper itself uses as old value at update 10 |
| q | A,hit | pass 2 | -0.139220 | -0.139220 | +0.00e+00 | match |
| q | A,stick | pass 2 | 0.000000 | 0.000000 | +0.00e+00 | match |
| q | B,stick | pass 2 | -0.139220 | -0.018100 | +1.21e-01 | paper slip at update 16: copied -0.13922 from the row above; correct 0.091 + 0.1*(-1 - 0.091) = -0.0181, as in the paper's final Q table (papers/10.jpg) |
| q | B,hit | pass 2 | 0.000000 | 0.000000 | +0.00e+00 | match |
| q | C,hit | pass 2 | 0.000000 | 0.000000 | +0.00e+00 | match |
| q | C,stick | pass 2 | 0.000000 | 0.000000 | +0.00e+00 | match |
| q | D,hit | pass 2 | 0.000000 | 0.000000 | +0.00e+00 | match |
| q | D,stick | pass 2 | 0.000000 | 0.000000 | +0.00e+00 | match |
| q | E,hit | pass 2 | 0.000000 | 0.000000 | +0.00e+00 | match |
| q | E,stick | pass 2 | 0.000000 | 0.000000 | +0.00e+00 | match |
