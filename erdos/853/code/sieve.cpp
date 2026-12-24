#include <bits/stdc++.h>
using namespace std;

int main(int argc, char** argv){
    long long X = 10000000LL;
    if (argc>1) X = atoll(argv[1]);
    const long long NBOUND = (argc>2) ? atoll(argv[2]) : 200000000LL;
    bool series = (argc>3 && string(argv[3])=="series");
    int sq = (int)ceil(sqrt((double)NBOUND))+10;
    vector<char> bs(sq+1,0);
    vector<int> base;
    for(int i=2;i<=sq;i++){
        if(!bs[i]){ base.push_back(i); for(long long j=(long long)i*i;j<=sq;j+=i) bs[j]=1; }
    }
    const int SEG = 1<<20;
    vector<char> comp(SEG);
    vector<int> firstocc;
    vector<char> have;
    auto ensure=[&](int g){
        int idx=g/2;
        if((int)have.size()<=idx){ have.resize(idx+1,0); firstocc.resize(idx+1,0); }
    };
    long long gapcount=0;
    long long lastprime=0;
    int runit=1;
    auto advance_r=[&](){ while(runit<(int)have.size() && have[runit]) runit++; };
    set<long long> ckpts;
    for(long long v=1000; v<=X; v*=10) ckpts.insert(v);
    ofstream fout("results/run.txt");
    auto checkpoint=[&](long long x){
        cout << "CKPT x=" << x << " r=" << (2*runit) << "\n";
        fout << "CKPT x=" << x << " r=" << (2*runit) << "\n";
        fout.flush();
    };
    ofstream fseries;
    if(series) fseries.open("results/rseries.txt");

    long long L=2;
    while(L < NBOUND && gapcount < X){
        long long R = min(L+SEG, NBOUND);
        fill(comp.begin(), comp.begin()+(R-L), 0);
        if(L<=1){
            if(0>=L && 0<R) comp[0-L]=1;
            if(1>=L && 1<R) comp[1-L]=1;
        }
        for(int p : base){
            if((long long)p*p > R) break;
            long long start = max((long long)p*p, (L/p + (L%p?1:0))* (long long)p);
            // simpler: 
            long long s = (L + p - 1)/p * (long long)p;
            if(s < (long long)p*p) s = (long long)p*p;
            for(long long j=s;j<R;j+=p) comp[j-L]=1;
        }
        for(long long i=L;i<R && gapcount<X;i++){
            if(!comp[i-L]){
                if(lastprime!=0){
                    long long g = i - lastprime;
                    gapcount++;
                    if(g%2==0){
                        ensure((int)g);
                        if(!have[g/2]){
                            have[g/2]=1;
                            if(firstocc[g/2]==0) firstocc[g/2]= (int)gapcount;
                        }
                        advance_r();
                    }
                    if(series){ fseries << gapcount << " " << (2*runit) << "\n"; }
                    if(ckpts.count(gapcount)) checkpoint(gapcount);
                }
                lastprime = i;
            }
        }
        L=R;
    }
    ofstream fo("results/firstocc.txt");
    for(size_t i=0;i<firstocc.size();i++){
        if(firstocc[i]!=0) fo << (2*i) << " " << firstocc[i] << "\n";
    }
    fo.close();
    ofstream fs("results/summary.txt");
    fs << "X=" << X << " gapcount=" << gapcount << " lastprime=" << lastprime << " r=" << (2*runit) << "\n";
    fs.close();
    cout << "DONE gapcount=" << gapcount << " lastprime=" << lastprime << " r=" << (2*runit) << "\n";
    return 0;
}
