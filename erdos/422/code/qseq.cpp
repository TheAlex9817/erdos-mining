#include <bits/stdc++.h>
using namespace std;

int main(int argc, char** argv){
    if(argc<2){ fprintf(stderr,"usage: %s N [checkpoint_every] [out_prefix]\n", argv[0]); return 1; }
    long long N = atoll(argv[1]);
    long long ckpt = (argc>=3)? atoll(argv[2]) : 1000000LL;
    const char* prefix = (argc>=4)? argv[3] : "q";
    if(N<2){ fprintf(stderr,"N>=2\n"); return 1; }

    vector<int> Q; Q.resize(N+1);
    // bitset of attained values (values <= N)
    vector<unsigned char> seen; seen.assign(N+1, 0);

    Q[1]=1; Q[2]=1;
    seen[1]=1;
    long long distinct=1; // value 1 attained
    long long maxval=1;
    long long diedAt=-1;

    // checkpoint file
    char cpath[512]; snprintf(cpath,sizeof(cpath),"%s_ckpt.txt", prefix);
    FILE* cf = fopen(cpath,"w");
    if(!cf){ perror("ckpt"); return 1; }
    fprintf(cf,"n max_val distinct_attained\n");
    fflush(cf);

    for(long long n=3; n<=N; n++){
        int a = Q[n-1];
        int b = Q[n-2];
        long long i1 = n - a;
        long long i2 = n - b;
        if(i1<1 || i2<1 || i1>N || i2>N){ diedAt=n; fprintf(stderr,"DIED at n=%lld (i1=%lld i2=%lld)\n", n,i1,i2); break; }
        int v = Q[i1] + Q[i2];
        Q[n]=v;
        if(v>maxval) maxval=v;
        if(v>=0 && v<=N && !seen[v]){ seen[v]=1; distinct++; }
        if(n % ckpt == 0){
            fprintf(cf,"%lld %lld %lld\n", n, maxval, distinct);
            fflush(cf);
            fprintf(stderr,"n=%lld max=%lld distinct=%lld\n", n, maxval, distinct);
        }
    }
    // final
    long long last = (diedAt>0)? diedAt-1 : N;
    fprintf(cf,"%lld %lld %lld FINAL\n", last, maxval, distinct);
    fclose(cf);

    // write summary
    char spath[512]; snprintf(spath,sizeof(spath),"%s_summary.txt", prefix);
    FILE* sf = fopen(spath,"w");
    fprintf(sf,"N_requested=%lld\nN_computed=%lld\ndied=%s\nmax_value=%lld\ndistinct_attained=%lld\nmissing_in_[1,max]=%lld\nmissing_in_[1,N]=%lld\n",
        N, last, (diedAt>0)?"YES":"NO", maxval, distinct, (maxval-distinct), (N-distinct));
    fclose(sf);
    printf("N_computed=%lld died=%s max=%lld distinct=%lld missing_[1,max]=%lld missing_[1,N]=%lld\n",
        last, (diedAt>0)?"YES":"NO", maxval, distinct, (maxval-distinct), (N-distinct));
    return (diedAt>0)? 2 : 0;
}