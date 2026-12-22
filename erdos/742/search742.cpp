#include <bits/stdc++.h>
using namespace std;

struct Res { long long total=0, diam2=0, crit=0; int maxe=-1; long long maxcount=0; long long max_non_kab=0; vector<uint32_t> examples; };

static inline bool is_diam2(const array<uint8_t,8>& a, int n, bool& has_nonedge) {
    has_nonedge = false;
    for (int u=0;u<n;u++) for (int v=u+1;v<n;v++) {
        if (a[u] & (1u<<v)) continue;
        has_nonedge = true;
        if ((a[u] & a[v]) == 0) return false;
    }
    return has_nonedge; // diameter exactly 2 (not complete, connected via nonedge common neighbor)
}

static inline bool critical(const array<uint8_t,8>& a, int n) {
    // for every edge e, G-e must fail diameter<=2 (some pair has no direct/common-neighbor path)
    for (int u=0;u<n;u++) {
        uint8_t au = a[u];
        for (int v=u+1;v<n;v++) if (au & (1u<<v)) {
            array<uint8_t,8> b = a;
            b[u] &= ~(1u<<v); b[v] &= ~(1u<<u);
            bool still2 = true;
            for (int x=0;x<n && still2;x++) for (int y=x+1;y<n;y++) {
                if (b[x] & (1u<<y)) continue;
                if ((b[x] & b[y]) == 0) { still2 = false; break; }
            }
            if (still2) return false; // diameter did not increase
        }
    }
    return true;
}

static bool is_complete_bipartite(const array<uint8_t,8>& a, int n) {
    // connected bipartite with parts sizes a,b and all cross edges present
    int col[8]; fill(col,col+8,-1); col[0]=0; int cnt[2]={1,0};
    vector<int> q{0};
    for (size_t qi=0; qi<q.size(); qi++) {
        int u=q[qi];
        for (int v=0; v<n; v++) if (a[u]&(1u<<v)) {
            if (col[v]<0) { col[v]=col[u]^1; cnt[col[v]]++; q.push_back(v); }
            else if (col[v]==col[u]) return false;
        }
    }
    if ((int)q.size()!=n) return false;
    for (int u=0;u<n;u++) for (int v=u+1;v<n;v++) {
        bool cross = col[u]!=col[v];
        bool edge = (a[u]&(1u<<v))!=0;
        if (cross!=edge) return false;
    }
    return true;
}

static Res run_n(int n, int limit_lo_edges=-1) {
    Res r;
    vector<pair<int,int>> edges;
    for (int i=0;i<n;i++) for (int j=i+1;j<n;j++) edges.push_back({i,j});
    int M = edges.size();
    uint32_t total = 1u<<M;
    for (uint32_t mask=0; mask<total; mask++) {
        int pc = __builtin_popcount(mask);
        if (pc < limit_lo_edges) continue;
        r.total++;
        array<uint8_t,8> a{}; a.fill(0);
        uint32_t mm=mask;
        while(mm){ int b=__builtin_ctz(mm); mm&=mm-1; auto [u,v]=edges[b]; a[u]|=(1u<<v); a[v]|=(1u<<u); }
        bool hn=false;
        if (!is_diam2(a,n,hn)) continue;
        r.diam2++;
        if (!critical(a,n)) continue;
        r.crit++;
        if (pc > r.maxe) { r.maxe=pc; r.maxcount=1; r.max_non_kab=0; r.examples.clear(); r.examples.push_back(mask); }
        else if (pc == r.maxe) { r.maxcount++; if (r.examples.size()<5) r.examples.push_back(mask); }
        if (pc == n*n/4 && !is_complete_bipartite(a,n)) r.max_non_kab++;
    }
    return r;
}

int main(int argc, char** argv) {
    int lo = argc>1 ? atoi(argv[1]) : 3;
    int hi = argc>2 ? atoi(argv[2]) : 7;
    for (int n=lo; n<=hi; n++) {
        auto t0=chrono::steady_clock::now();
        Res r = run_n(n);
        double sec = chrono::duration<double>(chrono::steady_clock::now()-t0).count();
        cout << "n="<<n<<" graphs="<<r.total<<" diam2="<<r.diam2<<" critical="<<r.crit
             <<" max_edges="<<r.maxe<<" bound="<<(n*n/4)<<" extremal_count="<<r.maxcount
             <<" extremal_non_Kab_at_bound="<<r.max_non_kab
             <<" time_s="<<fixed<<setprecision(3)<<sec<<"\n";
    }
    return 0;
}
