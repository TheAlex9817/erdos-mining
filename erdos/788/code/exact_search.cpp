// Exact exhaustive evaluation of
//   g(N) = min_{T subset {3,...,2N-1}} ( |T| + alpha(G_T) ),
// where G_T has vertex set {1,...,N} and edges {i,j}, i!=j, i+j in T.
// This is equivalent to OEIS A401830 at n = N+1 after B = {2n+t : t in T}.
// N <= 63 (sums <= 125) fit in unsigned __int128 sum masks and uint64_t
// vertex masks.  Single-threaded, exact branch-and-bound MIS (Tomita style).
#include <bits/stdc++.h>
using namespace std;

int N;
uint64_t compAdj[64];
int bestClique, cutoff;
vector<int> curSet, bestSet;

static inline void colorSort(uint64_t P, vector<int>& ord_, vector<int>& col_){
    int c = 0; uint64_t rem = P;
    while(rem){
        c++; uint64_t avail = rem;
        while(avail){
            int v = __builtin_ctzll(avail);
            ord_.push_back(v); col_.push_back(c);
            rem &= ~(1ull << v);
            avail &= ~(1ull << v);
            avail &= ~compAdj[v];
        }
    }
}
void expand(uint64_t P, int sz){
    if(bestClique >= cutoff) return;
    if(!P){ if(sz > bestClique){ bestClique = sz; bestSet = curSet; } return; }
    vector<int> ord_, col_; colorSort(P, ord_, col_);
    for(int i = (int)ord_.size() - 1; i >= 0; i--){
        if(sz + col_[i] <= bestClique) return;
        int v = ord_[i];
        if(!(P & (1ull << v))) continue;
        curSet.push_back(v);
        expand(P & compAdj[v], sz + 1);
        curSet.pop_back();
        if(bestClique >= cutoff) return;
        P &= ~(1ull << v);
    }
}
int alpha_with_set(unsigned __int128 Tbit, int cut, vector<int>& outSet){
    if(N == 0){ outSet.clear(); return 0; }
    for(int i = 0; i < N; i++){
        uint64_t a = 0; int vi = i + 1;
        for(int j = 0; j < N; j++) if(i != j){
            int s = vi + j + 1;
            if(!((Tbit >> s) & 1)) a |= 1ull << j;
        }
        compAdj[i] = a;
    }
    bestClique = 0; cutoff = cut; bestSet.clear(); curSet.clear();
    uint64_t all = (N == 64) ? ~0ull : ((1ull << N) - 1);
    expand(all, 0);
    outSet.clear();
    for(int v : bestSet) outSet.push_back(v + 1);
    return bestClique;
}

int main(int argc, char** argv){
    int N0 = argc > 1 ? atoi(argv[1]) : 0;
    int N1 = argc > 2 ? atoi(argv[2]) : (argc > 1 ? N0 : 12);
    for(N = N0; N <= N1; N++){
        int lo = 3, hi = 2 * N - 1;
        int M = max(0, hi - lo + 1);
        int bestN = N, bestAlpha = N; unsigned __int128 bestT = 0;
        vector<int> bestC;
        if(N <= 63){
            vector<int> c0;
            bestAlpha = alpha_with_set(0, 1000000, c0);
            bestC = c0; bestN = bestAlpha;
        }
        for(int k = 1; k < bestN && k <= M; k++){
            vector<int> idx(k); iota(idx.begin(), idx.end(), 0);
            int sums[260]; for(int q = 0; q < M; q++) sums[q] = lo + q;
            int cut = bestN - k;
            while(true){
                unsigned __int128 T = 0, RT = 0;
                for(int q = 0; q < k; q++){
                    T  |= ((unsigned __int128)1) << sums[idx[q]];
                    RT |= ((unsigned __int128)1) << (2 * (N + 1) - sums[idx[q]]);
                }
                if(T <= RT){
                    vector<int> out;
                    int a = alpha_with_set(T, cut, out);
                    if(a < cut){
                        bestN = k + a; bestT = T; bestAlpha = a; bestC = out;
                        cut = bestN - k;
                    }
                }
                int p = k - 1;
                while(p >= 0 && idx[p] == M - k + p) p--;
                if(p < 0) break;
                idx[p]++; for(int q = p + 1; q < k; q++) idx[q] = idx[q - 1] + 1;
            }
        }
        int kbest = 0;
        for(int s = lo; s <= hi; s++) if((bestT >> s) & 1) kbest++;
        printf("N=%d n=%d g=%d k=%d alpha=%d T=", N, N + 1, bestN, kbest, bestAlpha);
        bool first = true;
        for(int s = lo; s <= hi; s++) if((bestT >> s) & 1){
            if(!first) printf(",");
            printf("%d", s); first = false;
        }
        printf(" C=");
        for(int i = 0; i < (int)bestC.size(); i++) printf("%d%s", bestC[i], i + 1 < (int)bestC.size() ? "," : "");
        printf("\n");
        fflush(stdout);
    }
}
