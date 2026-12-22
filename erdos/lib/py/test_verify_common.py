"""Tests for verify_common (standard library unittest only)."""

import random
import unittest
from itertools import combinations

from verify_common import (
    VerifyError,
    adversarial_mutations,
    build_adjacency,
    clique_number,
    complement,
    every_k_set_has_triangle,
    has_independent_set,
    has_triangle_free_set,
    independence_number,
    invariants,
    is_K_free,
    parse_edge_list,
    triangle_count,
    witness_report,
)

C5 = "0-1 1-2 2-3 3-4 4-0"
K4 = "0-1 0-2 0-3 1-2 1-3 2-3"
C17 = " ".join(f"{i}-{(i + 1) % 17}" for i in range(17))

# Same witness data as erdos/813/h18/WITNESSES.txt.
E17 = (
    "0-1 0-2 0-3 0-4 0-5 0-6 0-14 0-15 0-16 1-7 1-8 1-9 1-10 1-11 1-12 "
    "1-13 1-15 2-5 2-6 2-10 2-11 2-13 2-14 2-15 2-16 3-4 3-6 3-8 3-9 "
    "3-12 3-14 3-15 3-16 4-5 4-7 4-9 4-12 4-14 4-15 4-16 5-7 5-11 5-13 "
    "5-14 5-15 5-16 6-8 6-10 6-12 6-13 6-14 6-15 6-16 7-9 7-11 7-12 "
    "7-13 7-14 7-15 7-16 8-9 8-10 8-12 8-13 8-15 8-16 9-12 9-13 9-15 "
    "9-16 10-11 10-12 10-13 10-14 10-15 11-12 11-13 11-14 11-15 12-14 13-16"
)
E18K6 = (
    "0-1 0-2 0-3 0-4 0-5 0-6 0-14 0-15 0-16 0-17 1-7 1-8 1-9 1-10 1-11 "
    "1-12 1-13 1-15 1-17 2-5 2-6 2-10 2-11 2-13 2-14 2-15 2-16 2-17 3-4 "
    "3-6 3-8 3-9 3-12 3-14 3-15 3-16 3-17 4-5 4-7 4-9 4-12 4-14 4-15 "
    "4-16 4-17 5-7 5-11 5-13 5-14 5-15 5-16 5-17 6-8 6-10 6-12 6-13 "
    "6-14 6-15 6-16 6-17 7-9 7-11 7-12 7-13 7-14 7-15 7-16 7-17 8-9 "
    "8-10 8-12 8-13 8-15 8-16 8-17 9-12 9-13 9-15 9-16 9-17 10-11 10-12 "
    "10-13 10-14 10-15 10-17 11-12 11-13 11-14 11-15 11-17 12-14 12-17 "
    "13-16 13-17 14-17 15-17 16-17"
)


def graph(text, n=None):
    n, edges = parse_edge_list(text, n)
    return build_adjacency(n, edges)


class ParseTests(unittest.TestCase):
    def test_infers_n(self):
        n, edges = parse_edge_list("0-1 2-1")
        self.assertEqual(n, 3)
        self.assertEqual(edges, ((0, 1), (1, 2)))

    def test_comments_and_separators(self):
        n, edges = parse_edge_list("0-1, 1-2; # comment 2-2\n2-3")
        self.assertEqual(n, 4)
        self.assertEqual(edges, ((0, 1), (1, 2), (2, 3)))

    def test_empty(self):
        self.assertEqual(parse_edge_list(""), (0, ()))
        self.assertEqual(parse_edge_list("", 4), (4, ()))

    def test_rejects(self):
        for text in ["0-1 0-1", "0-0", "0-12", "0-x", "-1-0", "0-1-2", "1_0-2"]:
            with self.assertRaises(VerifyError, msg=text):
                parse_edge_list(text, 12)

    def test_build_adjacency_rejects(self):
        with self.assertRaises(VerifyError):
            build_adjacency(3, [(0, 3)])
        with self.assertRaises(VerifyError):
            build_adjacency(3, [(1, 1)])
        with self.assertRaises(VerifyError):
            build_adjacency(3, [(0, 1), (1, 0)])


class InvariantTests(unittest.TestCase):
    def test_c5(self):
        adj = graph(C5)
        self.assertEqual(invariants(adj)["edges"], 5)
        self.assertEqual(triangle_count(adj), 0)
        self.assertEqual(clique_number(adj), 2)
        self.assertEqual(independence_number(adj), 2)
        self.assertFalse(every_k_set_has_triangle(adj, 3))
        self.assertTrue(is_K_free(adj, 3))
        self.assertEqual(complement(complement(adj)), adj)

    def test_k4(self):
        adj = graph(K4)
        self.assertEqual(triangle_count(adj), 4)
        self.assertEqual(clique_number(adj), 4)
        self.assertEqual(independence_number(adj), 1)
        self.assertTrue(every_k_set_has_triangle(adj, 3))
        self.assertTrue(every_k_set_has_triangle(adj, 4))
        self.assertFalse(is_K_free(adj, 4))
        self.assertTrue(is_K_free(adj, 5))
        self.assertFalse(has_triangle_free_set(adj, 3))

    def test_k33(self):
        adj = graph(" ".join(f"{a}-{b}" for a in range(3) for b in range(3, 6)))
        self.assertEqual(triangle_count(adj), 0)
        self.assertEqual(clique_number(adj), 2)
        self.assertEqual(independence_number(adj), 3)

    def test_path_p4(self):
        adj = graph("0-1 1-2 2-3")
        self.assertEqual(independence_number(adj), 2)
        self.assertEqual(clique_number(adj), 2)
        self.assertEqual(triangle_count(adj), 0)

    def test_c5_triangle_free_but_not_independent(self):
        adj = graph(C5)
        self.assertTrue(has_triangle_free_set(adj, 5))
        self.assertFalse(has_independent_set(adj, 3))

    def test_vacuous_k(self):
        adj = graph(C5)
        self.assertTrue(every_k_set_has_triangle(adj, 6))

    def test_brute_force_random(self):
        rng = random.Random(1234)
        for _ in range(30):
            n = rng.randint(1, 9)
            edges = [(u, v) for u in range(n) for v in range(u + 1, n)
                     if rng.randrange(3) == 0]
            adj = build_adjacency(n, edges)
            edge_set = set(edges)
            max_clique = 0
            max_indep = 0
            for k in range(n + 1):
                for subset in combinations(range(n), k):
                    pairs = list(combinations(subset, 2))
                    if all((min(a, b), max(a, b)) in edge_set for a, b in pairs):
                        max_clique = max(max_clique, k)
                    if not any((min(a, b), max(a, b)) in edge_set for a, b in pairs):
                        max_indep = max(max_indep, k)
            self.assertEqual(clique_number(adj), max_clique)
            self.assertEqual(independence_number(adj), max_indep)


class Witness813Tests(unittest.TestCase):
    def test_e17(self):
        report = witness_report(E17, 17, every=7, k_free=5, alpha=3)
        self.assertEqual(report["failures"], [])
        self.assertEqual(report["edges"], 81)
        self.assertLessEqual(report["omega"], 4)

    def test_e18k6(self):
        report = witness_report(E18K6, 18, every=7, k_free=6,
                                clique_at_least=5, alpha=3)
        self.assertEqual(report["failures"], [])
        self.assertEqual(report["edges"], 98)
        self.assertEqual(report["omega"], 5)

    def test_dropped_edge_breaks_property(self):
        n, edges = parse_edge_list(E17, 17)
        broken = " ".join(f"{u}-{v}" for u, v in edges[1:])
        report = witness_report(broken, n, every=7)
        self.assertNotEqual(report["failures"], [])

    def test_c17_negative_control(self):
        adj = graph(C17)
        self.assertFalse(every_k_set_has_triangle(adj, 7))
        self.assertTrue(is_K_free(adj, 5))


class AdversarialTests(unittest.TestCase):
    def test_mutations_of_e17(self):
        base = graph(E17, 17)
        base_inv = invariants(base)
        seen = set()
        for name, text, well_formed in adversarial_mutations(E17, 17):
            seen.add(name)
            if not well_formed:
                with self.assertRaises(VerifyError, msg=name):
                    parse_edge_list(text, 17)
            else:
                n, edges = parse_edge_list(text, 17)
                adj = build_adjacency(n, edges)
                if name in ("original", "relabel-reverse"):
                    self.assertEqual(invariants(adj), base_inv)
        for required in ("original", "drop-edge", "add-edge", "duplicate-edge",
                         "self-loop", "out-of-range", "negative-vertex",
                         "bad-token", "relabel-reverse"):
            self.assertIn(required, seen)


if __name__ == "__main__":
    unittest.main()
