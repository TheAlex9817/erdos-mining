#include <bits/stdc++.h>
using namespace std;
static vector<int> sieve_primes(int N){ vector<char> is(N+1,1); is[0]=is[1]=0; for(int i=2;(long long)i*i<=N;i++) if(is[i]) for(int j=i*i;j<=N;j+=i) is[j]=0; vector<int> ps; for(int i=2;i<=N;i++) if(is[i]) ps.push_back(i); return ps; }
static int vp_fact(int p,int m){ long long res=0,pk=p; while(pk<=m){ res+=m/pk; if(pk>(long long)m/p) break; pk*=p;} return (int)res; }
int main(int argc,char**argv){
    int N=atoi(argv[1]); string infile=argv[2];
    auto primes=sieve_primes(N);
    ifstream f(infile); string line; getline(f,line);
    int mism=0,total=0;
    // read records.csv or per_n: expect n,k,... maybe omega last? We'll read first two ints per line
    while(getline(f,line)){
        if(line.empty()) continue;
        // parse first two comma fields
        stringstream ss(line); string a,b; getline(ss,a,','); getline(ss,b,',');
        int n=stoi(a), k=stoi(b);
        int w=0;
        for(int p: primes){ if(p>n) break; int v=vp_fact(p,n)-vp_fact(p,k)-vp_fact(p,n-k); if(v>0) w++; }
        // if third field present compare
        string c; 
        if(getline(ss,c,',')){
            int expected=stoi(c);
            total++;
            if(expected!=w){ mism++; if(mism<20) fprintf(stderr,"MISMATCH n=%d k=%d expected=%d got=%d\n",n,k,expected,w); }
        }
    }
    fprintf(stderr,"checked %d pairs, mismatches=%d\n",total,mism);
    return 0;
}
