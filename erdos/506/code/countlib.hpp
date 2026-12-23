// Exact circle counting for finite point sets with integer coordinates.
// A circle is stored canonically as a(x^2+y^2)+b x+c y+d=0 with gcd(a,b,c,d)=1, a>0.
#pragma once
#include <vector>
#include <algorithm>
#include <numeric>
#include <cstdint>
typedef long long ll;
struct P { ll x, y; };
inline bool operator<(const P&u, const P&v){ return u.x!=v.x ? u.x<v.x : u.y<v.y; }
inline bool operator==(const P&u, const P&v){ return u.x==v.x && u.y==v.y; }
struct Circle { ll a,b,c,d; };
inline bool operator<(const Circle&u, const Circle&v){
  if(u.a!=v.a) return u.a<v.a; if(u.b!=v.b) return u.b<v.b;
  if(u.c!=v.c) return u.c<v.c; return u.d<v.d;
}
inline bool operator==(const Circle&u, const Circle&v){ return u.a==v.a&&u.b==v.b&&u.c==v.c&&u.d==v.d; }

// Determinant of 3x3 integer matrix in __int128.
static inline __int128 det3(ll a1,ll a2,ll a3,ll b1,ll b2,ll b3,ll c1,ll c2,ll c3){
  return (__int128)a1*((__int128)b2*c3-(__int128)b3*c2)
       - (__int128)a2*((__int128)b1*c3-(__int128)b3*c1)
       + (__int128)a3*((__int128)b1*c2-(__int128)b2*c1);
}
static inline ll gcd4(__int128 a,__int128 b,__int128 c,__int128 d){
  auto g=[](unsigned long long x,unsigned long long y){ while(y){ unsigned long long t=x%y; x=y; y=t;} return x; };
  auto ax=[]( __int128 v){ return v<0 ? (unsigned long long)(-v) : (unsigned long long)v; };
  unsigned long long g1=g(ax(a),ax(b)); unsigned long long g2=g(ax(c),ax(d)); return (ll)g(g1,g2);
}
// Circle through 3 non-collinear points; returns a=0 for collinear input.
inline Circle circleKey(P p1, P p2, P p3){
  ll s1=p1.x*p1.x+p1.y*p1.y, s2=p2.x*p2.x+p2.y*p2.y, s3=p3.x*p3.x+p3.y*p3.y;
  __int128 a = det3(p1.x,p1.y,1, p2.x,p2.y,1, p3.x,p3.y,1);
  if(a==0) return Circle{0,0,0,0};
  __int128 b = -det3(s1,p1.y,1, s2,p2.y,1, s3,p3.y,1);
  __int128 c =  det3(s1,p1.x,1, s2,p2.x,1, s3,p3.x,1);
  __int128 d = -det3(s1,p1.x,p1.y, s2,p2.x,p2.y, s3,p3.x,p3.y);
  ll g = gcd4(a,b,c,d);
  __int128 aa=a/g, bb=b/g, cc=c/g, dd=d/g;
  if(aa<0 || (aa==0 && bb<0) || (aa==0&&bb==0&&cc<0) || (aa==0&&bb==0&&cc==0&&dd<0)){ aa=-aa;bb=-bb;cc=-cc;dd=-dd; }
  return Circle{(ll)aa,(ll)bb,(ll)cc,(ll)dd};
}
inline bool onCircle(const Circle& C, P p){ return C.a*((__int128)p.x*p.x+(__int128)p.y*p.y)+C.b*p.x+C.c*p.y+C.d==0; }

// Number of distinct circles through >=3 points of pts; also returns the list.
inline std::vector<Circle> distinctCircles(const std::vector<P>& pts){
  std::vector<Circle> out;
  for(size_t i=0;i<pts.size();++i) for(size_t j=i+1;j<pts.size();++j) for(size_t k=j+1;k<pts.size();++k){
    Circle C = circleKey(pts[i],pts[j],pts[k]);
    if(C.a!=0) out.push_back(C);
  }
  std::sort(out.begin(),out.end());
  out.erase(std::unique(out.begin(),out.end()),out.end());
  return out;
}
