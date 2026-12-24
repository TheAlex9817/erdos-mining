// Independent verifier: simple sieve up to N (for moderate N) computing r at checkpoints.
#include <bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){
    long long X=atoll(argv[1]);
    long long N=atoll(argv[2]);
    vector<char> comp(N+1,0);
    // simple sieve
    for(long long i=2;i*i<=N;i++) if(!comp[i]) for(long long j=i*i;j<=N;j+=i) comp[j]=1;
    vector<int> firstocc;
    vector<char> have;
    auto ensure=[&](int g){int idx=g/2;if((int)have.size()<=idx){have.resize(idx+1,0);firstocc.resize(idx+1,0);}};
    long long gapcount=0,lastprime=0,runit=1;
    auto adv=[&](){while(runit<(int)have.size()&&have[runit])runit++;};
    long long ck=1000;
    for(long long i=2;i<=N && gapcount<X;i++){
        if(!comp[i]){
            if(lastprime!=0){
                long long g=i-lastprime; gapcount++;
                if(g%2==0){ensure((int)g);if(!have[g/2]){have[g/2]=1;if(firstocc[g/2]==0)firstocc[g/2]=(int)gapcount;}adv();}
                if(gapcount==ck){cout<<"CKPT x="<<gapcount<<" r="<<(2*runit)<<"\n";ck*=10;}
            }
            lastprime=i;
        }
    }
    ofstream fo("results/firstocc_verify.txt");
    for(size_t i=0;i<firstocc.size();i++) if(firstocc[i]!=0) fo<<(2*i)<<" "<<firstocc[i]<<"\n";
    fo.close();
    cout<<"DONE gapcount="<<gapcount<<" r="<<(2*runit)<<"\n";
    return 0;
}
