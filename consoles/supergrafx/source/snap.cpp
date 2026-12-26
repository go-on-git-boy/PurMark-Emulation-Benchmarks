// snap K W H COLOURS < pictures rgba > pictures rgba : every colour becomes the nearest one the console has (8 steps each of red, green, blue), hue before brightness. No mixing, no dots
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstring>
#include <vector>
#include <algorithm>
using namespace std; typedef unsigned char u8;
static void yuv(int r,int g,int b,float* o) { o[0]=.3f*r+.59f*g+.11f*b; o[1]=(r-o[0]); o[2]=(b-o[0])*.8f; int M=max(r,max(g,b)),m=min(r,min(g,b)),d=M-m; float h=d==0?0:M==r?60.f*(g-b)/d:M==g?120+60.f*(b-r)/d:240+60.f*(r-g)/d; o[3]=h; o[4]=d; }
static float LK=getenv("LK")?atof(getenv("LK")):1.5f,CK=getenv("CK")?atof(getenv("CK")):1.2f;
static float cost(const float* a,const float* b,float HK) { float l=a[0]-b[0],u=a[1]-b[1],v=a[2]-b[2],n=sqrtf(a[1]*a[1]+a[2]*a[2])+6,x=(a[1]*b[2]-a[2]*b[1])/n; float H=fabsf(a[3]-b[3]); H=fmodf(H,360); if (H>180) H=360-H; if (H>40||b[4]==0) H=40; float q=min(a[4]/50.f,1.f); (void)n; (void)x; return l*l*LK+(u*u+v*v)*CK+HK*H*H*q*q; }
int main(int c,char** v) { int K=atoi(v[1]),W=atoi(v[2]),H=atoi(v[3]),NC=atoi(v[4]); float HK=getenv("HK")?atof(getenv("HK")):4; size_t N=(size_t)K*W*H; vector<u8> in(N*4); if (fread(in.data(),1,N*4,stdin)!=N*4) return 1;
	vector<float> p(512*5); for (int i=0;i<512;i++) yuv((i>>6)*255/7,(i>>3&7)*255/7,(i&7)*255/7,&p[i*5]);
	vector<double> h(32768); for (size_t i=0;i<N;i++) h[(in[i*4]>>3)<<10|(in[i*4+1]>>3)<<5|in[i*4+2]>>3]++; vector<int> lut(32768);
	auto near=[&](const vector<int>& L) { for (int i=0;i<32768;i++) if (h[i]) { float q[5]; yuv((i>>10)*255/31,(i>>5&31)*255/31,(i&31)*255/31,q); float bd=1e30; for (int e:L) { float d=cost(q,&p[e*5],HK); if (d<bd) bd=d,lut[i]=e; } } };
	vector<int> all; for (int i=0;i<512;i++) { char q[8]; sprintf(q,"%d%d%d",i>>6,i>>3&7,i&7); if (!getenv("BAN")||!strstr(getenv("BAN"),q)) all.push_back(i); } near(all); 
	for (;;) { vector<double> n(512); int u=0; for (int i=0;i<32768;i++) n[lut[i]]+=h[i]; vector<int> L; for (int i=0;i<512;i++) if (n[i]>0) L.push_back(i); u=L.size(); if (u<=NC) break; // the one that is missed least goes
		int bi=0; double bc=1e300; for (int e:L) { float m=1e30; for (int f:L) if (f!=e) m=min(m,cost(&p[e*5],&p[f*5],HK)); double g=pow(n[e],.6)*m; if (g<bc) bc=g,bi=e; } vector<int> L2; for (int e:L) if (e!=bi) L2.push_back(e); near(L2); }
	for (size_t i=0;i<N;i++) { int e=lut[(in[i*4]>>3)<<10|(in[i*4+1]>>3)<<5|in[i*4+2]>>3]; in[i*4]=(e>>6)*255/7; in[i*4+1]=(e>>3&7)*255/7; in[i*4+2]=(e&7)*255/7; }
	fwrite(in.data(),1,N*4,stdout); }
