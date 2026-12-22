#include <bits/stdc++.h>
#include <omp.h>
using namespace std;

static inline bool is_diam2(const array<uint16_t,10>& a, int n) {
    bool has_nonedge=false;
    for (int u=0;u<n;u++) for (int v=u+1;v<n;v++) {
        if (a[u] & (1u<<v)) continue;
        has_nonedge=true;
        if ((a[u] & a[v]) == 0) return false;
    }
    return has_nonedge;
}

static inline bool critical(const array<uint16_t,10>& a, int n) {
    for (int u=0;u<n;u++) {
        uint16_t au = a[u];
        for (int v=u+1;v<n;v++) if (au & (1u<<v)) {
            array<uint16_t,10> b = a;
            b[u] &= ~(1u<<v); b[v] &= ~(1u<<u);
            bool still2 = true;
            for (int x=0;x<n && still2;x++) for (int y=x+1;y<n;y++) {
                if (b[x] & (1u<<y)) continue;
                if ((b[x] & b[y]) == 0) { still2 = false; break; }
            }
            if (still2) return false;
        }
    }
    return true;
}

int main(int argc, char** argv) {
    int n = argc>1 ? atoi(argv[1]) : 9;
    int lo_edges = argc>2 ? atoi(argv[2]) : (n*n/4 + 1);
    vector<pair<int,int>> edges;
    for (int i=0;i<n;i++) for (int j=i+1;j<n;j++) edges.push_back({i,j});
    int M = edges.size();
    unsigned long long total = 1ULL << M;
    long long checked=0, diam2=0, above=0;
    unsigned long long first=0;
    double t0 = omp_get_wtime();
    #pragma omp parallel for schedule(dynamic, 1<<20) reduction(+:checked,diam2,above)
    for (long long mm=0; mm < (long long)total; ++mm) {
        unsigned long long mask = (unsigned long long)mm;
        int pc = __builtin_popcountll(mask);
        if (pc < lo_edges) continue;
        checked++;
        array<uint16_t,10> a{}; a.fill(0);
        unsigned long long x=mask;
        while(x){ int b=__builtin_ctzll(x); x&=x-1; auto [u,v]=edges[b]; a[u]|=(1u<<v); a[v]|=(1u<<u); }
        if (!is_diam2(a,n)) continue;
        diam2++;
        if (!critical(a,n)) continue;
        above++;
        #pragma omp critical
        { if (first==0) first=mask; }
    }
    double dt = omp_get_wtime()-t0;
    cout << "n="<<n<<" lo_edges="<<lo_edges<<" checked="<<checked<<" diam2="<<diam2
         <<" critical_above_bound="<<above<<" first_mask="<<first<<" threads="<<omp_get_max_threads()
         <<" time_s="<<fixed<<setprecision(3)<<dt<<"\n";
    return 0;
}
