#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long u64;
int main(int argc,char**argv){
    u64 X=strtoull(argv[1],nullptr,10);
    int thr= (argc>2)? atoi(argv[2]):3;
    u64 K=1; while((K+1)*(K+1)*(K+1)<=X) K++;
    vector<u64> sums; sums.reserve((size_t)K*(K+1)/2);
    for(u64 a=1;a<=K;a++){ u64 a3=a*a*a; if(a3>X) break;
        for(u64 b=1;b<=a;b++){ u64 s=a3+b*b*b; if(s>X) break; sums.push_back(s);}
    }
    sort(sums.begin(),sums.end());
    size_t i=0;
    while(i<sums.size()){
        u64 n=sums[i]; size_t j=i; while(j<sums.size() && sums[j]==n) j++;
        u64 f=j-i;
        if((int)f>=thr) printf("%llu %llu\n", (unsigned long long)n, (unsigned long long)f);
        i=j;
    }
    return 0;
}