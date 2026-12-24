/* Naive reference implementation: exact gcd(2^n-1,3^n-1) for every n <= N,
 * with no pruning whatsoever.  Used to cross-check the pruned census. */
#include <stdio.h>
#include <stdlib.h>
typedef struct { int _mp_alloc; int _mp_size; unsigned long *_mp_d; } mpz_struct;
typedef mpz_struct mpz_t[1];
extern void __gmpz_init(mpz_t);
extern void __gmpz_clear(mpz_t);
extern void __gmpz_ui_pow_ui(mpz_t, unsigned long, unsigned long);
extern void __gmpz_sub_ui(mpz_t, const mpz_t, unsigned long);
extern void __gmpz_gcd(mpz_t, const mpz_t, const mpz_t);
extern int __gmpz_cmp_ui(const mpz_t, unsigned long);
#define mpz_init __gmpz_init
#define mpz_clear __gmpz_clear
#define mpz_ui_pow_ui __gmpz_ui_pow_ui
#define mpz_sub_ui __gmpz_sub_ui
#define mpz_gcd __gmpz_gcd
#define mpz_cmp_ui __gmpz_cmp_ui
int main(int argc, char **argv) {
    int N = atoi(argv[1]);
    mpz_t a, b, g;
    mpz_init(a); mpz_init(b); mpz_init(g);
    for (int n = 1; n <= N; n++) {
        mpz_ui_pow_ui(a, 2, (unsigned long)n); mpz_sub_ui(a, a, 1);
        mpz_ui_pow_ui(b, 3, (unsigned long)n); mpz_sub_ui(b, b, 1);
        mpz_gcd(g, a, b);
        putchar(mpz_cmp_ui(g, 1) == 0 ? '1' : '0');
    }
    putchar('\n');
    mpz_clear(a); mpz_clear(b); mpz_clear(g);
    return 0;
}
