/*
 * tau.h -- exact clique-transversal number of a small graph.
 *
 * Graph G on n <= 64 vertices, adjacency as 64-bit masks.
 * tau(G) = minimum size of a vertex set meeting every maximal clique of G
 *          with at least two vertices   (Erdos-Gallai-Tuza 1992).
 *
 * Definitions follow erdosproblems.com/151 and the Formal Conjectures file
 * FormalConjectures/ErdosProblems/151.lean (cliqueTransversalNumber).
 */
#ifndef TAU_H
#define TAU_H

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXN 64

typedef struct {
    int n;
    uint64_t adj[MAXN];
} Graph;

static inline int pc64(uint64_t x) { return __builtin_popcountll(x); }

/* graph6 input/output (n <= 62) */
int  g6_parse(const char *s, Graph *g);
void g6_print(const Graph *g, char *out);

/* maximal cliques with at least 2 vertices; returns the number written.
 * cl must have room for the true count (Moon-Moser: at most 3^(n/3)). */
int  maximal_cliques(const Graph *g, uint64_t *cl, int cap);

/* exact tau and the decision "tau <= k" */
int  tau_exact(const Graph *g);
int  tau_le(const Graph *g, int k);   /* 1 iff tau(G) <= k */

/* exact clique number and independence number */
int  omega_exact(const Graph *g);
int  alpha_exact(const Graph *g);

/* H(n) = max{k : R(3,k) <= n}, the least independence number of a
 * triangle-free graph on n vertices (EGT92's r(n)).  Exact for n <= 39
 * from R(3,k) = 3,6,9,14,18,23,28,36 (k = 2..9); -1 for n >= 40 where
 * R(3,10) is only known to lie in {40,41,42}. */
int  H_of(int n);

#endif
