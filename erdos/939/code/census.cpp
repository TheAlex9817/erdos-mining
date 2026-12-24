#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long u64;
typedef __int128 l128;

static vector<u64> primes_upto(u64 L){
    vector<char> sieve(L+1,1);
    if(L>=0) sieve[0]=0; if(L>=1) sieve[1]=0;
    for(u64 i=2;i*i<=L;i++) if(sieve[i]) for(u64 j=i*i;j<=L;j+=i) sieve[j]=0;
    vector<u64> p; for(u64 i=2;i<=L;i++) if(sieve[i]) p.push_back(i);
    return p;
}

static void gen3pow(u64 X, vector<u64>& primes, vector<u64>& out, size_t idx, u64 cur){
    if(cur>X) return;
    out.push_back(cur);
    for(size_t j=idx;j<primes.size();j++){
        u64 p=primes[j];
        // p^3
        if(p > X) break;
        // compute p^3 carefully
        __int128 pp = (__int128)p*p*p;
        if(pp > X) break;
        u64 pe = (u64)pp;
        // multiply cur*pe may overflow? cur<=X<=1e12, pe<=X, product up to 1e24 overflow u64. Check before.
        if(cur > X / pe) { /* break out of exponent loop? primes sorted; if cannot multiply by p^3, larger p also no */ break; }
        // loop exponents e>=3
        u64 val = cur * pe;
        while(true){
            gen3pow(X, primes, out, j+1, val);
            // increase exponent
            if(val > X / p) break;
            val *= p;
            if(val > X) break;
        }
    }
}

int main(int argc,char**argv){
    u64 X=strtoull(argv[1],NULL,10);
    u64 L = (u64)cbrt((long double)X)+2;
    while((L+1)*(L+1)*(L+1) <= X) L++;
    while(L*L*L > X) L--;
    auto primes=primes_upto(L);
    vector<u64> nums;
    nums.reserve(100000);
    gen3pow(X, primes, nums, 0, 1);
    sort(nums.begin(),nums.end());
    nums.erase(unique(nums.begin(),nums.end()),nums.end());
    // hash set
    unordered_set<u64> S(nums.begin(),nums.end());
    S.reserve(nums.size()*2);
    // count unordered pairs a<b with a+b in S, gcd=1
    u64 count=0;
    vector<tuple<u64,u64,u64>> triples;
    for(size_t i=0;i<nums.size();i++){
        if(nums[i]==1) {} // 1 is 3-powerful? 1 has no primes, vacuously yes. Include? Problem positive 3-powerful; 1 usually included? Need decide. We'll include 1 for now.
        for(size_t j=i+1;j<nums.size();j++){
            u64 a=nums[i], b=nums[j];
            if(a > X - b) break; // sum overflow / >X
            u64 s=a+b;
            if(s>X) break;
            if(S.count(s)){
                if(std::__gcd(a,b)==1){
                    count++;
                    triples.emplace_back(a,b,s);
                }
            }
        }
    }
    // output
    printf("X=%llu N=%zu count=%llu\n", (unsigned long long)X, nums.size(), (unsigned long long)count);
    // write triples to file argv[2]
    if(argc>2){
        FILE*f=fopen(argv[2],"w");
        for(auto&t:triples){
            fprintf(f,"%llu %llu %llu\n",(unsigned long long)get<0>(t),(unsigned long long)get<1>(t),(unsigned long long)get<2>(t));
        }
        fclose(f);
    }
    // also write nums count
    return 0;
}
