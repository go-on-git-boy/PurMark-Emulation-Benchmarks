/* pack_loopy.cpp : used by make_loopy.py. A scene of 256 x 224 pictures for the Casio Loopy: the hidden picture memory still holds the picture before the last one, the shown one the last.
   A picture is 28 x 32 squares of 8 x 8: stay as they are, come from the last picture (moved), or are cut in four of 4 x 4: one of the scene's K drawn squares, two colors with 16 bits, 16 points, or moved.
   Everything is written in codes of 1 to 16 bits, short ones for what comes often. The program chooses what shows the least error for the bits spent (lambda), so that a scene has "bytes" bytes.
   pack N K BYTES OUT < palette (256 x 3 float32) + pictures (N x 256 x 224) */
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
enum { W=256,H=224,N8=896,R=15,MV=(2*R+1)*(2*R+1),KEEP=40 }; static const int keepn[KEEP]={1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,48,64,96,128,192,256,512,896};
static float pal[256][3]; static float D2[256][256]; static int n,K,ncol; static vector<u8> pic; static vector<u8> book; /* K x 16 */ static vector<float> booklab;
static float err8(const u8* a,const u8* b) { float s=0; for (int y=0;y<8;y++) for (int x=0;x<8;x++) s+=D2[a[y*W+x]][b[y*W+x]]; return s; }
static float err4(const u8* a,const u8* b,int bw) { float s=0; for (int y=0;y<4;y++) for (int x=0;x<4;x++) s+=D2[a[y*W+x]][b[y*bw+x]]; return s; }
struct Enc { vector<u32> code; vector<u8> len; };
static vector<u8> lengths(const vector<double>& f,int maxl) { int m=f.size(); vector<double> g=f; for (;;) { typedef pair<double,int> P; priority_queue<P,vector<P>,greater<P>> q; vector<int> up(2*m,-1); int k=m; for (int i=0;i<m;i++) if (g[i]>0) q.push({g[i],i}); while (q.size()>1) { P a=q.top(); q.pop(); P b=q.top(); q.pop(); up[a.second]=up[b.second]=k; q.push({a.first+b.first,k++}); } vector<u8> l(m,0); int mx=0; for (int i=0;i<m;i++) if (g[i]>0) { int d=0; for (int j=i;up[j]>=0;j=up[j]) d++; if (!d) d=1; l[i]=min(d,255); mx=max(mx,d); } if (mx<=maxl) return l; for (auto& v:g) if (v>0) v=v*.6+1; } }
static Enc codes(const vector<u8>& l) { Enc e; e.len=l; e.code.assign(l.size(),0); u32 c=0; for (int b=1;b<=16;b++) { for (size_t i=0;i<l.size();i++) if (l[i]==b) e.code[i]=c++; c<<=1; } return e; }
struct Bits { vector<u8> o; u32 acc=0; int k=0; void put(u32 v,int b) { while (b--) { acc=acc<<1|(v>>b&1); if (++k==8) { o.push_back(acc); acc=0; k=0; } } } void flush() { while (k) put(0,1); while (o.size()&3) o.push_back(0); } };
/* symbols: A: 0 cut, 1..KEEP stay, then moved. B: 0..K-1 drawn, K two colors, K+1 points, then moved */
static vector<float> costA,costB; static vector<double> fA,fB; static int SA,SB; static bool tally=true;
static void book_make(const vector<const u8*>& smp) { /* 4 x 4 squares, each one real */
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
static float cyA=68,cy8[4]={320,380,350,400},cyV=136,cy4[4]={168,180,160,200},cy2=210,cyR=500; static double budget=1e30;
struct Choice { int a; int b[4]; u8 two[4][2]; u16 mask[4]; };
static float two(const u8* a,u8* cc,u16* mk) { /* the best two of its colors */ int cn[256]; u8 l[16]; int k=0; memset(cn,0,sizeof cn); for (int y=0;y<4;y++) for (int x=0;x<4;x++) { u8 v=a[y*W+x]; if (!cn[v]++) l[k++]=v; } float b=1e30; if (k==1) { cc[0]=cc[1]=l[0]; *mk=0; return 0; } for (int i=0;i<k;i++) for (int j=i+1;j<k;j++) { float s=0; for (int q=0;q<k;q++) s+=cn[l[q]]*min(D2[l[q]][l[i]],D2[l[q]][l[j]]); if (s<b) b=s,cc[0]=l[i],cc[1]=l[j]; } u16 m=0; for (int y=0;y<4;y++) for (int x=0;x<4;x++) { u8 v=a[y*W+x]; m=m<<1|(D2[v][cc[1]]<D2[v][cc[0]]); } *mk=m; return b; }
/* one picture: a wanted, p1 last, p2 before the last and the new one */
static double picture(const u8* a,const u8* p1,u8* p2,float lam,vector<Choice>& ch,int nr,double* bits,float mu,double* cyc) { vector<u8> old(p2,p2+W*H); vector<float> ek(N8); vector<float> jb(N8); double err=0; ch.assign(N8,Choice());
	#pragma omp parallel for schedule(dynamic,16) reduction(+:err)
	for (int t=0;t<N8;t++) { int x=(t&31)*8,y=(t>>5)*8; const u8* q=a+y*W+x; Choice c; memset(&c,0,sizeof c); ek[t]=nr>1?err8(q,&old[y*W+x]):1e30f; float best=1e30; float be=0; float m0=0;
		if (nr>0) { for (int dy=-R;dy<=R;dy++) { if (y+dy<0||y+dy+8>H) continue; for (int dx=-R;dx<=R;dx++) { if (x+dx<0||x+dx+8>W) continue; int s=(dy+R)*(2*R+1)+dx+R; float j=lam*costA[1+KEEP+s]+mu*(cyA+cy8[dx&3]); if (j>=best) continue; const u8* r=p1+(y+dy)*W+x+dx; float e=0; for (int yy=0;yy<8&&e+j<best;yy++) for (int xx=0;xx<8;xx++) e+=D2[q[yy*W+xx]][r[yy*W+xx]]; if (e+j<best) best=e+j,be=e,c.a=1+KEEP+s; } } }
		if (min(best,ek[t]+lam*.5f)>lam*(costA[0]+8)+mu*(cyA+4*cyV)) { float js=lam*costA[0]+mu*cyA,es=0; Choice d; memset(&d,0,sizeof d); for (int s=0;s<4&&js<best;s++) { int sx=x+(s&1)*4,sy=y+(s>>1)*4; const u8* g=a+sy*W+sx; float b=1e30,bbe=0; int bs=0; float lb[48]; for (int j=0;j<16;j++) for (int k=0;k<3;k++) lb[j*3+k]=pal[g[(j>>2)*W+(j&3)]][k];
				for (int k=0;k<K;k++) { float jj=lam*costB[k]+mu*cyV; if (jj>=b) continue; const float* z=&booklab[k*48]; float e=jj; for (int j=0;j<16;j++) e+=(lb[j]-z[j])*(lb[j]-z[j]); if (e>=b) continue; for (int j=16;j<48;j++) e+=(lb[j]-z[j])*(lb[j]-z[j]); if (e<b) b=e,bbe=e-jj,bs=k; }
				u8 cc[2]; u16 mk; float e2=two(g,cc,&mk),j2=e2+lam*(costB[K]+32)+mu*cy2; if (j2<b) b=j2,bbe=e2,bs=K,d.two[s][0]=cc[0],d.two[s][1]=cc[1],d.mask[s]=mk; float jr=lam*(costB[K+1]+128)+mu*cyR; if (jr<b) b=jr,bbe=0,bs=K+1;
				if (nr>0&&b>lam*3) for (int dy=-R;dy<=R;dy++) { if (sy+dy<0||sy+dy+4>H) continue; for (int dx=-R;dx<=R;dx++) { if (sx+dx<0||sx+dx+4>W) continue; int v=(dy+R)*(2*R+1)+dx+R; float jj=lam*costB[K+2+v]+mu*cy4[dx&3]; if (jj>=b) continue; const u8* r=p1+(sy+dy)*W+sx+dx; float e=jj; for (int yy=0;yy<4&&e<b;yy++) for (int xx=0;xx<4;xx++) e+=D2[g[yy*W+xx]][r[yy*W+xx]]; if (e<b) b=e,bbe=e-jj,bs=K+2+v; } }
				d.b[s]=bs; js+=b; es+=bbe; }
			if (js<best) { best=js; be=es; int k=0; (void)k; d.a=0; c=d; } }
		if (ek[t]+lam*1.2f<=best) { c.a=1; be=ek[t]; } /* stays; runs are put together later */
		(void)m0; err+=be; ch[t]=c;
		u8* o=p2+y*W+x; if (c.a>KEEP) { int v=c.a-1-KEEP,dy=v/(2*R+1)-R,dx=v%(2*R+1)-R; for (int yy=0;yy<8;yy++) memcpy(o+yy*W,p1+(y+dy+yy)*W+x+dx,8); }
		else if (c.a==0) for (int s=0;s<4;s++) { int sx=x+(s&1)*4,sy=y+(s>>1)*4; u8* g=p2+sy*W+sx; int b=c.b[s]; for (int yy=0;yy<4;yy++) for (int xx=0;xx<4;xx++) g[yy*W+xx]=b<K?book[b*16+yy*4+xx]:b==K?c.two[s][c.mask[s]>>(15-yy*4-xx)&1]:b==K+1?a[(sy+yy)*W+sx+xx]:p1[(sy+(b-K-2)/(2*R+1)-R+yy)*W+sx+(b-K-2)%(2*R+1)-R+xx]; } }
	double bt=0,cy=0; for (int t=0;t<N8;) { cy+=cyA; if (ch[t].a>KEEP) cy+=cy8[(ch[t].a-1-KEEP)%(2*R+1)-R&3]; if (!ch[t].a) for (int s=0;s<4;s++) { int b=ch[t].b[s]; cy+=b<K?cyV:b==K?cy2:b==K+1?cyR:cy4[(b-K-2)%(2*R+1)-R&3]; } if (ch[t].a==1) { int r=1; while (t+r<N8&&ch[t+r].a==1) r++; while (r) { int k=KEEP-1; while (keepn[k]>r) k--; if (tally) fA[1+k]++; bt+=costA[1+k]; ch[t].a=1+k; t+=keepn[k]; r-=keepn[k]; } continue; } if (tally) fA[ch[t].a]++; bt+=costA[ch[t].a]; if (!ch[t].a) for (int s=0;s<4;s++) { int b=ch[t].b[s]; if (tally) fB[b]++; bt+=costB[b]+(b==K?32:b==K+1?128:0); } t++; } *bits=bt; *cyc=cy; return err; }
static void costs(vector<float>& c,const vector<double>& f,double sm) { double s=0; for (double v:f) s+=v+sm; c.resize(f.size()); for (size_t i=0;i<f.size();i++) c[i]=min(15.5,max(.4,-log2((f[i]+sm)/s))); }
int main(int ac,char** av) { n=atoi(av[1]); K=atoi(av[2]); double want=atof(av[3]); if (fread(pal,4,768,stdin)!=768) return 1; pic.resize((size_t)n*W*H); if (fread(pic.data(),1,pic.size(),stdin)!=pic.size()) return 1;
	for (int i=0;i<256;i++) for (int j=0;j<256;j++) { float s=0; for (int c=0;c<3;c++) s+=(pal[i][c]-pal[j][c])*(pal[i][c]-pal[j][c]); D2[i][j]=s; }
	SA=1+KEEP+MV; SB=K+2+MV; int most=ac>5?atoi(av[5]):90000;
	{ /* what the drawn squares are for: places that a moved piece of the last picture doesn't show well */ vector<const u8*> smp; mt19937 rg(3); vector<vector<const u8*>> part(n);
		#pragma omp parallel for schedule(dynamic,1)
		for (int i=0;i<n;i++) { const u8* a=&pic[(size_t)i*W*H]; for (int t=0;t<N8*4;t++) { int x=(t&63)*4,y=t/64*4; const u8* g=a+y*W+x; bool in=i==0; if (!in) { const u8* p=a-W*H; float b=1e30; for (int dy=-8;dy<=8&&b>60;dy++) for (int dx=-8;dx<=8&&b>60;dx++) { if (x+dx<0||y+dy<0||x+dx+4>W||y+dy+4>H) continue; float e=0; const u8* r=p+(y+dy)*W+x+dx; for (int yy=0;yy<4&&e<b;yy++) for (int xx=0;xx<4;xx++) e+=D2[g[yy*W+xx]][r[yy*W+xx]]; if (e<b) b=e; } in=b>60; } if (in) part[i].push_back(g); } }
		for (auto& p:part) smp.insert(smp.end(),p.begin(),p.end()); shuffle(smp.begin(),smp.end(),rg); fprintf(stderr,"  %zu squares to draw from",smp.size()); if ((int)smp.size()>most) smp.resize(most); while ((int)smp.size()<K) smp.push_back(smp[rg()%smp.size()]); book_make(smp); }
	fA.assign(SA,0); fB.assign(SB,0); for (int i=0;i<SA;i++) fA[i]=i==0?200:i<=KEEP?20:.2; fA[1+KEEP+R*(2*R+1)+R]=300; for (int i=0;i<SB;i++) fB[i]=i<K?1:i<K+2?200:.2; costs(costA,fA,.1); costs(costB,fB,.1);
	float lam=av[4+2]?atof(av[6]):40; vector<vector<Choice>> all(n); double err=0,bits=0; vector<u8> P1(W*H),P2(W*H); vector<double> pb(n),pe(n); int passes=ac>7?atoi(av[7]):5; if (ac>8) budget=atof(av[8]); vector<u8> seen((size_t)n*W*H);
	vector<double> pcy(n); for (int it=0;it<passes;it++) { double mcy=0,acy=0; int slow=0; float warm=0; fA.assign(SA,0); fB.assign(SB,0); err=bits=0; fill(P1.begin(),P1.end(),0); fill(P2.begin(),P2.end(),0); int step=it<2?1:1; for (int i=0;i<n;i+=step) { double b,cy; float mu=i>1&&warm>.004f?warm*.5f:0; vector<u8> keep2=P2; auto save=[&]{ return make_pair(fA,fB); }; auto f0=save(); for (int tr=0;;tr++) { pe[i]=picture(&pic[(size_t)i*W*H],P1.data(),P2.data(),i<1?lam*.35f:lam,all[i],i,&b,mu,&cy); if (i<1||cy<=budget||tr>7) break; mu=mu?mu*1.9f:.02f; P2=keep2; fA=f0.first; fB=f0.second; } warm=mu; if (cy>mcy&&i) mcy=cy; if (mu>0) slow++; acy+=cy; pb[i]=b; pcy[i]=cy; bits+=b; err+=pe[i]; swap(P1,P2); memcpy(&seen[(size_t)i*W*H],P1.data(),W*H); }
		costs(costA,fA,.05); costs(costB,fB,.05); fprintf(stderr,"\n  pass %d lambda %.1f: %.0f KB, error %.2f a point; cycles %.0f, most %.0f, %d held back",it,lam,bits/8192,sqrt(err/((double)n*W*H)),acy/n,mcy,slow); if (it<passes-1) { double r=bits/8/want; lam*=pow(r,it<2?1.1:1.3); } }
	/* codes from what was really used */ Enc A=codes(lengths(fA,16)),B; { /* the most used squares first is not needed: the table gives the number */ } B=codes(lengths(fB,16)); vector<vector<u8>> rec(n); size_t tot=0; 
	for (int i=0;i<n;i++) { Bits b; const u8* a=&pic[(size_t)i*W*H]; for (int t=0;t<N8;) { Choice& c=all[i][t]; b.put(A.code[c.a],A.len[c.a]); if (c.a&&c.a<=KEEP) { t+=keepn[c.a-1]; continue; } if (!c.a) for (int s=0;s<4;s++) { int v=c.b[s]; b.put(B.code[v],B.len[v]); if (v==K) { b.put(c.two[s][0],8); b.put(c.two[s][1],8); b.put(c.mask[s],16); } if (v==K+1) { int sx=(t&31)*8+(s&1)*4,sy=(t>>5)*8+(s>>1)*4; for (int j=0;j<16;j++) b.put(a[(sy+(j>>2))*W+sx+(j&3)],8); } } t++; } b.flush(); rec[i]=b.o; tot+=b.o.size(); }
	fprintf(stderr,"\n  %zu bytes, first %zu, largest later %zu\n",tot,rec[0].size(),[&]{ size_t m=0; for (int i=1;i<n;i++) m=max(m,rec[i].size()); return m; }());
	FILE* f=fopen(av[4],"wb"); auto w32=[&](u32 v){ u8 b[4]={(u8)(v>>24),(u8)(v>>16),(u8)(v>>8),(u8)v}; fwrite(b,1,4,f); }; w32(n); w32(K); w32(SA); w32(SB); fwrite(A.len.data(),1,SA,f); fwrite(B.len.data(),1,SB,f); for (int i=SA+SB;i&3;i++) fputc(0,f); fwrite(book.data(),1,K*16,f); for (auto& r:rec) w32(r.size()); for (auto& r:rec) fwrite(r.data(),1,r.size(),f); fclose(f);
	/* what the console adds up: kind (1: a square of four, 0: one of eight) and the number in its table */
	{ char nm[999]; snprintf(nm,999,"%s.cnt",av[4]); FILE* q=fopen(nm,"wb"); for (int i=0;i<n;i++) { int c[14]={0}; for (int t=0;t<N8;) { Choice& h=all[i][t]; c[0]++; if (h.a&&h.a<=KEEP) { t+=keepn[h.a-1]; continue; } if (h.a) c[1+((h.a-1-KEEP)%(2*R+1)-R&3)]++; else for (int s=0;s<4;s++) { int v=h.b[s]; c[v<K?5:v==K?6:v==K+1?7:8+((v-K-2)%(2*R+1)-R&3)]++; } t++; } fwrite(c,4,14,q); } fclose(q); }
	{ char nm[999]; snprintf(nm,999,"%s.sym",av[4]); FILE* g=fopen(nm,"wb"); auto mv=[](int v){ return (u16)((v/(2*R+1)-R)*256+v%(2*R+1)-R); }; auto p=[&](u16 a,u16 b){ fwrite(&a,2,1,g); fwrite(&b,2,1,g); };
	for (int i=0;i<n;i++) for (int t=0;t<N8;) { Choice& c=all[i][t]; if (c.a&&c.a<=KEEP) { p(0,keepn[c.a-1]); t+=keepn[c.a-1]; continue; } p(0,c.a?mv(c.a-1-KEEP):0); if (!c.a) for (int s=0;s<4;s++) { int v=c.b[s]; p(1,v<K?v<<4:v==K?7:v==K+1?9:mv(v-K-2)); } t++; } fclose(g); }
	char nm[999]; snprintf(nm,999,"%s.cyc",av[4]); f=fopen(nm,"wb"); fwrite(pcy.data(),8,n,f); fclose(f); snprintf(nm,999,"%s.seen",av[4]); f=fopen(nm,"wb"); fwrite(seen.data(),1,seen.size(),f); fclose(f); return 0; }
