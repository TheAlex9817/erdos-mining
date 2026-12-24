#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long u64;
typedef unsigned int u32;
typedef unsigned short u16;

static vector<char> is_comp;
static vector<u64> primes;

static void sieve_primes(u64 limit) {
    vector<char> comp(limit+1,0);
    for (u64 i=2;i<=limit;i++){
        if(!comp[i]){ primes.push_back(i); for(u64 j=i*i;j<=limit;j+=i) comp[j]=1; }
    }
}

static u64 isqrt_u64(u64 x){
    u64 r = (u64)sqrtl((long double)x);
    while (r*r > x) r--;
    while ((r+1)*(r+1) <= x) r++;
    return r;
}

int main(int argc, char** argv){
    if (argc < 2){ fprintf(stderr,"usage: %s k [high_offset]\n", argv[0]); return 1; }
    u64 k = strtoull(argv[1],nullptr,10);
    u64 N = k*k;
    u64 low = N - 2*k + 2;
    u64 high_offset = (argc>=3) ? strtoull(argv[2],nullptr,10) : 100*k;
    u64 high = N + high_offset;
    // ensure high >= low
    fprintf(stderr,"k=%llu N=%llu low=%llu high=%llu len=%llu\n",(unsigned long long)k,(unsigned long long)N,(unsigned long long)low,(unsigned long long)high,(unsigned long long)(high-low+1));
    u64 sqlim = isqrt_u64(high);
    sieve_primes(sqlim);
    fprintf(stderr,"primes up to %llu: %zu\n",(unsigned long long)sqlim, primes.size());

    size_t len = (size_t)(high - low + 1);
    vector<u64> rem(len);
    for (size_t i=0;i<len;i++) rem[i] = low + i;
    vector<u16> tau(len, 1);

    // segmented factor
    for (u64 p : primes){
        // first index
        u64 r = low % p;
        size_t idx = (r==0)?0:(size_t)(p - r);
        for (size_t i=idx; i<len; i += (size_t)p){
            u64 q = rem[i];
            u32 e=0;
            while (q % p == 0){ q/=p; e++; }
            rem[i]=q;
            tau[i] *= (u16)(e+1);
        }
    }
    // remaining >1 -> prime factor
    for (size_t i=0;i<len;i++){
        if (rem[i] > 1) tau[i] *= 2;
    }

    // hash tau segment (simple FNV? use sha256 via openssl? We'll compute a 64-bit mix and also write binary optional)
    // We'll compute a 64-bit checksum
    u64 checksum=0xcbf29ce484222325ULL;
    for (size_t i=0;i<len;i++){ checksum ^= tau[i]; checksum *= 0x100000001b3ULL; }

    // active deficits
    struct AD { u64 j; u64 d; u64 r; };
    vector<AD> active;
    u64 twoK = 2*k - 2;
    for (u64 j=1; j<=twoK; j++){
        u64 val = N - j;
        size_t idx = (size_t)(val - low);
        u64 d = tau[idx];
        if (d >= j){
            active.push_back({j,d,d-j});
        }
    }
    // E set
    set<u64> Eset;
    for (auto& a: active) Eset.insert(a.r);

    // reference orbit map
    unordered_map<u64,u64> ref;
    ref.reserve(1<<20);
    u64 x = N + 1;
    u64 idxref=0;
    vector<pair<u64,u64>> ref_squares;
    while (x <= high){
        size_t i = (size_t)(x-low);
        ref[x]=idxref;
        if (tau[i] % 2 == 1) ref_squares.push_back({x, tau[i]});
        x += tau[i];
        idxref++;
        if (idxref > 100000000ULL){ fprintf(stderr,"reference too long\n"); break; }
    }
    fprintf(stderr,"reference squares count=%zu\n", ref_squares.size());
    for (auto &sq : ref_squares) fprintf(stderr,"square=%llu tau=%llu\n",(unsigned long long)sq.first,(unsigned long long)sq.second);
    u64 ref_len = idxref;
    u64 ref_last = x - (x<=high?0:0); // last value before exceed? not needed

    // follow N
    auto follow = [&](u64 start)->pair<u64,u64>{ // returns steps, common value
        u64 cur=start;
        u64 steps=0;
        while (ref.find(cur)==ref.end()){
            if (cur > high){ return { (u64)-1, 0 }; }
            size_t i=(size_t)(cur-low);
            cur += tau[i];
            steps++;
            if (steps > 1000000000ULL){ return { (u64)-2, 0 }; }
        }
        return {steps, cur};
    };

    // follow each E
    vector<tuple<u64,u64,u64,u64>> joins; // r, steps, common, refidx
    bool all_ok=true;
    u64 maxsteps=0;
    for (u64 r : Eset){
        auto res = follow(N+r);
        if (res.first == (u64)-1 || res.first==(u64)-2){ all_ok=false; fprintf(stderr,"FAIL follow r=%llu (steps=%llu)\n",(unsigned long long)r,(unsigned long long)res.first); continue; }
        u64 ri = ref[res.second];
        joins.push_back(make_tuple(r,res.first,res.second,ri));
        if (res.first > maxsteps) maxsteps=res.first;
    }
    auto resN = follow(N);
    // print summary
    printf("k=%llu N=%llu low=%llu high=%llu len=%llu\n",(unsigned long long)k,(unsigned long long)N,(unsigned long long)low,(unsigned long long)high,(unsigned long long)len);
    printf("active_deficits=%zu frontier_endpoints=%zu\n", active.size(), Eset.size());
    printf("reference_length=%llu max_join_steps=%llu\n",(unsigned long long)ref_len,(unsigned long long)maxsteps);
    printf("N_follow: steps=%llu common=%llu refidx=%llu\n",(unsigned long long)resN.first,(unsigned long long)resN.second, (unsigned long long)(resN.second?ref[resN.second]:0));
    printf("all_frontier_meet=%s\n", all_ok?"true":"false");
    printf("checksum64=%016llx\n",(unsigned long long)checksum);
    // active table
    printf("ACTIVE:\n");
    for (auto& a: active){
        printf("j=%llu tau=%llu r=%llu\n",(unsigned long long)a.j,(unsigned long long)a.d,(unsigned long long)a.r);
    }
    printf("JOINS:\n");
    for (auto& t: joins){
        printf("r=%llu steps=%llu common=%llu refidx=%llu\n",(unsigned long long)get<0>(t),(unsigned long long)get<1>(t),(unsigned long long)get<2>(t),(unsigned long long)get<3>(t));
    }
    return all_ok?0:2;
}
