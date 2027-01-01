/* pack_hs.cpp : a scene of 320 x 240 pictures for the HyperScan, in up to 1024 colors: the hidden picture still holds the one before the last, the shown one the last. After the packers of the Casio Loopy and the Super A'can.
   A picture is 30 rows of 40 squares of 8 x 8: stay as they are, come from the last picture (moved), or are cut in four of 4 x 4: one of the scene's K drawn squares, two colors with 16 bits, four with 32, 16 points, or moved.
   Codes are one byte for what comes often, two bytes for the rest; colors and bits lie in a second row of 16 bit numbers. What it takes the console is counted in its instructions.
   pack N K BYTES OUT MOST LAMBDA PASSES INSTRUCTIONS COLORS < palette (COLORS x 3 float32), palette (COLORS x u16) + pictures (N x 320 x 240 x u16) */
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <algorithm>
#include <queue>
#include <random>
#include <omp.h>
using namespace std; typedef unsigned char u8; typedef unsigned short u16; typedef unsigned u32;
enum { W=320,H=240,N8=1200,R=15,MV=(2*R+1)*(2*R+1),KEEP=40,CM=1024 }; static const int keepn[KEEP]={1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,48,64,96,128,192,256,512,1200};
static float pal[CM][3]; static u16 pal16[CM]; static float D2[CM][CM]; static int n,K,ncol; static vector<u16> pic; static vector<u16> book; /* K x 16 */ static vector<float> booklab;
static float err8(const u16* a,const u16* b) { float s=0; for (int y=0;y<8;y++) for (int x=0;x<8;x++) s+=D2[a[y*W+x]][b[y*W+x]]; return s; }
static float err4(const u16* a,const u16* b,int bw) { float s=0; for (int y=0;y<4;y++) for (int x=0;x<4;x++) s+=D2[a[y*W+x]][b[y*bw+x]]; return s; }
static inline int MI(int dx,int dy) { return (dy+R)*(2*R+1)+dx+R; } static inline int MX(int v) { return v%(2*R+1)-R; } static inline int MY(int v) { return v/(2*R+1)-R; }
static inline int TX(int t) { return t%40*8; } static inline int TY(int t) { return t/40*8; }
struct Enc { vector<u32> code; vector<u8> len; };
[[maybe_unused]] static vector<u8> lengths(const vector<double>& f,int maxl) { int m=f.size(); vector<double> g=f; for (;;) { typedef pair<double,int> P; priority_queue<P,vector<P>,greater<P>> q; vector<int> up(2*m,-1); int k=m; for (int i=0;i<m;i++) if (g[i]>0) q.push({g[i],i}); while (q.size()>1) { P a=q.top(); q.pop(); P b=q.top(); q.pop(); up[a.second]=up[b.second]=k; q.push({a.first+b.first,k++}); } vector<u8> l(m,0); int mx=0; for (int i=0;i<m;i++) if (g[i]>0) { int d=0; for (int j=i;up[j]>=0;j=up[j]) d++; if (!d) d=1; l[i]=min(d,255); mx=max(mx,d); } if (mx<=maxl) return l; for (auto& v:g) if (v>0) v=v*.6+1; } }
static Enc codes(const vector<u8>& l) { Enc e; e.len=l; e.code.assign(l.size(),0); u32 c=0; for (int b=1;b<=16;b++) { for (size_t i=0;i<l.size();i++) if (l[i]==b) e.code[i]=c++; c<<=1; } return e; }
struct Bits { vector<u8> o; u32 acc=0; int k=0; void put(u32 v,int b) { while (b--) { acc=acc<<1|(v>>b&1); if (++k==8) { o.push_back(acc); acc=0; k=0; } } } void flush() { while (k) put(0,1); while (o.size()&3) o.push_back(0); } };
/* symbols: A: 0 cut, 1..KEEP stay, then moved. B: 0..K-1 drawn, K two colors, K+1 points, then moved */
static vector<float> costA,costB; static vector<double> fA,fB; static int SA,SB; static bool tally=true;
static void book_make(const vector<const u16*>& smp) { /* 4 x 4 squares, each one real */
	int m=smp.size(); vector<float> v(m*48); for (int i=0;i<m;i++) for (int y=0;y<4;y++) for (int x=0;x<4;x++) for (int c=0;c<3;c++) v[i*48+(y*4+x)*3+c]=pal[smp[i][y*W+x]][c];
	mt19937 rg(7); vector<float> c(K*48); vector<int> own(m); vector<float> dist(m); for (int k=0;k<K;k++) memcpy(&c[k*48],&v[(size_t)(rg()%m)*48],48*4);
	for (int it=0;it<9;it++) {
		#pragma omp parallel for schedule(static,512)
		for (int i=0;i<m;i++) { float b=1e30; int w=0; const float* p=&v[i*48]; for (int k=0;k<K;k++) { const float* q=&c[k*48]; float s=0; for (int j=0;j<16;j++) s+=(p[j]-q[j])*(p[j]-q[j]); if (s>=b) continue; for (int j=16;j<48;j++) s+=(p[j]-q[j])*(p[j]-q[j]); if (s<b) b=s,w=k; } own[i]=w; dist[i]=b; }
		if (it==8) break; vector<double> s(K*48); vector<int> cnt(K); for (int i=0;i<m;i++) { cnt[own[i]]++; for (int j=0;j<48;j++) s[own[i]*48+j]+=v[i*48+j]; }
		vector<int> bad(m); for (int i=0;i<m;i++) bad[i]=i; int nz=0; for (int k=0;k<K;k++) if (!cnt[k]) nz++; int want=nz+K/50; partial_sort(bad.begin(),bad.begin()+min(m,want*4),bad.end(),[&](int a,int b){return dist[a]>dist[b];}); int z=0;
		for (int k=0;k<K;k++) if (cnt[k]) for (int j=0;j<48;j++) c[k*48+j]=s[k*48+j]/cnt[k]; else { memcpy(&c[k*48],&v[(size_t)bad[(z*4)%m]*48],48*4); z++; } }
	vector<float> bd(K,1e30f); vector<int> bi(K,0); for (int i=0;i<m;i++) if (dist[i]<bd[own[i]]) bd[own[i]]=dist[i],bi[own[i]]=i;
	book.resize(K*16); booklab.resize(K*48); for (int k=0;k<K;k++) { for (int y=0;y<4;y++) for (int x=0;x<4;x++) book[k*16+y*4+x]=smp[bi[k]][y*W+x]; for (int j=0;j<16;j++) for (int c2=0;c2<3;c2++) booklab[k*48+j*3+c2]=pal[book[k*16+j]][c2]; } }
/* how long the console draws, in its own cycles (set from what was measured) */
static float cyA=14,cyV=34,cyW=40,cy2=90,cyF=120,cyR=60; static inline float c8(int dx,float c) { return ((dx&1)?160:92)+(c>8?6:0); } static inline float c4(int dx,float c) { return ((dx&1)?50:34)+(c>8?6:0); } static double budget=1e30;
struct Choice { int a; int b[4]; u16 two[4][4]; u32 mask[4]; };
static int list_(const u16* a,u16* l,int* cn) { int k=0; for (int y=0;y<4;y++) for (int x=0;x<4;x++) { u16 v=a[y*W+x]; int i=0; while (i<k&&l[i]!=v) i++; if (i==k) l[k]=v,cn[k++]=0; cn[i]++; } return k; }
static float two(const u16* a,u16* cc,u32* mk) { /* the best two of its colors */ int cn[16]; u16 l[16]; int k=list_(a,l,cn); float b=1e30; if (k==1) { cc[0]=cc[1]=l[0]; *mk=0; return 0; } for (int i=0;i<k;i++) for (int j=i+1;j<k;j++) { float s=0; for (int q=0;q<k&&s<b;q++) s+=cn[q]*min(D2[l[q]][l[i]],D2[l[q]][l[j]]); if (s<b) b=s,cc[0]=l[i],cc[1]=l[j]; } u32 m=0; for (int i=15;i>=0;i--) { u16 v=a[(i>>2)*W+(i&3)]; m=m<<1|(D2[v][cc[1]]<D2[v][cc[0]]); } *mk=m; return b; }
static float four(const u16* a,u16* cc,u32* mk) { /* four of its colors: start with the best two, add, then exchange while it gets better */ int cn[16]; u16 l[16]; int k=list_(a,l,cn); int c[4]; float b=0; if (k<=4) { for (int i=0;i<4;i++) c[i]=i<k?i:0; } else { auto er=[&](int m){ float s=0; for (int q=0;q<k;q++) { float e=1e30; for (int i=0;i<m;i++) e=min(e,D2[l[q]][l[c[i]]]); s+=cn[q]*e; } return s; };
		for (int m=0;m<4;m++) { b=1e30; int w=0; for (int j=0;j<k;j++) { c[m]=j; float s=er(m+1); if (s<b) b=s,w=j; } c[m]=w; } for (bool go=true;go;) { go=false; for (int m=0;m<4;m++) { int w=c[m]; for (int j=0;j<k;j++) { c[m]=j; float s=er(4); if (s<b-1e-3f) b=s,w=j,go=true; } c[m]=w; } } }
	for (int i=0;i<4;i++) cc[i]=l[c[i]]; u32 m=0; for (int i=15;i>=0;i--) { u16 v=a[(i>>2)*W+(i&3)]; int w=0; for (int j=1;j<4;j++) if (D2[v][cc[j]]<D2[v][cc[w]]) w=j; m=m<<2|w; } *mk=m; return b; }
/* one picture: a wanted, p1 last, p2 before the last and the new one */
static double picture(const u16* a,const u16* p1,u16* p2,float lam,vector<Choice>& ch,int nr,double* bits,float mu,double* cyc) { vector<u16> old(p2,p2+W*H); vector<float> ek(N8); vector<float> jb(N8); double err=0; ch.assign(N8,Choice());
	#pragma omp parallel for schedule(dynamic,16) reduction(+:err)
	for (int t=0;t<N8;t++) { int x=TX(t),y=TY(t); const u16* q=a+y*W+x; Choice c; memset(&c,0,sizeof c); ek[t]=nr>1?err8(q,&old[y*W+x]):1e30f; float best=1e30; float be=0; float m0=0;
		if (nr>0) { for (int dy=-R;dy<=R;dy++) { if (y+dy<0||y+dy+8>H) continue; for (int dx=-R;dx<=R;dx++) { if (x+dx<0||x+dx+8>W) continue; int s=MI(dx,dy); float j=lam*costA[1+KEEP+s]+mu*(cyA+c8(dx,costA[1+KEEP+s])); if (j>=best) continue; const u16* r=p1+(y+dy)*W+x+dx; float e=0; for (int yy=0;yy<8&&e+j<best;yy++) for (int xx=0;xx<8;xx++) e+=D2[q[yy*W+xx]][r[yy*W+xx]]; if (e+j<best) best=e+j,be=e,c.a=1+KEEP+s; } } }
		if (min(best,ek[t]+lam*.5f)>lam*(costA[0]+8)+mu*(cyA+4*cyV)) { float js=lam*costA[0]+mu*cyA,es=0; Choice d; memset(&d,0,sizeof d); for (int s=0;s<4&&js<best;s++) { int sx=x+(s&1)*4,sy=y+(s>>1)*4; const u16* g=a+sy*W+sx; float b=1e30,bbe=0; int bs=0; float lb[48]; for (int j=0;j<16;j++) for (int k=0;k<3;k++) lb[j*3+k]=pal[g[(j>>2)*W+(j&3)]][k];
				for (int k=0;k<K;k++) { float jj=lam*costB[k]+mu*(costB[k]>8?cyW:cyV); if (jj>=b) continue; const float* z=&booklab[k*48]; float e=jj; for (int j=0;j<16;j++) e+=(lb[j]-z[j])*(lb[j]-z[j]); if (e>=b) continue; for (int j=16;j<48;j++) e+=(lb[j]-z[j])*(lb[j]-z[j]); if (e<b) b=e,bbe=e-jj,bs=k; }
				u16 cc[4]; u32 mk; float e2=two(g,cc,&mk),j2=e2+lam*(costB[K]+48)+mu*cy2; if (j2<b) b=j2,bbe=e2,bs=K,d.two[s][0]=cc[0],d.two[s][1]=cc[1],d.mask[s]=mk; if (lam*(costB[K+2]+96)+mu*cyF<b) { float e4=four(g,cc,&mk),j4=e4+lam*(costB[K+2]+96)+mu*cyF; if (j4<b) { b=j4,bbe=e4,bs=K+2,d.mask[s]=mk; memcpy(d.two[s],cc,8); } } float jr=lam*(costB[K+1]+256)+mu*cyR; if (jr<b) b=jr,bbe=0,bs=K+1;
				if (nr>0&&b>lam*3) for (int dy=-R;dy<=R;dy++) { if (sy+dy<0||sy+dy+4>H) continue; for (int dx=-R;dx<=R;dx++) { if (sx+dx<0||sx+dx+4>W) continue; int v=MI(dx,dy); float jj=lam*costB[K+3+v]+mu*c4(dx,costB[K+3+v]); if (jj>=b) continue; const u16* r=p1+(sy+dy)*W+sx+dx; float e=jj; for (int yy=0;yy<4&&e<b;yy++) for (int xx=0;xx<4;xx++) e+=D2[g[yy*W+xx]][r[yy*W+xx]]; if (e<b) b=e,bbe=e-jj,bs=K+3+v; } }
				d.b[s]=bs; js+=b; es+=bbe; }
			if (js<best) { best=js; be=es; int k=0; (void)k; d.a=0; c=d; } }
		if (ek[t]+lam*1.2f<=best) { c.a=1; be=ek[t]; } /* stays; runs are put together later */
		(void)m0; err+=be; ch[t]=c;
		u16* o=p2+y*W+x; if (c.a>KEEP) { int v=c.a-1-KEEP,dy=MY(v),dx=MX(v); for (int yy=0;yy<8;yy++) memcpy(o+yy*W,p1+(y+dy+yy)*W+x+dx,16); }
		else if (c.a==0) for (int s=0;s<4;s++) { int sx=x+(s&1)*4,sy=y+(s>>1)*4; u16* g=p2+sy*W+sx; int b=c.b[s]; for (int yy=0;yy<4;yy++) for (int xx=0;xx<4;xx++) g[yy*W+xx]=b<K?book[b*16+yy*4+xx]:b==K?c.two[s][c.mask[s]>>(yy*4+xx)&1]:b==K+2?c.two[s][c.mask[s]>>(yy*8+xx*2)&3]:b==K+1?a[(sy+yy)*W+sx+xx]:p1[(sy+MY(b-K-3)+yy)*W+sx+MX(b-K-3)+xx]; } }
	double bt=0,cy=0; for (int t=0;t<N8;) { cy+=cyA; if (ch[t].a>KEEP) cy+=c8(MX(ch[t].a-1-KEEP),costA[ch[t].a]); if (!ch[t].a) for (int s=0;s<4;s++) { int b=ch[t].b[s]; cy+=b<K?(costB[b]>8?cyW:cyV):b==K?cy2:b==K+1?cyR:b==K+2?cyF:c4(MX(b-K-3),costB[b]); } if (ch[t].a==1) { int r=1; while (t+r<N8&&ch[t+r].a==1) r++; while (r) { int k=KEEP-1; while (keepn[k]>r) k--; if (tally) fA[1+k]++; bt+=costA[1+k]; ch[t].a=1+k; t+=keepn[k]; r-=keepn[k]; } continue; } if (tally) fA[ch[t].a]++; bt+=costA[ch[t].a]; if (!ch[t].a) for (int s=0;s<4;s++) { int b=ch[t].b[s]; if (tally) fB[b]++; bt+=costB[b]+(b==K?48:b==K+1?256:b==K+2?96:0); } t++; } *bits=bt; *cyc=cy; return err; }
static int oneA,oneB; /* how many get one byte */
static vector<int> ranks(const vector<double>& f) { vector<int> o(f.size()); for (size_t i=0;i<o.size();i++) o[i]=i; stable_sort(o.begin(),o.end(),[&](int a,int b){ return f[a]>f[b]; }); return o; }
static void costs(vector<float>& c,vector<double> f,int one) { bool A=&c==&costA; if (A) f[0]=1e12; else f[K]=f[K+1]=f[K+2]=1e12; vector<int> o=ranks(f); c.assign(f.size(),16); for (int i=0;i<one;i++) c[o[i]]=8; }
int main(int ac,char** av) { n=atoi(av[1]); K=atoi(av[2]); double want=atof(av[3]); int nc=atoi(av[9]); if (fread(pal,12,nc,stdin)!=(size_t)nc||fread(pal16,2,nc,stdin)!=(size_t)nc) return 1; pic.resize((size_t)n*W*H); if (fread(pic.data(),2,pic.size(),stdin)!=pic.size()) return 1;
	for (int i=0;i<nc;i++) for (int j=0;j<nc;j++) { float s=0; for (int c=0;c<3;c++) s+=(pal[i][c]-pal[j][c])*(pal[i][c]-pal[j][c]); D2[i][j]=s; }
	SA=1+KEEP+MV; SB=K+3+MV; int most=ac>5?atoi(av[5]):90000;
	{ /* what the drawn squares are for: places that a moved piece of the last picture doesn't show well */ vector<const u16*> smp; mt19937 rg(3); vector<vector<const u16*>> part(n);
		#pragma omp parallel for schedule(dynamic,1)
		for (int i=0;i<n;i++) { const u16* a=&pic[(size_t)i*W*H]; for (int t=0;t<N8*4;t++) { int x=t%80*4,y=t/80*4; const u16* g=a+y*W+x; bool in=i==0; if (!in) { const u16* p=a-W*H; float b=1e30; for (int dy=-8;dy<=8&&b>60;dy++) for (int dx=-8;dx<=8&&b>60;dx++) { if (x+dx<0||y+dy<0||x+dx+4>W||y+dy+4>H) continue; float e=0; const u16* r=p+(y+dy)*W+x+dx; for (int yy=0;yy<4&&e<b;yy++) for (int xx=0;xx<4;xx++) e+=D2[g[yy*W+xx]][r[yy*W+xx]]; if (e<b) b=e; } in=b>60; } if (in) part[i].push_back(g); } }
		for (auto& p:part) smp.insert(smp.end(),p.begin(),p.end()); shuffle(smp.begin(),smp.end(),rg); fprintf(stderr,"  %zu squares to draw from",smp.size()); if ((int)smp.size()>most) smp.resize(most); while ((int)smp.size()<K) smp.push_back(smp[rg()%smp.size()]); book_make(smp); }
	fA.assign(SA,0); fB.assign(SB,0); for (int i=0;i<SA;i++) fA[i]=i==0?200:i<=KEEP?20:.2; fA[1+KEEP+MI(0,0)]=300; for (int i=0;i<SB;i++) fB[i]=i<K?1:i<K+3?200:.2; auto one=[](int S){ int p=1; while (256-p+p*256<S) p++; return 256-p; }; oneA=one(SA); oneB=one(SB); costs(costA,fA,oneA); costs(costB,fB,oneB);
	float lam=av[4+2]?atof(av[6]):40; vector<vector<Choice>> all(n); double err=0,bits=0; vector<u16> P1(W*H),P2(W*H); vector<double> pb(n),pe(n); int passes=ac>7?atoi(av[7]):5; if (ac>8) budget=atof(av[8]); vector<u16> seen((size_t)n*W*H);
	vector<double> pcy(n); for (int it=0;it<passes;it++) { double mcy=0,acy=0; int slow=0; float warm=0; fA.assign(SA,0); fB.assign(SB,0); err=bits=0; fill(P1.begin(),P1.end(),0); fill(P2.begin(),P2.end(),0); int step=it<2?1:1; for (int i=0;i<n;i+=step) { double b,cy; float mu=i>1&&warm>.004f?warm*.5f:0; vector<u16> keep2=P2; auto save=[&]{ return make_pair(fA,fB); }; auto f0=save(); for (int tr=0;;tr++) { pe[i]=picture(&pic[(size_t)i*W*H],P1.data(),P2.data(),i<1?lam*.35f:lam,all[i],i,&b,mu,&cy); if (i<1||cy<=budget||tr>7) break; mu=mu?mu*1.9f:.02f; P2=keep2; fA=f0.first; fB=f0.second; } warm=mu; if (cy>mcy&&i) mcy=cy; if (mu>0) slow++; acy+=cy; pb[i]=b; pcy[i]=cy; bits+=b; err+=pe[i]; swap(P1,P2); memcpy(&seen[(size_t)i*W*H],P1.data(),W*H*2); }
		if (it<passes-1) { costs(costA,fA,oneA); costs(costB,fB,oneB); } fprintf(stderr,"\n  pass %d lambda %.1f: %.0f KB, error %.2f a point; cycles %.0f, most %.0f, %d held back",it,lam,bits/8192,sqrt(err/((double)n*W*H)),acy/n,mcy,slow); if (it<passes-1) { double r=bits/8/want; lam*=pow(r,it<2?1.1:1.3); } }
	/* the file: n, K, codes of A, of B, bytes, numbers, one-byte codes of A, of B; what the codes mean; the drawn squares; where every picture begins; codes; numbers */
	vector<int> cA,cB,wA(SA),wB(SB); auto order=[](const vector<float>& c,vector<int>& o,vector<int>& w){ for (int g=0;g<2;g++) for (size_t i=0;i<c.size();i++) if ((c[i]>8)==(g==1)) w[i]=o.size(),o.push_back(i); }; order(costA,cA,wA); order(costB,cB,wB); vector<u8> code; vector<u16> num; vector<u32> at;
	auto put=[&](int w,int one){ if (w<one) code.push_back(w); else { w-=one; code.push_back(one+(w>>8)); code.push_back(w&255); } };
	for (int i=0;i<n;i++) { at.push_back(code.size()); at.push_back(num.size()); for (int t=0;t<N8;) { Choice& c=all[i][t]; put(wA[c.a],oneA); if (!c.a) for (int s=0;s<4;s++) { int b=c.b[s]; put(wB[b],oneB); if (b==K) { num.push_back(pal16[c.two[s][0]]); num.push_back(pal16[c.two[s][1]]); num.push_back(c.mask[s]); } else if (b==K+2) { for (int j=0;j<4;j++) num.push_back(pal16[c.two[s][j]]); num.push_back(c.mask[s]); num.push_back(c.mask[s]>>16); } else if (b==K+1) for (int j=0;j<16;j++) num.push_back(pal16[pic[(size_t)i*W*H+(TY(t)+(s>>1)*4+(j>>2))*W+TX(t)+(s&1)*4+(j&3)]]); } t+=c.a&&c.a<=KEEP?keepn[c.a-1]:1; } }
	FILE* f=fopen(av[4],"wb"); u32 h[8]={(u32)n,(u32)K,(u32)SA,(u32)SB,(u32)code.size(),(u32)num.size(),(u32)oneA,(u32)oneB}; fwrite(h,4,8,f); fwrite(cA.data(),4,SA,f); fwrite(cB.data(),4,SB,f); vector<u16> bk(K*16); for (int i=0;i<K*16;i++) bk[i]=pal16[book[i]]; fwrite(bk.data(),32,K,f); fwrite(at.data(),8,n,f); fwrite(code.data(),1,code.size(),f); fwrite(num.data(),2,num.size(),f); fclose(f);
	char nm[999]; snprintf(nm,999,"%s.cyc",av[4]); f=fopen(nm,"wb"); fwrite(pcy.data(),8,n,f); fclose(f); snprintf(nm,999,"%s.seen",av[4]); f=fopen(nm,"wb"); for (auto& v:seen) v=pal16[v]; fwrite(seen.data(),2,seen.size(),f); fclose(f); return 0; }
