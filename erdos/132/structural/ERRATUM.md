# Erratum (2026-12-21)

The external review of erdosproblemaday.com/submission/f4c2xm found a wrong step in Theorem A of README.md.

- The inequality C(n,2) <= n + (k-1)(n+1) is unjustified: a non-rare class has at least n+1 pairs, with no upper bound. Only k <= floor(n/2) follows, not k = floor(n/2).
- Hence the corollary "n <= g(k) is vacuous" and the "equivalent reformulation" are withdrawn as unproved.
- The reductions of n=8 and n=9 to their profiles remain valid but need the external input g(3) = 7 (maximum size of a planar 3-distance set): for n=8, k <= 4 and k <= 3 is impossible, so the profile is (1,9,9,9); for n=9, k = 4 and the 16 profiles with m_D <= 6 follow.
- The computations in n7/, n8/ and n9/ are unaffected as computations.
