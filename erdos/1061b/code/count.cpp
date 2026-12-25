#include <bits/stdc++.h>
#include <omp.h>
using namespace std;

int main(int argc, char** argv){
    int X = (argc>1)? atoi(argv[1]) : 100000;
    int threads = (argc>2)? atoi(argv[2]) : 2;
    omp_set_num_threads(threads);
    vector<int> sigma(X+1,0);
    for(int i=1;i<=X;i++) for(int j=i;j<=X;j+=i) sigma[j]+=i;
    vector<int> cnt(X+1,0);
    #pragma omp parallel for schedule(static)
    for(int n=2;n<=X;n++){
        int s=sigma[n];
        int c=0;
        for(int a=1;2*a<n;a++){
            if(sigma[a]+sigma[n-a]==s) c+=2;
        }
        if((n%2==0)){
            int a=n/2;
            if(sigma[a]+sigma[a]==s) c+=1;
        }
        cnt[n]=c;
    }
    long long S=0;
    for(int n=1;n<=X;n++) S += cnt[n];
    printf("X=%d S=%lld threads=%d\n", X, S, threads);
    long long acc=0;
    for(int n=1;n<=X;n++){
        acc += cnt[n];
        int p=1;
        for(int k=1;k<=9;k++){ p*=10; if(n==p){ printf("S(10^%d)=%lld\n", k, acc); } }
        if(n==2000000||n==3000000||n==4000000||n==5000000){
            printf("S(%d)=%lld\n", n, acc);
        }
    }
    char fname[256];
    snprintf(fname,sizeof(fname),"cnt_%d.txt",X);
    FILE* f=fopen(fname,"w");
    for(int n=1;n<=X;n++) fprintf(f,"%d\n",cnt[n]);
    fclose(f);
    return 0;
}
