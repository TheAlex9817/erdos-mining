#include <bits/stdc++.h>
using namespace std;
using u64=uint64_t;
int K=10; u64 X;
vector<uint8_t> chi;
vector<uint32_t> primes_small;
static inline void add_delta(u64 p,int delta){
    if(delta==0) return;
    delta%=K; if(delta<0) delta+=K;
    for(u64 pe=p; pe<=X; ){
        for(u64 m=pe;m<=X;m+=pe){
            int v=chi[m]+delta; if(v>=K) v-=K; chi[m]=(uint8_t)v;
        }
        if(pe>X/p) break; pe*=p;
    }
}
static void build_base(){
    vector<bool> comp(X+1,false);
    comp[0]=comp[1]=true;
    for(u64 i=2;i*i<=X;i++) if(!comp[i]) for(u64 j=i*i;j<=X;j+=i) comp[j]=true;
    u64 sq=sqrt((long double)X)+2; while(sq*sq<X) sq++;
    vector<uint32_t> primes; primes.reserve((size_t)(X/(log((double)X)-1.12)*1.05));
    for(u64 i=2;i<=X;i++){
        if(!comp[i]){ primes.push_back((uint32_t)i); if(i<=sq) primes_small.push_back((uint32_t)i); }
    }
    vector<bool>().swap(comp);
    fprintf(stderr,"primes=%zu\n",primes.size());
    chi.assign(X+2,0);
    for(uint32_t pp: primes){
        u64 p=pp;
        for(u64 pe=p;pe<=X;){
            for(u64 m=pe;m<=X;m+=pe) chi[m]++;
            if(pe>X/p) break; pe*=p;
        }
    }
    for(u64 i=0;i<=X;i++) chi[i]%=K;
}
static u64 first_pair(){
    const uint8_t* a=chi.data();
    for(u64 i=1;i<X;i++){
        if(a[i]==0 && a[i+1]==0) return i;
    }
    return X;
}
static void apply_E(const map<u64,int>& E,int sign){
    for(auto &kv:E){
        int d=(kv.second-1)%K;
        if(sign<0) d=(-d%K+K)%K;
        add_delta(kv.first,d);
    }
}
static vector<u64> factor_primes(u64 n){
    vector<u64> f;
    for(uint32_t pp: primes_small){
        u64 p=pp; if(p*p>n) break;
        if(n%p==0){ f.push_back(p); while(n%p==0) n/=p; }
    }
    if(n>1) f.push_back(n);
    return f;
}
static string key_of(const map<u64,int>& E){
    string s;
    for(auto &kv:E){ s+=to_string(kv.first); s.push_back(':'); s+=to_string(kv.second); s.push_back(','); }
    return s;
}
int main(int argc,char**argv){
    if(argc<5){fprintf(stderr,"usage: %s k X W rounds [startfile|-] [p:v...]\n",argv[0]);return 1;}
    K=atoi(argv[1]); X=strtoull(argv[2],0,10); int W=atoi(argv[3]); int R=atoi(argv[4]);
    string startfile=argc>5?argv[5]:"-";
    map<u64,int> start;
    if(startfile!="-"){
        ifstream in(startfile); string line;
        while(getline(in,line)){
            stringstream ss(line); string tok;
            while(ss>>tok){
                auto c=tok.find(':'); if(c==string::npos) continue;
                try{ u64 p=stoull(tok.substr(0,c)); int v=(stoi(tok.substr(c+1))%K+K)%K; start[p]=v; }catch(...){}
            }
        }
    }
    for(int i=6;i<argc;i++){
        string s=argv[i]; auto c=s.find(':'); if(c==string::npos) continue;
        start[stoull(s.substr(0,c))]=(stoi(s.substr(c+1))%K+K)%K;
    }
    if(start.count(5) && (start[5]%2!=0)){fprintf(stderr,"chi(5) must be even\n");return 1;}
    auto t0=chrono::steady_clock::now();
    build_base();
    auto t1=chrono::steady_clock::now();
    fprintf(stderr,"base built X=%llu time=%.2fs\n",(unsigned long long)X,chrono::duration<double>(t1-t0).count());
    struct Node{u64 score; map<u64,int> E;};
    vector<Node> beam;
    unordered_set<string> seen;
    u64 best_score=0; map<u64,int> bestE;
    // evaluate start
    apply_E(start,1);
    u64 sc0=first_pair();
    apply_E(start,-1);
    beam.push_back({sc0,start}); seen.insert(key_of(start));
    best_score=sc0; bestE=start;
    fprintf(stderr,"start score=%llu (t=%.1fs)\n",(unsigned long long)sc0,chrono::duration<double>(chrono::steady_clock::now()-t0).count());
    if(sc0>=X){
        // cannot move; just output
    }
    for(int rnd=0;rnd<R && best_score<X;rnd++){
        vector<Node> cand;
        for(auto &node: beam){
            if(node.score>=X) continue;
            u64 r=node.score;
            apply_E(node.E,1);
            vector<u64> fps=factor_primes(r);
            vector<u64> fq=factor_primes(r+1);
            fps.insert(fps.end(),fq.begin(),fq.end());
            sort(fps.begin(),fps.end()); fps.erase(unique(fps.begin(),fps.end()),fps.end());
            for(u64 p: fps){
                int cur=node.E.count(p)?node.E.at(p):1;
                for(int v=0;v<K;v++){
                    if(v==cur) continue;
                    if(p==5 && (v%2!=0)) continue;
                    int d=(v-cur)%K;
                    add_delta(p,d);
                    u64 sc=first_pair();
                    add_delta(p,-d);
                    map<u64,int> E2=node.E;
                    if(v==1) E2.erase(p); else E2[p]=v;
                    string key=key_of(E2);
                    if(!seen.insert(key).second) continue;
                    cand.push_back({sc,E2});
                }
            }
            apply_E(node.E,-1);
        }
        if(cand.empty()){ fprintf(stderr,"no candidates round %d\n",rnd); break; }
        sort(cand.begin(),cand.end(),[](const Node&a,const Node&b){
            if(a.score!=b.score) return a.score>b.score;
            return a.E.size()<b.E.size();
        });
        if((int)cand.size()>W) cand.resize(W);
        beam=cand;
        if(beam[0].score>best_score){ best_score=beam[0].score; bestE=beam[0].E; }
        fprintf(stderr,"round %d t=%.1fs top=",rnd,chrono::duration<double>(chrono::steady_clock::now()-t0).count());
        for(auto &nd:beam) fprintf(stderr,"%llu ",(unsigned long long)nd.score);
        fprintf(stderr,"best=%llu |E|=%zu\n",(unsigned long long)best_score,bestE.size());
    }
    {
        ofstream out("best_witness.txt");
        out<<best_score<<" ";
        for(auto &kv:bestE) out<<kv.first<<":"<<kv.second<<" ";
        out<<"\n";
    }
    printf("BEST score=%llu X=%llu |E|=%zu\n",(unsigned long long)best_score,(unsigned long long)X,bestE.size());
    for(auto &kv:bestE) printf("%llu:%d\n",(unsigned long long)kv.first,kv.second);
    return 0;
}
