// Exact beta(N,k) = min_{|T|=k} alpha(G_T) for sums T subset {3,...,2N-1}.
// Exhaustive over all k-subsets, using the reflection symmetry T -> 2(N+1)-T.
// Alpha is computed exactly by branch-and-bound maximum clique on the complement.
// N <= 63, sums <= 125 (unsigned __int128 masks), vertex masks uint64_t.
#include <bits/stdc++.h>
using namespace std;

int N; uint64_t compAdj[64]; int bestClique, cutoff;


static inline void colorSort(uint64_t P, vector<int>& ord_, vector<int>& col_){
    int c = 0; uint64_t rem = P;
    while(rem){
        c++; uint64_t avail = rem;
        while(avail){
            int v = __builtin_ctzll(avail);
            ord_.push_back(v); col_.push_back(c);
            rem &= ~(1ull << v); avail &= ~(1ull << v); avail &= ~compAdj[v];
        }
    }
}
void expand(uint64_t P, int sz){
    if(bestClique >= cutoff) return;
    if(!P){ if(sz > bestClique) bestClique = sz; return; }
    vector<int> ord_, col_; colorSort(P, ord_, col_);
    for(int i = (int)ord_.size() - 1; i >= 0; i--){
        if(sz + col_[i] <= bestClique) return;
        int v = ord_[i]; if(!(P & (1ull << v))) continue;
        expand(P & compAdj[v], sz + 1);
        if(bestClique >= cutoff) return;
        P &= ~(1ull << v);
    }
}
int alpha(unsigned __int128 T, int cut){
    for(int i = 0; i < N; i++){
        uint64_t a = 0; int vi = i + 1;
        for(int j = 0; j < N; j++) if(i != j){
            int s = vi + j + 1;
            if(!((T >> s) & 1)) a |= 1ull << j;
        }
        compAdj[i] = a;
    }
    bestClique = 0; cutoff = cut;
    uint64_t all = (N == 64) ? ~0ull : ((1ull << N) - 1);
    expand(all, 0);
    return bestClique;
}
int main(int argc, char** argv){
    int N0 = atoi(argv[1]), N1 = atoi(argv[2]);
    int K0 = argc > 3 ? atoi(argv[3]) : 1;
    int K1 = argc > 4 ? atoi(argv[4]) : 5;
    printf("N\tk\tbeta\tval\tT\n");
    for(N = N0; N <= N1; N++){
        int lo = 3, hi = 2 * N - 1;
        vector<int> S; for(int s = lo; s <= hi; s++) S.push_back(s);
        int M = S.size();
        for(int k = K0; k <= min(K1, M); k++){
            vector<int> idx(k); iota(idx.begin(), idx.end(), 0);
            int minAlpha = N; unsigned __int128 minT = 0; long long tested = 0;
            while(true){
                unsigned __int128 T = 0, RT = 0;
                for(int q = 0; q < k; q++){
                    T  |= ((unsigned __int128)1) << S[idx[q]];
                    RT |= ((unsigned __int128)1) << (2 * (N + 1) - S[idx[q]]);
                }
                if(T <= RT){
                    int a = alpha(T, minAlpha);
                    if(a < minAlpha){ minAlpha = a; minT = T; if(minAlpha == 0) break; }
                    tested++;
                }
                int p = k - 1;
                while(p >= 0 && idx[p] == M - k + p) p--;
                if(p < 0) break;
                idx[p]++; for(int q = p + 1; q < k; q++) idx[q] = idx[q - 1] + 1;
            }
            printf("%d\t%d\t%d\t%d\t", N, k, minAlpha, k + minAlpha);
            bool first = true;
            for(int s = lo; s <= hi; s++) if((minT >> s) & 1){
                if(!first) printf(",");
                printf("%d", s); first = false;
            }
            printf("\n"); fflush(stdout);
        }
    }
}
