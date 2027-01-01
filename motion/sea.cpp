#include <cmath>
#include <algorithm>
using namespace std;
extern "C" void waves(double t,unsigned char *out){
 constexpr int N=1080,M=1080,K=19;
 float sx[K][N],cx[K][N],amp[K],dx[K],dy[K],om[K];
 for(int k=0;k<K;k++){
  float f=.017*pow(1.229,k),a=.9*sin(77.41*k+.6);
  dx[k]=f*cos(a);dy[k]=f*sin(a);om[k]=sqrt(490*f);
  amp[k]=34*pow(.759,k);
  for(int x=0;x<N;x++){double b=x*dx[k]+t*om[k]+k*k*153.77;sx[k][x]=sin(b);cx[k][x]=cos(b);}
 }
 int last[N]={};
 for(int j=0;j<=M+200;j++){
  float z=float(j)/M,depth=.09+.99*z,py=1300*log(depth);
  float h[N]={},nx[N]={},ny[N]={},crest[N]={};
  for(int k=0;k<K;k++){
   float a=amp[k]*sin(py*dy[k]),b=amp[k]*cos(py*dy[k]);
   for(int x=0;x<N;x++){
    float l=b*sx[k][x]+a*cx[k][x],g=b*cx[k][x]-a*sx[k][x];
    h[x]+=l;nx[x]+=g*dx[k];ny[x]+=g*dy[k];crest[x]+=l*dx[k];
   }
  }
  for(int x=0;x<N;x++){
   int Y=clamp(int(j-depth*h[x]),0,M-1);
   float p=nx[x],q=ny[x],glint=expf(-3*(p*p+(q-.63)*(q-.63)));
   float foam=clamp((crest[x]-.83f)*1.32f,0.f,1.f);
   float l=19+13*q+10*depth+glint*67+foam*122+17*expf(-8*z);
   for(int y=min(last[x],Y);y<=max(last[x],Y);y++){
    auto c=out+(y*N+x)*3;c[0]=clamp(l*.81f-9,4.f,255.f);c[1]=clamp(l+7,20.f,255.f);c[2]=clamp(l*1.11f+17,31.f,255.f);
   }
   last[x]=Y;
  }
 }
}

// Screen-space triangles with reciprocal depth, opaque linear coverage.
#include <vector>
extern "C" void mesh(float *p,int count,unsigned char *out){
 std::vector<float> depth(1080*1920,0);
 for(int i=0;i<count;i++,p+=12){
  int l=max(0,(int)floor(min({p[0],p[3],p[6]})));
  int r=min(1079,(int)ceil(max({p[0],p[3],p[6]})));
  int b=max(0,(int)floor(min({p[1],p[4],p[7]})));
  int t=min(1919,(int)ceil(max({p[1],p[4],p[7]})));
  float a=p[3]-p[0],c=p[4]-p[1],d=p[6]-p[0],e=p[7]-p[1],det=a*e-c*d;
  if(fabs(det)<1e-5)continue;
  for(int y=b;y<=t;y++)for(int x=l;x<=r;x++){
   float X=x+.5-p[0],Y=y+.5-p[1],u=(X*e-Y*d)/det,v=(a*Y-c*X)/det;
   if(u<0||v<0||u+v>1.00001)continue;
   float z=(1-u-v)*p[2]+u*p[5]+v*p[8];int j=y*1080+x;
   if(z<=depth[j])continue;
   depth[j]=z;
   for(int k=0;k<3;k++)out[j*3+k]=(unsigned char)p[9+k];
  }
 }
}
