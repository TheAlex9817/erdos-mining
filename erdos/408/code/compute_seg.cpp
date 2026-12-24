#include <bits/stdc++.h>
using namespace std;

int main(int argc, char** argv){
    if(argc<2){ fprintf(stderr,"usage: %s X [bfile]\n", argv[0]); return 1; }
    long long X = atoll(argv[1]);
    string bfile = (argc>=3)? argv[2] : "";
    // primes up to sqrt(X)
    int lim = (int)sqrt((double)X)+2;
    vector<char> isComp(lim+1,0);
    vector<int> primes;
    for(int i=2;i<=lim;i++){
        if(!isComp[i]) primes.push_back(i);
        for(int p: primes){ long long ip=1LL*i*p; if(ip>lim) break; isComp[ip]=1; if(i%p==0) break; }
    }
    vector<unsigned char> f(X+1,0);
    f[1]=1;
    const int BLOCK = 1<<20;
    long long L=1;
    while(L<=X){
        long long R = min((long long)X, L+BLOCK-1);
        int block = (int)(R-L+1);
        vector<int> phi(block), rem(block);
        for(int i=0;i<block;i++){ long long v=L+i; phi[i]=(int)v; rem[i]=(int)v; }
        for(int p: primes){
            if(1LL*p*p > R) break;
            long long start = ((L + p -1)/p)*p;
            if(start < 1LL*p*p) start = 1LL*p*p; // multiples below p^2 already handled? standard: start at first multiple >= max(L,p*p)? Actually need all multiples of p in [L,R], including p itself if L<=p. For p>=2 and L could be 1. If L<=p, start=p. But p*p may skip p. So start = first multiple >= L, but ensure >= p (i.e., p's first multiple p). Let's just first multiple >= L, min with? 
            start = ((L + p -1)/p)*p;
            if(start < (long long)p) start = p;
            for(long long j=start;j<=R;j+=p){
                int idx=(int)(j-L);
                if(rem[idx] % p == 0){
                    phi[idx] -= phi[idx]/p;
                    while(rem[idx] % p == 0) rem[idx]/=p;
                }
            }
        }
        for(int i=0;i<block;i++){
            long long n=L+i;
            if(n>X) break;
            if(rem[i]>1){ phi[i] -= phi[i]/rem[i]; }
            if(n==1) f[n]=1;
            else f[n]=(unsigned char)(f[phi[i]]+1);
        }
        L=R+1;
    }
    // histogram
    unsigned char maxf=1;
    for(long long n=1;n<=X;n++) if(f[n]>maxf) maxf=f[n];
    vector<long long> hist(maxf+2,0);
    for(long long n=1;n<=X;n++) hist[f[n]]++;
    long long firstMax=-1,lastMax=-1;
    for(long long n=1;n<=X;n++) if(f[n]==maxf){ if(firstMax<0) firstMax=n; lastMax=n; }
    vector<pair<long long,unsigned char>> records;
    unsigned char cur=0;
    for(long long n=1;n<=X;n++){ if(f[n]>cur){ cur=f[n]; records.push_back({n,cur}); } }
    long double sum=0,sumsq=0;
    for(long long n=1;n<=X;n++){ sum+=f[n]; sumsq+=(long double)f[n]*f[n]; }
    long double mean=sum/X, var=sumsq/X-mean*mean;

    char path[256];
    snprintf(path,sizeof(path),"results/summary_%lld.txt", X);
    FILE* fp=fopen(path,"w");
    fprintf(fp,"X=%lld\n",X);
    fprintf(fp,"maxf=%d firstMax=%lld lastMax=%lld\n",(int)maxf,firstMax,lastMax);
    fprintf(fp,"mean=%.12Lf variance=%.12Lf\n",mean,var);
    fprintf(fp,"records (n,f):");
    for(auto&r:records) fprintf(fp," (%lld,%d)", r.first, (int)r.second);
    fprintf(fp,"\n");
    fprintf(fp,"histogram k count:\n");
    for(int k=1;k<=(int)maxf;k++) fprintf(fp,"%d %lld\n",k,hist[k]);
    fclose(fp);

    snprintf(path,sizeof(path),"results/histogram_%lld.tsv", X);
    fp=fopen(path,"w");
    fprintf(fp,"k\tcount\n");
    for(int k=1;k<=(int)maxf;k++) fprintf(fp,"%d\t%lld\n",k,hist[k]);
    fclose(fp);

    // checkpoints
    vector<long long> cps;
    for(long long p=10;p<=X;p*=10) cps.push_back(p);
    if(cps.empty() || cps.back()!=X) cps.push_back(X);
    snprintf(path,sizeof(path),"results/checkpoints_%lld.tsv", X);
    fp=fopen(path,"w");
    fprintf(fp,"N\tmaxf\tfirstMax\tlastMax\tmean\tvariance\n");
    unsigned char cmax=0; long long cfirst=-1,clast=-1; long double csum=0,csumsq=0;
    vector<long long> chist(maxf+2,0);
    size_t ci=0; long long nextcp = cps.empty()? X : cps[0];
    for(long long n=1;n<=X;n++){
        unsigned char v=f[n];
        chist[v]++; csum+=v; csumsq+=(long double)v*v;
        if(v>cmax){ cmax=v; cfirst=n; clast=n; }
        else if(v==cmax){ clast=n; }
        if(n==nextcp){
            long double m=csum/n; long double va=csumsq/n-m*m;
            fprintf(fp,"%lld\t%d\t%lld\t%lld\t%.12Lf\t%.12Lf\n",n,(int)cmax,cfirst,clast,m,va);
            char hpath[256];
            snprintf(hpath,sizeof(hpath),"results/hist_%lld_%lld.tsv", X, n);
            FILE* hf=fopen(hpath,"w");
            fprintf(hf,"k\tcount\n");
            for(int k=1;k<=(int)cmax;k++) fprintf(hf,"%d\t%lld\n",k,chist[k]);
            fclose(hf);
            ci++; nextcp=(ci<cps.size())?cps[ci]:X+1;
            if(nextcp<=n) nextcp=n+1;
        }
    }
    fclose(fp);

    if(!bfile.empty()){
        FILE* bf=fopen(bfile.c_str(),"r");
        if(bf){
            long long idx; int val; long long mism=0,checked=0;
            while(fscanf(bf,"%lld %d",&idx,&val)==2){
                if(idx>=1 && idx<=X){ checked++; if((int)f[idx]!=val){ mism++; if(mism<=20) fprintf(stderr,"MISMATCH n=%lld got=%d expected=%d\n",idx,(int)f[idx],val);} }
            }
            fclose(bf);
            fprintf(stderr,"bfile checked=%lld mismatches=%lld\n",checked,mism);
        }
    }
    fprintf(stderr,"DONE X=%lld maxf=%d\n",X,maxf);
    return 0;
}
