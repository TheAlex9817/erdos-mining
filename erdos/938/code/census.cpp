// Erdos #938: powerful numbers (p|n => p^2|n). Enumerate all powerful n <= X,
// sort, scan triples of consecutive terms n_k,n_{k+1},n_{k+2} for 3-term AP:
// 2*n_{k+1} == n_k + n_{k+2}.
// Usage: ./census X outfile
#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long ull;
typedef __int128 lll;

ull X;
vector<ull> primes;
vector<ull> nums;

void sieve(ull limit) {
    vector<char> is(limit+1, 1);
    is[0]=is[1]=0;
    for (ull i=2;i<=limit;i++) if (is[i]) {
        primes.push_back(i);
        for (ull j=i*i;j<=limit;j+=i) is[j]=0;
    }
}

void gen(size_t idx, ull cur) {
    nums.push_back(cur);
    for (size_t i=idx;i<primes.size();i++) {
        ull p=primes[i];
        if (p*p > X/cur) break; // p^2 * cur > X
        ull pe = p*p;
        while (true) {
            if (pe > X/cur) break;
            gen(i+1, cur*pe);
            if (pe > X/(p*cur)) break;
            pe *= p;
        }
    }
}

int main(int argc,char**argv){
    if(argc<3){fprintf(stderr,"usage: %s X outfile\n",argv[0]);return 1;}
    X=strtoull(argv[1],nullptr,10);
    sieve((ull)sqrtl((long double)X)+2);
    // keep primes <= sqrt(X)
    while(!primes.empty() && primes.back()*primes.back()>X) primes.pop_back();
    gen(0,1);
    sort(nums.begin(),nums.end());
    nums.erase(unique(nums.begin(),nums.end()),nums.end());
    // scan
    ofstream out(argv[2]);
    ull count=0;
    for (size_t k=0;k+2<nums.size();k++){
        if (2*nums[k+1]==nums[k]+nums[k+2]) {
            count++;
            out << nums[k] << " " << nums[k+1] << " " << nums[k+2] << "\n";
        }
    }
    // also write count to stderr
    fprintf(stderr,"X=%llu powerful_count=%zu ap_count=%llu\n",X,nums.size(),count);
    // write count file? just stdout
    printf("X=%llu powerful_count=%zu ap_count=%llu\n",X,nums.size(),count);
    return 0;
}
