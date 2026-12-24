#include <bits/stdc++.h>
using namespace std;

static int MAXP = 2000;
static int MAXM = 200000;

vector<int> primes;
vector<int> spfP; // for primes up to MAXP
vector<int> spfM; // for m up to MAXM

void sieve(int limit, vector<int>& spf) {
    spf.assign(limit+1, 0);
    for (int i = 2; i <= limit; i++) {
        if (spf[i] == 0) {
            spf[i] = i;
            if (i <= (int)sqrt((double)limit)+1)
                for (int j = i*i; j <= limit; j += i)
                    if (spf[j] == 0) spf[j] = i;
        }
    }
    for (int i = 2; i <= limit; i++) if (spf[i] == 0) spf[i] = i;
    // collect primes from spfP? done separately
}

int vp_central_binomial(long long n, int p) {
    int carries = 0;
    int c = 0;
    long long x = n;
    while (x > 0 || c) {
        int d = (int)(x % p);
        x /= p;
        int s = 2*d + c;
        if (s >= p) { carries++; c = 1; }
        else c = 0;
    }
    return carries;
}

int main(int argc, char** argv) {
    long long N = 100000;
    string outpath = "results/f_values.txt";
    if (argc >= 2) N = atoll(argv[1]);
    if (argc >= 3) outpath = argv[2];
    if (argc >= 4) MAXP = atoi(argv[3]);
    if (argc >= 5) MAXM = atoi(argv[4]);

    // sieve primes up to MAXP
    spfP.assign(MAXP+1, 0);
    for (int i = 2; i <= MAXP; i++) {
        if (spfP[i] == 0) {
            spfP[i] = i;
            primes.push_back(i);
            if ((long long)i*i <= MAXP)
                for (int j = i*i; j <= MAXP; j += i)
                    if (spfP[j] == 0) spfP[j] = i;
        }
    }
    for (int i = 2; i <= MAXP; i++) if (spfP[i] == 0) spfP[i] = i;

    // sieve spf up to MAXM
    spfM.assign(MAXM+1, 0);
    for (int i = 2; i <= MAXM; i++) {
        if (spfM[i] == 0) {
            spfM[i] = i;
            if ((long long)i*i <= MAXM)
                for (int j = i*i; j <= MAXM; j += i)
                    if (spfM[j] == 0) spfM[j] = i;
        }
    }
    for (int i = 2; i <= MAXM; i++) if (spfM[i] == 0) spfM[i] = i;

    ofstream out(outpath);
    out << "# n f(n)\n";

    vector<int> V(MAXP+1, -1);

    for (long long n = 1; n <= N; n++) {
        for (int p : primes) V[p] = -1;
        int answer = -1;
        for (int m = 2; m <= MAXM; m++) {
            // factor m
            int mm = m;
            bool divides = true;
            // iterate factors
            while (mm > 1) {
                int p = spfM[mm];
                int e = 0;
                while (mm % p == 0) { mm /= p; e++; }
                int v;
                if (p <= MAXP) {
                    if (V[p] == -1) V[p] = vp_central_binomial(n, p);
                    v = V[p];
                } else {
                    v = vp_central_binomial(n, p);
                }
                if (v < e) { divides = false; break; }
            }
            if (!divides) { answer = m; break; }
        }
        if (answer == -1) {
            fprintf(stderr, "not found n=%lld\n", n);
            return 1;
        }
        out << n << " " << answer << "\n";
        if (n % 50000 == 0) {
            fprintf(stderr, "done %lld\n", n);
            fflush(stderr);
        }
    }
    out.close();
    return 0;
}
