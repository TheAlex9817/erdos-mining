#include <bits/stdc++.h>
using namespace std;
long long phi_direct(long long n){
    long long res=n;
    long long x=n;
    for(long long p=2;p*p<=x;p++){
        if(x%p==0){
            while(x%p==0) x/=p;
            res -= res/p;
        }
    }
    if(x>1) res -= res/x;
    return res;
}
int f_direct(long long n){ int c=0; while(n>1){ n=phi_direct(n); c++; } return c+1; }
int main(){
    const long long M=200000;
    // segmented sieve phi
    int lim=(int)sqrt((double)M)+2;
    vector<char> isComp(lim+1,0); vector<int> primes;
    for(int i=2;i<=lim;i++){ if(!isComp[i]) primes.push_back(i); for(int p:primes){ long long ip=1LL*i*p; if(ip>lim) break; isComp[ip]=1; if(i%p==0) break;} }
    vector<unsigned char> fseg(M+1,0); fseg[1]=1;
    const int BLOCK=1<<16;
    long long L=1;
    while(L<=M){
        long long R=min((long long)M,L+BLOCK-1);
        int block=(int)(R-L+1);
        vector<int> phi(block),rem(block);
        for(int i=0;i<block;i++){ long long v=L+i; phi[i]=(int)v; rem[i]=(int)v; }
        for(int p:primes){
            if(1LL*p*p>R) break;
            long long start=((L+p-1)/p)*p; if(start<(long long)p) start=p;
            for(long long j=start;j<=R;j+=p){
                int idx=(int)(j-L);
                if(rem[idx]%p==0){ phi[idx]-=phi[idx]/p; while(rem[idx]%p==0) rem[idx]/=p; }
            }
        }
        for(int i=0;i<block;i++){
            long long n=L+i; if(n>M) break;
            if(rem[i]>1) phi[i]-=phi[i]/rem[i];
            if(n==1) fseg[n]=1; else fseg[n]=(unsigned char)(fseg[phi[i]]+1);
        }
        L=R+1;
    }
    // compare
    long long mism=0;
    for(long long n=1;n<=M;n++){
        int fd=f_direct(n);
        if(fd!=(int)fseg[n]){ mism++; if(mism<=10) fprintf(stderr,"MISMATCH n=%lld direct=%d seg=%d\n",n,fd,(int)fseg[n]); }
    }
    printf("M=%lld mismatches=%lld\n",M,mism);
    return mism?1:0;
}
