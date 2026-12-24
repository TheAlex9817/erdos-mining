#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long u64;
int main(int argc,char**argv){
    u64 X=7000000000000ULL;
    if(argc>1) X=strtoull(argv[1],nullptr,10);
    // read target n from argv2? We'll hardcode list via stdin
    vector<u64> targets;
    if(argc>2){
        // parse comma/space separated from argv[2]
        char* s=argv[2];
        char* tok=strtok(s," ,");
        while(tok){ targets.push_back(strtoull(tok,nullptr,10)); tok=strtok(nullptr," ,"); }
    }
    u64 K=1; while((K+1)*(K+1)*(K+1)<=X) K++;
    // for each target, collect pairs
    for(u64 n: targets){
        vector<pair<u64,u64>> ps;
        for(u64 a=1; a<=K; a++){
            u64 a3=a*a*a;
            if(a3>n) break;
            u64 rem=n-a3;
            // check if rem is cube
            u64 b=round(cbrt((double)rem));
            // adjust
            while(b>0 && b*b*b>rem) b--;
            while((b+1)*(b+1)*(b+1)<=rem) b++;
            if(b>=1 && b<=a && b*b*b==rem) ps.push_back({a,b});
        }
        printf("n=%llu partition_count=%zu\n", (unsigned long long)n, ps.size());
        for(auto &p: ps) printf("  %llu^3 + %llu^3 = %llu\n", (unsigned long long)p.first, (unsigned long long)p.second, (unsigned long long)n);
    }
    return 0;
}