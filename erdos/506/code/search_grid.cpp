// Exhaustive search over all n-subsets of a g x g integer grid: minimize the
// number of distinct circles through >= 3 points, keeping only configurations
// that are not all collinear and not all concyclic (the problem's convention).
// Usage: search_grid n g [maxBest]
#include "countlib.hpp"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <omp.h>
#include <atomic>
#include <mutex>
#include <unordered_map>

int main(int argc, char** argv){
  int n = atoi(argv[1]), g = atoi(argv[2]);
  int best = argc > 3 ? atoi(argv[3]) : 1000;
  std::vector<P> grid;
  for(int x=0;x<g;++x) for(int y=0;y<g;++y) grid.push_back(P{x,y});
  int m = (int)grid.size();
  // Precompute circle key of every triple of grid points.
  int T = m*(m-1)*(m-2)/6;
  std::vector<int> t1(T), t2(T), t3(T);
  std::vector<Circle> tk(T);
  { int idx=0;
    for(int i=0;i<m;++i) for(int j=i+1;j<m;++j) for(int k=j+1;k<m;++k){
      tk[idx]=circleKey(grid[i],grid[j],grid[k]); t1[idx]=i; t2[idx]=j; t3[idx]=k; ++idx; }
  }
  // For fast per-subset lookup, precompute triple list per (i,j,k) index map.
  // Index of triple (i<j<k):
  std::vector<std::vector<int>> triOfPair(m, std::vector<int>()); // not used
  // Map: for each pair (i,j), list of (k, tripleIdx)
  std::vector<std::vector<std::pair<int,int>>> pairTri(m);
  // We use a flat map keyed by i*m*m + j*m + k via hash of sorted triple -> index
  // Simpler: triIdx[i][j][k] as vector<vector<vector<int>>> is heavy; use formula-free hash map:
  std::unordered_map<long long,int> tmap;
  tmap.reserve(T*2);
  for(int idx=0; idx<T; ++idx) tmap[( (long long)t1[idx]*m + t2[idx])*m + t3[idx]] = idx;

  std::atomic<int> gbest(best);
  std::mutex mu;
  std::vector<std::vector<P>> witnesses;

  std::vector<int> chosen(n);
  // Enumerate combinations by first index for parallelism.
  #pragma omp parallel
  {
    std::vector<Circle> keys; keys.reserve(n*(n-1)*(n-2)/6);
    std::vector<int> local(n);
    #pragma omp for schedule(dynamic,1)
    for(int first=0; first<m; ++first){
      if(first+n-1 >= m) continue;
      // combinations of remaining n-1 from first+1..m-1
      std::vector<int> rest(n-1);
      for(int i=0;i<n-1;++i) rest[i]=first+1+i;
      while(true){
        local[0]=first;
        for(int i=0;i<n-1;++i) local[i+1]=rest[i];
        // gather keys
        keys.clear();
        bool collinearAll = true;
        for(int a=0;a<n;++a) for(int b=a+1;b<n;++b) for(int c=b+1;c<n;++c){
          auto it = tmap.find(((long long)local[a]*m + local[b])*m + local[c]);
          Circle C = tk[it->second];
          if(C.a!=0) { keys.push_back(C); collinearAll=false; }
        }
        if(collinearAll) goto next;
        {
          std::sort(keys.begin(), keys.end());
          keys.erase(std::unique(keys.begin(),keys.end()), keys.end());
          int cnt=(int)keys.size();
          // all concyclic iff every point lies on keys[0]
          bool allConc=true;
          for(int i=0;i<n && allConc;++i) if(!onCircle(keys[0], grid[local[i]])) allConc=false;
          if(allConc) goto next;
          {
            int cur = gbest.load();
            if(cnt < cur){
              std::lock_guard<std::mutex> lk(mu);
              if(cnt < gbest.load()){
                gbest.store(cnt);
                witnesses.clear();
                std::vector<P> w; for(int i=0;i<n;++i) w.push_back(grid[local[i]]);
                witnesses.push_back(w);
              }
            } else if(cnt == gbest.load()){
              std::lock_guard<std::mutex> lk(mu);
              if(cnt == gbest.load()){
                std::vector<P> w; for(int i=0;i<n;++i) w.push_back(grid[local[i]]);
                if(witnesses.size() < 50) witnesses.push_back(w);
              }
            }
          }
        }
        next:
        // advance rest combination
        int i=n-2;
        while(i>=0 && rest[i]== m-(n-1-i)) --i;
        if(i<0) break;
        ++rest[i];
        for(int j=i+1;j<n-1;++j) rest[j]=rest[j-1]+1;
      }
    }
  }
  printf("n=%d grid=%dx%d best=%d\n", n, g, g, gbest.load());
  for(auto&w:witnesses){ printf("  cfg:"); for(auto&p:w) printf(" (%lld,%lld)",p.x,p.y); printf("\n"); }
  return 0;
}
