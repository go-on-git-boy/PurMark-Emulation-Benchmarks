// bg OUTPREFIX K W H G LAMBDA LOOP(0/1) [NPAL] < K pictures rgba : background key pictures -> tiles, palettes, a map a key. G: how many keys a tile stays without being used
// writes PREFIX.pal (u16 16x16, GGGRRRBBB), PREFIX.tiles (u8 n x 64), PREFIX.map (u16 tile, u8 pal a cell), PREFIX.rgb (what it looks like)
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <algorithm>
#include <string>
#include <unordered_map>
using namespace std; typedef unsigned char u8; typedef unsigned short u16;
static const float CW[3]={1.0f,1.6f,.8f}; // weights, colours are kept already multiplied
struct C3 { float c[3]; }; static float d2(const float* a,const float* b) { float x=a[0]-b[0],y=a[1]-b[1],z=a[2]-b[2]; return x*x+y*y+z*z; }
static float lev(int v,int k) { return v*36.43f*CW[k]; }
int NP=16; static float P[16][16][3]; static int PQ[16][16][3]; static int PN=16;
static const int B4[16]={0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5};
static float DS=.75f;
static void dither(const float* s,int p,u8* o,float* dec) { for (int i=0;i<64;i++) { int x=i&7,y=i>>3; float e[3]={0,0,0}; int c[16]; const int N=8; for (int n=0;n<N;n++) { float t[3]; for (int k=0;k<3;k++) t[k]=s[i*3+k]+e[k]*DS; int b=0; float bd=1e30; for (int q=0;q<PN;q++) { float d=d2(t,P[p][q]); if (d<bd) bd=d,b=q; } c[n]=b; for (int k=0;k<3;k++) e[k]+=s[i*3+k]-P[p][b][k]; }
	sort(c,c+N,[&](int a,int b) { float A=P[p][a][0]+2*P[p][a][1]+.5f*P[p][a][2],B=P[p][b][0]+2*P[p][b][1]+.5f*P[p][b][2]; return A<B||(A==B&&a<b); }); int q=c[B4[(y&3)*4+(x&3)]*N/16]; o[i]=q; if (dec) memcpy(dec+i*3,P[p][q],12); } }
static void feat(const float* s,float* f) { for (int y=0;y<4;y++) for (int x=0;x<4;x++) for (int k=0;k<3;k++) f[(y*4+x)*3+k]=(s[(y*16+x*2)*3+k]+s[(y*16+x*2+1)*3+k]+s[(y*16+x*2+8)*3+k]+s[(y*16+x*2+9)*3+k])*.5f; }
static float PK=0; static float df(const float* a,const float* b) { float s=0,m=0; for (int i=0;i<48;i++) { float d=a[i]-b[i]; d*=d; s+=d; if (d>m) m=d; } return s+PK*m; }
static float draw_(const float* a,const float* b) { float s=0; for (int i=0;i<192;i++) { float d=a[i]-b[i]; s+=d*d; } return s; }
struct T { u8 px[64]; int pal; float f[48]; float raw[192]; int last; };
int main(int c,char** v) { string pre=v[1]; int K=atoi(v[2]),W=atoi(v[3]),H=atoi(v[4]),G=atoi(v[5]); float L=atof(v[6]); int loop=atoi(v[7]); if (c>8) NP=atoi(v[8]); if (getenv("DS")) DS=atof(getenv("DS")); PK=getenv("PK")?atof(getenv("PK")):3; float MU=getenv("MU")?atof(getenv("MU")):0; float RAW=getenv("RAW")?atof(getenv("RAW")):.12f;
	int SKY=getenv("SKY")?atoi(getenv("SKY")):0; float EY=getenv("EY")?atof(getenv("EY")):1,EC=getenv("EC")?atof(getenv("EC")):300;
	vector<u8> vis; int CX=W/8,CY=H/8,N=K*CX*CY; vector<u8> in((size_t)K*W*H*4); if (fread(in.data(),1,in.size(),stdin)!=in.size()) { fprintf(stderr,"short\n"); return 1; }
	vis.assign(N,1); if (getenv("MASK")) { FILE* m=fopen(getenv("MASK"),"rb"); if (fread(vis.data(),1,N,m)!=(size_t)N) fprintf(stderr,"mask\n"); fclose(m); }
	vector<float> src((size_t)N*192); for (int k=0;k<K;k++) for (int cy=0;cy<CY;cy++) for (int cx=0;cx<CX;cx++) { float* o=&src[((size_t)(k*CY+cy)*CX+cx)*192]; for (int i=0;i<64;i++) for (int q=0;q<3;q++) o[i*3+q]=in[(((size_t)k*H+cy*8+(i>>3))*W+cx*8+(i&7))*4+q]*CW[q]; }
	// palettes
	srand(1); vector<int> s; for (int i=0;i<N;i++) if (vis[i]) s.push_back(i); for (int i=(int)s.size()-1;i>0;i--) swap(s[i],s[rand()%(i+1)]); if (s.size()>5000) s.resize(5000); int S=s.size(); vector<int> as(S);
	{ // start: clusters of tile means and spread
		vector<vector<float>> f(S,vector<float>(6)); for (int i=0;i<S;i++) { float* t=&src[(size_t)s[i]*192]; for (int k=0;k<3;k++) { float m=0,q=0; for (int j=0;j<64;j++) m+=t[j*3+k]; m/=64; for (int j=0;j<64;j++) q+=(t[j*3+k]-m)*(t[j*3+k]-m); f[i][k]=m; f[i][3+k]=sqrtf(q/64)*1.2f; } }
		vector<vector<float>> ce; ce.push_back(f[0]); vector<float> dm(S,1e30f); while ((int)ce.size()<NP) { double sum=0; for (int i=0;i<S;i++) { float d=0; for (int k=0;k<6;k++) d+=(f[i][k]-ce.back()[k])*(f[i][k]-ce.back()[k]); dm[i]=min(dm[i],d); sum+=dm[i]; } double r=rand()/(RAND_MAX+1.)*sum; int i=0; while (i<S-1&&(r-=dm[i])>0) i++; ce.push_back(f[i]); }
		for (int it=0;it<20;it++) { for (int i=0;i<S;i++) { float bd=1e30; for (int p=0;p<NP;p++) { float d=0; for (int k=0;k<6;k++) d+=(f[i][k]-ce[p][k])*(f[i][k]-ce[p][k]); if (d<bd) bd=d,as[i]=p; } } vector<vector<float>> z(NP,vector<float>(7)); for (int i=0;i<S;i++) { for (int k=0;k<6;k++) z[as[i]][k]+=f[i][k]; z[as[i]][6]++; } for (int p=0;p<NP;p++) if (z[p][6]>0) for (int k=0;k<6;k++) ce[p][k]=z[p][k]/z[p][6]; } }
	int first=1; for (int it=0;it<14;it++) {
		#pragma omp parallel for
		for (int p=0;p<NP;p++) { vector<const float*> px; for (int i=0;i<S;i++) if (as[i]==p) for (int j=0;j<64;j++) px.push_back(&src[(size_t)s[i]*192+j*3]); if (px.empty()) continue; unsigned sd=p*77+it; if (px.size()>40000) { size_t st=px.size()/40000+1; vector<const float*> q; for (size_t i=0;i<px.size();i+=st) q.push_back(px[i]); px.swap(q); }
			vector<C3> m(15); if (first) { vector<float> dm(px.size(),1e30f); C3 z={{0,0,0}}; C3 l=z; for (int q=0;q<15;q++) { double sum=0; for (size_t i=0;i<px.size();i++) { dm[i]=min(dm[i],d2(px[i],l.c)); sum+=dm[i]; } double r=rand_r(&sd)/(RAND_MAX+1.)*sum; size_t i=0; while (i<px.size()-1&&(r-=dm[i])>0) i++; memcpy(l.c,px[i],12); m[q]=l; } } else for (int q=0;q<15;q++) memcpy(m[q].c,P[p][q+1],12);
			for (int u=0;u<(first?12:4);u++) { vector<double> z(15*4); for (auto x:px) { int b=-1; float bd=x[0]*x[0]+x[1]*x[1]+x[2]*x[2]; for (int q=0;q<15;q++) { float d=d2(x,m[q].c); if (d<bd) bd=d,b=q; } if (b>=0) { for (int k=0;k<3;k++) z[b*4+k]+=x[k]; z[b*4+3]++; } } for (int q=0;q<15;q++) if (z[q*4+3]>0) for (int k=0;k<3;k++) m[q].c[k]=z[q*4+k]/z[q*4+3]; else memcpy(m[q].c,px[rand_r(&sd)%px.size()],12); }
			for (int k=0;k<3;k++) { P[p][0][k]=0; PQ[p][0][k]=0; } for (int q=0;q<15;q++) for (int k=0;k<3;k++) { if (it<13) { P[p][q+1][k]=m[q].c[k]; } int l=(int)(m[q].c[k]/CW[k]/36.43f+.5f); PQ[p][q+1][k]=l<0?0:l>7?7:l; } }
		first=0; if (it>=8) { // snapped, doubles are spread to a neighbour
			for (int p=0;p<NP;p++) for (int q=1;q<16;q++) { for (int tr=0;tr<20;tr++) { int dup=0; for (int r=0;r<q;r++) if (!memcmp(PQ[p][q],PQ[p][r],12)) dup=1; if (!dup) break; int k=rand()%3,l=PQ[p][q][k]+(rand()&1?1:-1); if (l>=0&&l<8) PQ[p][q][k]=l; } if (it>=12) for (int k=0;k<3;k++) P[p][q][k]=lev(PQ[p][q][k],k); } }
		#pragma omp parallel for
		for (int i=0;i<S;i++) { float bd=1e30; for (int p=0;p<NP;p++) { float e=0; for (int j=0;j<64&&e<bd;j++) { float b=1e30; for (int q=0;q<16;q++) b=min(b,d2(&src[(size_t)s[i]*192+j*3],P[p][q])); e+=b; } if (e<bd) bd=e,as[i]=p; } } }
	// every cell in its best palette
	vector<T> own(N); 
	#pragma omp parallel for
	for (int i=0;i<N;i++) if (vis[i]) { float* t=&src[(size_t)i*192]; float f[48]; feat(t,f); float bd=1e30; T& o=own[i]; for (int p=0;p<NP;p++) { T x; dither(t,p,x.px,x.raw); feat(x.raw,x.f); float e=df(x.f,f)+RAW*draw_(x.raw,t); if (e<bd) bd=e,o=x,o.pal=p; } o.last=0; }
	vector<int> per(N); { int CC=CX*CY; float TH=getenv("STILL")?atof(getenv("STILL")):2500; 
	#pragma omp parallel for
	for (int i=0;i<N;i++) if (vis[i]) { float f[48],h[48]; feat(&src[(size_t)i*192],f); int k=i/CC,m=0; for (int j=1;j<K;j++) { int u=k+j; if (u>=K) { if (!loop) break; u-=K; } int q=u*CC+i%CC; if (!vis[q]) continue; feat(&src[(size_t)q*192],h); if (df(f,h)>TH) break; m++; } per[i]=m; } }
	vector<T> pool; vector<int> map(N); vector<u8> mp(N); double err=0; vector<int> live; int maxlive=0; vector<int> up(K); int rounds=loop?2:1;
	for (int rd=0;rd<rounds;rd++) for (int k=0;k<K;k++) { int now=rd*K+k; err=rd==rounds-1&&k==0?0:err; vector<int> l2; for (int t:live) if (now-pool[t].last<=G) l2.push_back(t); live.swap(l2); up[k]=0; int base=k*CX*CY;
		vector<int> best(CX*CY,-1); vector<float> be(CX*CY,1e30f),ow(CX*CY);
		#pragma omp parallel for schedule(dynamic,16)
		for (int i=0;i<CX*CY;i++) if (vis[base+i]) { float f[48]; float* t=&src[(size_t)(base+i)*192]; feat(t,f); ow[i]=df(own[base+i].f,f)+RAW*draw_(own[base+i].raw,t); for (int q:live) { float e=df(pool[q].f,f); if (e<be[i]) { e+=RAW*draw_(pool[q].raw,t); if (e<be[i]) be[i]=e,best[i]=q; } } }
		size_t l0=live.size(); vector<int> od(CX*CY); for (int i=0;i<CX*CY;i++) od[i]=i; sort(od.begin(),od.end(),[&](int a,int b) { return be[a]-ow[a]>be[b]-ow[b]; });
		for (int i:od) { if (!vis[base+i]) { if (now) { int b=((k+K-1)%K)*CX*CY; map[base+i]=map[b+i]; mp[base+i]=mp[b+i]; } else map[base+i]=-1; continue; } float f[48]; float* t=&src[(size_t)(base+i)*192]; feat(t,f); for (size_t q=l0;q<live.size();q++) { float e=df(pool[live[q]].f,f); if (e<be[i]) { e+=RAW*draw_(pool[live[q]].raw,t); if (e<be[i]) be[i]=e,best[i]=live[q]; } }
			if (now) { int o=map[((k+K-1)%K)*CX*CY+i]; if (o>=0&&o!=best[i]&&best[i]>=0&&(now-pool[o].last<=G||pool[o].last==now)) { float e=df(pool[o].f,f)+RAW*draw_(pool[o].raw,t); if (e<=be[i]+MU*64) be[i]=e,best[i]=o; } }
			float ew=1; if (EY>1&&i/CX>=20) { float m=0,a=0; for (int j=0;j<16;j++) { float l=f[j*3]+f[j*3+1]+f[j*3+2]; m=max(m,l); a+=l/16; } if (m-a>EC) ew=EY; }
			// SKY=n: in the top n rows a plain cell is never drawn with a patterned one
			auto plain=[&](const float* a) { for (int q=0;q<3;q++) { float lo=1e9,hi=-1e9; for (int j=0;j<64;j++) lo=min(lo,a[j*3+q]),hi=max(hi,a[j*3+q]); if (hi-lo>40*CW[q]) return false; } return true; };
			if (i/CX<SKY&&best[i]>=0&&draw_(pool[best[i]].raw,t)>(plain(t)?1:3*draw_(own[base+i].raw,t)+60000)+(plain(t)?draw_(own[base+i].raw,t):0)) best[i]=-1;
			if (best[i]<0||(be[i]-ow[i])*ew*(1+per[base+i])>L*64) { best[i]=pool.size(); pool.push_back(own[base+i]); live.push_back(best[i]); be[i]=ow[i]; up[k]++; } map[base+i]=best[i]; mp[base+i]=pool[best[i]].pal; pool[best[i]].last=now; err+=be[i]; }
		if ((int)live.size()>maxlive) maxlive=live.size(); }
	// only what is used, the same drawings once
	unordered_map<string,int> ids; vector<int> id(pool.size(),-1); vector<u8> tl; int n=0; for (int i=0;i<N;i++) { int t=map[i]; if (t<0) continue; if (id[t]<0) { string k((char*)pool[t].px,64); auto e=ids.find(k); if (e==ids.end()) { ids[k]=n; id[t]=n++; tl.insert(tl.end(),pool[t].px,pool[t].px+64); } else id[t]=e->second; } }
	FILE* o=fopen((pre+".pal").c_str(),"wb"); for (int p=0;p<16;p++) for (int q=0;q<16;q++) { u16 w=p<NP?PQ[p][q][1]<<6|PQ[p][q][0]<<3|PQ[p][q][2]:0; fwrite(&w,2,1,o); } fclose(o);
	o=fopen((pre+".tiles").c_str(),"wb"); fwrite(tl.data(),1,tl.size(),o); fclose(o); o=fopen((pre+".map").c_str(),"wb"); for (int i=0;i<N;i++) { u16 a[2]={(u16)(map[i]<0?65535:id[map[i]]),mp[i]}; fwrite(a,2,2,o); } fclose(o);
	o=fopen((pre+".rgb").c_str(),"wb"); vector<u8> r(W*H*3); for (int k=0;k<K;k++) { for (int cy=0;cy<CY;cy++) for (int cx=0;cx<CX;cx++) { int i=(k*CY+cy)*CX+cx; for (int j=0;j<64;j++) for (int q=0;q<3;q++) r[((cy*8+(j>>3))*W+cx*8+(j&7))*3+q]=map[i]<0?0:PQ[mp[i]][pool[map[i]].px[j]][q]*255/7; } fwrite(r.data(),1,r.size(),o); } fclose(o);
	double tot=0,mx=0; for (int k=0;k<K;k++) { tot+=up[k]; mx=max(mx,(double)up[k]); } printf("%s: %d tiles = %d KB, new a key %.0f, most %.0f, together in memory up to %d, error %.1f\n",pre.c_str(),n,n/32,tot/K,mx,maxlive,sqrt(err/count(vis.begin(),vis.end(),1)/192)); }
