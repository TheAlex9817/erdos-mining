#include <bits/stdc++.h>
using namespace std;

int main(int argc, char** argv){
    if(argc<2){ fprintf(stderr,"usage: %s X [bfile]\n", argv[0]); return 1; }
    long long X = atoll(argv[1]);
    string bfile = (argc>=3)? argv[2] : "";
    // phi
    vector<int> phi(X+1,0);
    vector<int> primes; primes.reserve(X/10);
    vector<char> isComp(X+1,0);
    phi[1]=1;
    for(int i=2;i<=X;i++){
        if(!isComp[i]){ primes.push_back(i); phi[i]=i-1; }
        for(int p: primes){
            long long ip = 1LL*i*p;
            if(ip>X) break;
            isComp[ip]=1;
            if(i%p==0){ phi[ip]=phi[i]*p; break; }
            else phi[ip]=phi[i]*(p-1);
        }
    }
    // f
    vector<unsigned char> f(X+1,0);
    f[1]=1;
    // histogram dynamic
    // max f small; use vector<long long> hist sized later; first pass collect max
    unsigned char maxf=1;
    for(long long n=2;n<=X;n++){
        f[n] = (unsigned char)(f[phi[n]] + 1);
        if(f[n]>maxf) maxf=f[n];
    }
    vector<long long> hist(maxf+2,0);
    for(long long n=1;n<=X;n++) hist[f[n]]++;
    // first/last attaining max
    long long firstMax=-1,lastMax=-1;
    for(long long n=1;n<=X;n++) if(f[n]==maxf){ if(firstMax<0) firstMax=n; lastMax=n; }
    // records of running max
    vector<pair<long long,unsigned char>> records;
    unsigned char cur=0;
    for(long long n=1;n<=X;n++){ if(f[n]>cur){ cur=f[n]; records.push_back({n,cur}); } }
    // mean/variance
    long double sum=0, sumsq=0;
    for(long long n=1;n<=X;n++){ sum += f[n]; sumsq += (long double)f[n]*f[n]; }
    long double mean = sum/X;
    long double var = sumsq/X - mean*mean;
    // checkpoints powers of 10
    vector<long long> cps;
    for(long long p=10;p<=X;p*=10) cps.push_back(p);
    if(cps.empty() || cps.back()!=X) cps.push_back(X);

    // write summary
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

    // checkpoints file
    snprintf(path,sizeof(path),"results/checkpoints_%lld.tsv", X);
    fp=fopen(path,"w");
    fprintf(fp,"N\tmaxf\tfirstMax\tlastMax\tmean\n");
    // need per-checkpoint compute; recompute running
    unsigned char cmax=0; long long cfirst=-1,clast=-1;
    long double csum=0, csumsq=0;
    vector<long long> chist(maxf+2,0);
    size_t ci=0;
    long long nextcp = cps.empty()? X : cps[0];
    // We'll iterate and flush at each checkpoint
    // To keep memory, just loop again
    fclose(fp);
    // redo checkpoint loop
    cmax=0; cfirst=-1; clast=-1; csum=0; csumsq=0;
    fill(chist.begin(),chist.end(),0);
    fp=fopen(path,"w");
    fprintf(fp,"N\tmaxf\tfirstMax\tlastMax\tmean\tvariance\n");
    for(long long n=1;n<=X;n++){
        unsigned char v=f[n];
        chist[v]++;
        csum+=v; csumsq+=(long double)v*v;
        if(v>cmax){ cmax=v; cfirst=n; clast=n; }
        else if(v==cmax){ clast=n; }
        if(n==nextcp){
            long double m=csum/n;
            long double va=csumsq/n - m*m;
            fprintf(fp,"%lld\t%d\t%lld\t%lld\t%.12Lf\t%.12Lf\n",n,(int)cmax,cfirst,clast,m,va);
            // also write histogram snapshot
            char hpath[256];
            snprintf(hpath,sizeof(hpath),"results/hist_%lld_%lld.tsv", X, n);
            FILE* hf=fopen(hpath,"w");
            fprintf(hf,"k\tcount\n");
            for(int k=1;k<=(int)cmax;k++) fprintf(hf,"%d\t%lld\n",k,chist[k]);
            fclose(hf);
            // advance
            ci++;
            nextcp = (ci < cps.size()) ? cps[ci] : X+1;
            if(nextcp<=n) nextcp = n+1; // safety
        }
    }
    fclose(fp);

    // histogram file final
    snprintf(path,sizeof(path),"results/histogram_%lld.tsv", X);
    fp=fopen(path,"w");
    fprintf(fp,"k\tcount\n");
    for(int k=1;k<=(int)maxf;k++) fprintf(fp,"%d\t%lld\n",k,hist[k]);
    fclose(fp);

    // verify b-file if provided
    if(!bfile.empty()){
        FILE* bf=fopen(bfile.c_str(),"r");
        if(bf){
            long long idx; int val; long long mism=0; long long checked=0;
            while(fscanf(bf,"%lld %d",&idx,&val)==2){
                if(idx>=1 && idx<=X){
                    checked++;
                    if((int)f[idx]!=val){ mism++; if(mism<=20) fprintf(stderr,"MISMATCH n=%lld got=%d expected=%d\n",idx,(int)f[idx],val); }
                }
            }
            fclose(bf);
            fprintf(stderr,"bfile checked=%lld mismatches=%lld\n",checked,mism);
        }
    }
    fprintf(stderr,"DONE X=%lld maxf=%d\n",X,maxf);
    return 0;
}
