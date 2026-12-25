/* host.h : the maker, runs on a PC: plays the whole game once and writes the ROMs with just the models, tints and haze that it met */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "font.h"
typedef struct { float x[4],y[4],z[4],n[3],c[3]; int how,corners,normals; } Q; /* c: its colour, 0 to 1 */
static Q* qs; static int nq,nmodel=1,nland; static struct { int from,n; } models_[MODELS],lands[LANDS]; static u8 needl[LANDS][HAZES]; static u32 used[MODELS][512][HAZES]; static u32 hazec; static int most,things,mostl; static float* pics[TEXTURES];
static u32 now; u32 stage_time(void) { return now; } void stage_idle(void) { now+=1000; } const char* stage_name(void) { return "HOST"; } void stage_finish(void) { }
void stage_show(void) { now+=34768; if (things>most) most=things; things=0; }
/* pictures give the mean colour of the piece that a polygon would show */
void host_picture(int id,const u32* P) { int i,k; pics[id]=malloc(65536*16); for (i=0;i<65536;++i) { for (k=0;k<3;++k) pics[id][i*4+k]=(P[i]>>k*8&255)/255.f; pics[id][i*4+3]=(P[i]>>24)>127; } }
static void mean(int id,const float* s,int n,float* c) { float a=1e9f,b=1e9f,A=-1e9f,B=-1e9f,w=0; int i,x,y; double r[3]={0,0,0}; if (!pics[id]) { c[0]=c[1]=c[2]=1; return; } for (i=0;i<n;++i) { a=fminf(a,s[i*2]); A=fmaxf(A,s[i*2]); b=fminf(b,s[i*2+1]); B=fmaxf(B,s[i*2+1]); } if (A-a>1) A=a+1; if (B-b>1) B=b+1;
	for (y=(int)floorf(b*256);y<=(int)floorf(B*256-.01f)||y==(int)floorf(b*256);++y) for (x=(int)floorf(a*256);x<=(int)floorf(A*256-.01f)||x==(int)floorf(a*256);++x) { const float* p=pics[id]+((y&255)*256+(x&255))*4; float k=p[3]+.0001f; for (i=0;i<3;++i) r[i]+=p[i]*k; w+=k; } for (i=0;i<3;++i) c[i]=r[i]/w; }
static const float GAIN[TEXTURES]={1.45f,1,1.25f,1.15f,1.5f,1,1,1.4f,1,1,1.05f,1};
static void add(const float* x,const float* s,const u32* c,int n) { Q* q=qs+nq++; int k,i; float C[3]={1,1,1}; for (k=0;k<4;++k) { i=k<n?k:n-1; q->x[k]=x[i*3]; q->y[k]=x[i*3+1]; q->z[k]=x[i*3+2]; } mean(tex,s,n,q->c);
	if (c) for (i=0;i<3;++i) { C[i]=0; for (k=0;k<n;++k) C[i]+=(c[k]>>i*8&255)/255.f/n; } for (i=0;i<3;++i) { q->c[i]*=C[i]*GAIN[tex]; if (q->c[i]>1) q->c[i]=1; } q->how=state; q->corners=n; q->normals=!c||(state&LIT);
	{ float A[3],B[3],l; for (i=0;i<3;++i) { A[i]=x[6+i]-x[i]; B[i]=(n==4?x[9+i]:x[6+i])-x[3+i]; } q->n[0]=A[1]*B[2]-A[2]*B[1]; q->n[1]=A[2]*B[0]-A[0]*B[2]; q->n[2]=A[0]*B[1]-A[1]*B[0]; l=sqrtf(q->n[0]*q->n[0]+q->n[1]*q->n[1]+q->n[2]*q->n[2])+1e-12f; for (i=0;i<3;++i) q->n[i]/=l; } }
int stage_model(const P3* P,const u16* I,int ni,u32 solid) { int i,k,n; models_[nmodel].from=nq; for (i=0;i<ni;i+=n==4?6:3) { const u16* q=I+i; float x[12],s[8]; n=i+6<=ni&&q[0]==q[3]&&q[2]==q[4]?4:3; for (k=0;k<n;++k) { const P3* v=P+q[k==3?5:k]; x[k*3]=v->x; x[k*3+1]=v->y; x[k*3+2]=v->z; s[k*2]=v->s; s[k*2+1]=v->t; } add(x,s,0,n); } models_[nmodel].n=nq-models_[nmodel].from; return nmodel++; }
int stage_land(const V* v,const u16* I,int ni) { int i,k,n; lands[nland].from=nq; for (i=0;i<ni;i+=n==4?6:3) { const u16* q=I+i; float x[12],s[8]; u32 c[4]; n=i+6<=ni&&q[0]==q[3]&&q[2]==q[4]?4:3; for (k=0;k<n;++k) { const V* p=v+q[k==3?5:k]; x[k*3]=p->x; x[k*3+1]=p->y; x[k*3+2]=p->z; s[k*2]=p->s; s[k*2+1]=p->t; c[k]=p->c; } add(x,s,c,n); } lands[nland].n=nq-lands[nland].from; return nland++; }
/* the land that follows goes into the last piece, too */
void host_join(void) { lands[nland-2].n+=lands[nland-1].n; --nland; }
static void need(int id,int hue,int f) { if (f) hazec=fog.c; ++used[id][hue][f]; }
static void disc(float x,float y,float z,float w,float h,int l,int hue,int f,int half) { things+=3; }
void stage_mesh(int id,const float* m,u32 c) { int L,h=tint(c,&L),f=haze(m[11]); used[id][h][f]+=models_[id].n; if (f) hazec=fog.c; things+=models_[id].n; }
void stage_put(int id,const float* m) { int f=haze(m[11]); needl[id][f]=1; if (f) hazec=fog.c; things+=lands[id].n; }
void stage_noise(int loud) { } void stage_quiet(void) { } void stage_tune(const s16* t,int n,const s16* b,int m) { } void stage_text(int x,int y,const char* t,int c) { } void stage_area(int x,int y,int w,int h,int c) { } void stage_wipe(void) { }
static void save(const char* n,const void* d,size_t l) { FILE* f=fopen(n,"wb"); fwrite(d,1,l,f); fclose(f); }
static u8 data[DATASIZE]; static void p16(u32 a,u32 v) { data[a]=v; data[a+1]=v>>8; } static void p32(u32 a,u32 v) { p16(a,v); p16(a+2,v>>16); }
#define POLYWORDS 0x400000
static u32* rom; static u32 at=16; static u32 fbits(float f) { u32 v; memcpy(&v,&f,4); return v; }
static void put3(const Q* q,int k) { rom[at++]=fbits(q->x[k]); rom[at++]=fbits(q->y[k]); rom[at++]=fbits(q->z[k]); }
/* a model: the first two corners of a polygon come as an edge that isn't drawn, unless the polygon goes on from the one before */
static int same(const Q* a,int i,const Q* b,int j) { return a->x[i]==b->x[j]&&a->y[i]==b->y[j]&&a->z[i]==b->z[j]; } static int joined,drawn;
static void put_model(u32 a,int from,int n) { int i,k; p32(a,at); for (i=0;i<n;++i) { Q* q=qs+from+i,*p=q-1; int next=i&&memcmp(q->c,p->c,12); ++drawn; if (!i) { put3(q,1); put3(q,0); } else if (p->corners==4&&same(q,1,p,2)&&same(q,0,p,3)) ++joined; else { rom[at++]=1|2<<8; rom[at-1]=1; at+=3; put3(q,1); put3(q,0); }
		rom[at++]=(q->corners==4?1:2)|2<<8|(q->normals?1:2)<<10|(next?1<<12:0)|(q->how&(GLASS|GLOW)?1<<13:0)|(q->how&BOTHSIDES?1<<14:0)|(q->how&LIT?1:0)<<17; for (k=0;k<3;++k) rom[at++]=fbits(q->n[k]); put3(q,2); if (q->corners==4) put3(q,3); else at+=3; } if (!n) at+=6; rom[at]=0; at+=10; if (at>POLYWORDS-1000) { fprintf(stderr,"model ROM full\n"); exit(1); } }
/* colours: first as they should be, then at most 1023 of them */
static struct { float c[3]; double w; int to; } want[32768]; static u32* bank; static u8* flags; static int nbank=8;
static int colour(const float* c,double w) { int k,v=0; for (k=0;k<3;++k) { int x=(int)(c[k]*31+.5f); v|=(x<0?0:x>31?31:x)<<k*5; } want[v].w+=w; return v; }
static int list(int from,int n,int hue,int f,double w,int own) { int i,k,a=nbank; for (i=0;i<n;++i) { Q* q=qs+from+i; float c[3]; if (i&&!memcmp(q->c,q[-1].c,12)) continue; for (k=0;k<3;++k) { float t=own?1:(hue>>(6-k*3)&7)/7.f,h=(hazec>>k*8&255)/255.f; c[k]=q->c[k]*t; c[k]+=(h-c[k])*HAZE[f]; } flags[nbank]=own&&!(q->how&LIT); bank[nbank++]=colour(c,w); } if (n==0) ++nbank; nbank=(nbank+7)&~7; if (nbank>0xB0000) { fprintf(stderr,"too many colours\n"); exit(1); } return a>>3; }
static void letters(void) { int n,x,y,i,j; for (n=0;n<64;++n) for (y=0;y<18;++y) { u32 r=0; for (x=0;x<12;++x) { int s=0; for (j=0;j<4;++j) for (i=0;i<4;++i) { int X=(x*4+i)*8/48,Y=(y*4+j)*12/72; s+=font[n][Y]>>X&1; } r|=(s>=11?2:s>=4?1:0)<<x*2; } p32(AT_LETTERS+n*72+y*4,r); } }
u32 host_check(void); int main(void) { int i,j,k,t,h,f,n=0; double e=0,W=0; qs=malloc(sizeof(Q)*400000); game(); bank=calloc(0x100000,4); flags=calloc(0x100000,1); rom=calloc(POLYWORDS,4); fprintf(stderr,"%d polygons in models, %d models, %d pieces of land, at most %d polygons in a picture, check %08X\n",nq,nmodel-1,nland,most,host_check());
	for (i=1;i<nmodel;++i) put_model(AT_MODEL(i),models_[i].from,models_[i].n); for (i=0;i<nland;++i) { put_model(AT_LAND(i),lands[i].from,lands[i].n); }
	for (t=1;t<nmodel;++t) for (h=0;h<512;++h) for (f=0;f<HAZES;++f) if (used[t][h][f]||(h==0777&&!f)) p16(AT_KEY(t,h,f),list(models_[t].from,models_[t].n,h,f,sqrt(used[t][h][f]+1),0));
	for (h=0;h<512;++h) for (f=0;f<HAZES;++f) if (used[CARDS][h][f]||(h==0777&&!f)) { Q* q=qs+399999; q->c[0]=q->c[1]=q->c[2]=1; q->how=0; p16(AT_KEY(CARDS,h,f),list(399999,1,h,f,sqrt(used[CARDS][h][f]+1),0)); }
	for (i=0;i<nland;++i) { int last=HAZES-1,a=nbank>>3,st=0; while (last&&!needl[i][last]) --last; for (f=0;f<=last;++f) { k=nbank; list(lands[i].from,lands[i].n,0777,f,needl[i][f]?1:.01,1); st=nbank-k; } p32(AT_LAND(i)+4,0x40000+a*8); p32(AT_LAND(i)+8,st); p32(AT_LAND(i)+12,last); }
	{ static int keep[1024],id[32768]; static float C[1024][3]; int m=0; for (i=0;i<32768;++i) if (want[i].w>0) { ++n; for (k=0;k<3;++k) want[i].c[k]=i>>k*5&31; } /* the weightiest first, then moved to the middle of what they stand for */
		if (n>1023) { static double d[32768]; for (i=0;i<32768;++i) d[i]=want[i].w>0?want[i].w*1e6:0; while (m<1023) { int b=0; for (i=0;i<32768;++i) if (d[i]>d[b]) b=i; for (k=0;k<3;++k) C[m][k]=want[b].c[k]; for (i=0;i<32768;++i) if (d[i]>0) { double x=0; for (k=0;k<3;++k) x+=(want[i].c[k]-C[m][k])*(want[i].c[k]-C[m][k]); if (x*want[i].w<d[i]) d[i]=x*want[i].w; } ++m; } } else for (i=0;i<32768;++i) if (want[i].w>0) { for (k=0;k<3;++k) C[m][k]=want[i].c[k]; ++m; }
		for (t=0;t<8;++t) { static double S[1024][4]; memset(S,0,sizeof S); e=W=0; for (i=0;i<32768;++i) if (want[i].w>0) { double b=1e30; for (j=0;j<m;++j) { double x=0; for (k=0;k<3;++k) x+=(want[i].c[k]-C[j][k])*(want[i].c[k]-C[j][k]); if (x<b) { b=x; id[i]=j; } } e+=b*want[i].w; W+=want[i].w; for (k=0;k<3;++k) S[id[i]][k]+=want[i].c[k]*want[i].w; S[id[i]][3]+=want[i].w; } if (n<=1023||t==7) break; for (j=0;j<m;++j) if (S[j][3]>0) for (k=0;k<3;++k) C[j][k]=S[j][k]/S[j][3]; }
		for (j=0;j<m;++j) { u32 v=0x8000; for (k=0;k<3;++k) v|=(u32)(C[j][k]+.5f)<<k*5; p16(AT_COLOURS+2+j*2,v); } for (i=8;i<nbank;++i) bank[i]=(id[bank[i]]+1)|(flags[i]?0xC00:0); fprintf(stderr,"%d colours wanted, %d made, mean error %.2f of 31; %d places in lists\n",n,m,sqrt(e/W),nbank); }
	p32(AT_LISTS,nbank); letters(); fprintf(stderr,"polygon ROM %u of %u, %d of %d polygons joined\n",at,POLYWORDS,joined,drawn); save("poly.bin",rom,at*4); save("bank.bin",bank,nbank*4); save("data.bin",data,sizeof data); return 0; }
