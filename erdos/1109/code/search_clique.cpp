#include <bits/stdc++.h>
using namespace std;
using ull=unsigned long long;
int main(int argc,char**argv){
    if(argc<6){cerr<<"usage: search N k cls seconds seed [seedfile] [outfile]\n";return 1;}
    int N=stoi(argv[1]), k=stoi(argv[2]), cls=stoi(argv[3]);
    double seconds=stod(argv[4]); unsigned seed=stoul(argv[5]);
    string infile = argc>6?argv[6]:"";
    string outfile = argc>7?argv[7]:"";
    // squarefree sieve up to 2N
    int L=2*N+5;
    vector<uint8_t> bad(L+1,0);
    for(long long p=2;p*p<=L;p++){
        long long p2=p*p;
        for(long long m=p2;m<=L;m+=p2) bad[m]=1;
    }
    vector<int> V;
    V.reserve(N/4+10);
    for(int x=1;x<=N;x++){
        if(((x%4)+4)%4!=cls) continue;
        if(bad[2*x]) continue;
        V.push_back(x);
    }
    int n=V.size();
    if(k>n){cerr<<"k>n\n";return 2;}
    int W=(n+63)/64;
    vector<vector<ull>> conf(n, vector<ull>(W,0));
    auto addconf=[&](int i,int j){conf[i][j>>6]|=1ULL<<(j&63);conf[j][i>>6]|=1ULL<<(i&63);};
    // build conflicts: sum not squarefree
    for(int i=0;i<n;i++){
        int a=V[i];
        for(int j=i+1;j<n;j++){
            if(bad[a+V[j]]) addconf(i,j);
        }
    }
    auto isconf=[&](int i,int j)->int{return (conf[i][j>>6]>>(j&63))&1ULL;};
    vector<int> idxOfVal(N+1,-1);
    for(int i=0;i<n;i++) idxOfVal[V[i]]=i;
    // initial seed
    vector<int> sel; sel.reserve(k);
    vector<char> inS(n,0);
    if(!infile.empty()){
        ifstream fin(infile);
        vector<int> nums; int x;
        while(fin>>x){ if(x>=1&&x<=N&&idxOfVal[x]>=0) nums.push_back(idxOfVal[x]); }
        sort(nums.begin(),nums.end()); nums.erase(unique(nums.begin(),nums.end()),nums.end());
        if((int)nums.size()>k){
            // choose first k (smallest values) for minimizing max
            nums.resize(k);
        }
        for(int id:nums){sel.push_back(id); inS[id]=1;}
    }
    mt19937_64 rng(seed);
    // fill remaining randomly
    vector<int> all(n); iota(all.begin(),all.end(),0);
    shuffle(all.begin(),all.end(),rng);
    for(int id:all){ if((int)sel.size()>=k) break; if(!inS[id]) {sel.push_back(id); inS[id]=1;} }
    // unselected list
    vector<int> unsel; unsel.reserve(n-k);
    vector<int> posSel(n,-1), posUnsel(n,-1);
    for(int i=0;i<(int)sel.size();i++) posSel[sel[i]]=i;
    for(int id=0;id<n;id++) if(!inS[id]){posUnsel[id]=unsel.size();unsel.push_back(id);}
    auto eraseSel=[&](int id){int p=posSel[id]; int last=sel.back(); sel[p]=last; posSel[last]=p; sel.pop_back(); posSel[id]=-1;};
    auto addSel=[&](int id){posSel[id]=sel.size(); sel.push_back(id);};
    auto eraseUnsel=[&](int id){int p=posUnsel[id]; int last=unsel.back(); unsel[p]=last; posUnsel[last]=p; unsel.pop_back(); posUnsel[id]=-1;};
    auto addUnsel=[&](int id){posUnsel[id]=unsel.size(); unsel.push_back(id);};
    // compute initial conflicts and bad
    vector<int> badv(n,0);
    long long C=0;
    for(int id:sel){
        for(int w=0;w<W;w++){
            ull bits=conf[id][w];
            while(bits){int b=__builtin_ctzll(bits);bits&=bits-1;int u=w*64+b; if(u<n) badv[u]++;}
        }
    }
    for(int id:sel) C+=badv[id];
    C/=2;
    auto updateRem=[&](int s){
        for(int w=0;w<W;w++){
            ull bits=conf[s][w];
            while(bits){int b=__builtin_ctzll(bits);bits&=bits-1;int u=w*64+b; if(u<n) badv[u]--;}
        }
    };
    auto updateAdd=[&](int v){
        for(int w=0;w<W;w++){
            ull bits=conf[v][w];
            while(bits){int b=__builtin_ctzll(bits);bits&=bits-1;int u=w*64+b; if(u<n) badv[u]++;}
        }
    };
    auto start=chrono::steady_clock::now();
    auto deadline=start+chrono::milliseconds((long long)(seconds*1000));
    auto checkTime=[&](){return chrono::steady_clock::now()>=deadline;};
    long long iters=0;
    int bestC=C;
    vector<int> bestSel=sel;
    if(C==0){ goto done; }
    {
        // SA with periodic reheats/restarts
        double T=1.5;
        int stag=0;
        vector<int> candV; candV.reserve(64);
        vector<int> candS; candS.reserve(32);
        while(!checkTime()){
            for(int inner=0; inner<2000; inner++){
                iters++;
                if(C==0){ goto done; }
                // pick candidate v via tournament among unsel
                int v=-1;
                int t=unsel.size()<24?unsel.size():24;
                int bestb=INT_MAX;
                for(int a=0;a<t;a++){
                    int id=unsel[rng()%unsel.size()];
                    if(badv[id]<bestb || (badv[id]==bestb && (rng()&1))){bestb=badv[id];v=id;}
                }
                // pick s via tournament among sel, prefer high badv
                int s=-1, bs=-1;
                int ts=sel.size()<16?sel.size():16;
                for(int a=0;a<ts;a++){
                    int id=sel[rng()%sel.size()];
                    if(badv[id]>bs || (badv[id]==bs && (rng()&1))){bs=badv[id];s=id;}
                }
                int cf=isconf(s,v);
                int delta = -badv[s] + badv[v] - cf;
                bool accept=false;
                if(delta<=0) accept=true;
                else {
                    double prob=exp(-delta/T);
                    if((rng()%1000000)/1000000.0 < prob) accept=true;
                }
                if(accept){
                    // swap s out, v in
                    updateRem(s);
                    eraseSel(s); addUnsel(s); inS[s]=0;
                    updateAdd(v);
                    eraseUnsel(v); addSel(v); inS[v]=1;
                    C+=delta;
                    if(C<bestC){bestC=C; bestSel=sel; stag=0; if(C==0) goto done;}
                    else stag++;
                } else stag++;
                if((inner&255)==0){
                    T*=0.997;
                    if(T<0.05) T=0.05;
                }
            }
            // reheat or perturb if stuck
            if(stag>20000 && C>0){
                // random kicks
                for(int kick=0;kick<3 && C>0;kick++){
                    int v=unsel[rng()%unsel.size()];
                    int s=sel[rng()%sel.size()];
                    int cf=isconf(s,v);
                    int delta=-badv[s]+badv[v]-cf;
                    updateRem(s); eraseSel(s); addUnsel(s); inS[s]=0;
                    updateAdd(v); eraseUnsel(v); addSel(v); inS[v]=1;
                    C+=delta;
                }
                T=1.2; stag=0;
                if(C<bestC){bestC=C;bestSel=sel;}
            } else if(stag>5000){ T=0.8; stag=0; }
        }
    }
done:
    if(C==0){
        vector<int> vals;
        for(int id:sel) vals.push_back(V[id]);
        sort(vals.begin(),vals.end());
        cerr<<"FOUND conflict=0 iters="<<iters<<"\n";
        if(!outfile.empty()){
            ofstream fout(outfile);
            for(int x:vals) fout<<x<<"\n";
        } else {
            for(int x:vals) cout<<x<<" ";
            cout<<"\n";
        }
        return 0;
    } else {
        cerr<<"FAIL bestC="<<bestC<<" iters="<<iters<<"\n";
        return 3;
    }
}
