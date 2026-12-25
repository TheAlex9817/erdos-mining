// Exact MITM violation check for one a, k=KMIN..KMAX: split B into halves,
// for each distribution i+(k-i) hash subsets of half1 size i, iterate half2.
// Disjointness automatic. Scaled integers L=lcm(1..73).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef __int128 i128; typedef unsigned __int128 u128;
static long long B[128];static int m,m1;static i128 W[128],target,Lglob;
static i128 gcd128(i128 a,i128 b){while(b){i128 t=a%b;a=b;b=t;}return a;}
#define HSIZE (1<<23)
static u128 *keys;static unsigned long long *masks;static unsigned char *used;
static unsigned long long hash128(u128 x){unsigned long long h=(unsigned long long)x*0x9e3779b97f4a7c15ULL;h^=(unsigned long long)(x>>64)*0xbf58476d1ce4e5b9ULL;h^=h>>29;return h&(HSIZE-1);}
static void hinsert(u128 key,unsigned long long mask){
 unsigned long long h=hash128(key);
 while(used[h]&&keys[h]!=key)h=(h+1)&(HSIZE-1);
 if(!used[h]){used[h]=1;keys[h]=key;masks[h]=mask;}
}
static int hfind(u128 key,unsigned long long*mask){
 unsigned long long h=hash128(key);
 while(used[h]){if(keys[h]==key){*mask=masks[h];return 1;}h=(h+1)&(HSIZE-1);}return 0;
}
static int K1,K2,found;static i128 lo1,hi1,lo2,hi2;static long long fa;
static void gen1(int idx,int ch,i128 sum,unsigned long long mask){
 if(ch==K1){if(sum>=lo1&&sum<=hi1)hinsert((u128)sum,mask);return;}
 int r=K1-ch;if(idx+r>m1)return;
 for(int i=idx;i<=m1-r;i++){i128 ns=sum+W[i];if(ns>hi1)continue;gen1(i+1,ch+1,ns,mask|(1ULL<<i));}
}
static void gen2(int idx,int ch,i128 sum,unsigned long long mask){
 if(found)return;
 if(ch==K2){if(sum<lo2||sum>hi2)return;unsigned long long om;
   if(hfind((u128)(target-sum),&om)){
     unsigned long long all=om|mask;printf("%lld",fa);
     for(int i=0;i<m;i++)if(all>>i&1)printf(" %lld",B[i]);printf("\n");found=1;}
   return;}
 int r=K2-ch;if(idx+r>m)return;
 for(int i=idx;i<=m-r;i++){i128 ns=sum+W[i];if(ns>hi2)continue;gen2(i+1,ch+1,ns,mask|(1ULL<<i));if(found)return;}
}
static double maxsum(int start,int end,int k){double s=0;for(int i=0;i<k;i++)s+=1.0/B[start+i];return s;}
static double minsum(int start,int end,int k){double s=0;for(int i=0;i<k;i++)s+=1.0/B[end-1-i];return s;}
int main(int argc,char**argv){
 fa=atoll(argv[1]);int KMIN=atoi(argv[2]),KMAX=atoi(argv[3]);
 m=argc-4;for(int i=0;i<m;i++)B[i]=atoll(argv[4+i]);
 m1=m/2;
 Lglob=1;for(int i=2;i<=85;i++)Lglob=Lglob/gcd128(Lglob,i)*i;
 for(int i=0;i<m;i++)W[i]=Lglob/B[i];
 target=Lglob/fa;double tgt=1.0/fa;
 keys=malloc(HSIZE*sizeof(u128));masks=malloc(HSIZE*8);used=malloc(HSIZE);
 for(int K=KMIN;K<=KMAX&&!found;K++){
  for(int i=0;i<=K&&!found;i++){
   K1=i;K2=K-i;
   if(K1>m1||K2>m-m1)continue;
   double mx1=maxsum(0,m1,K1),mn1=minsum(0,m1,K1),mx2=maxsum(m1,m,K2),mn2=minsum(m1,m,K2);
   if(mx1+mx2<tgt-1e-12||mn1+mn2>tgt+1e-12)continue;
   lo1=(i128)((tgt-mx2-1e-12)*(double)Lglob);hi1=(i128)((tgt-mn2+1e-12)*(double)Lglob);
   lo2=(i128)((tgt-mx1-1e-12)*(double)Lglob);hi2=(i128)((tgt-mn1+1e-12)*(double)Lglob);
   if(lo1<0)lo1=0;if(lo2<0)lo2=0;
   memset(used,0,HSIZE);
   gen1(0,0,0,0);gen2(m1,0,0,0);
  }
  fprintf(stderr,"a=%lld k=%d found=%d\n",fa,K,found);
 }
 return found?0:1;
}
