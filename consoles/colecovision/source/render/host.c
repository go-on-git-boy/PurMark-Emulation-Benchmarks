/* host.c : draws the Dreamcast game's own scenes on this computer. See README.md */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <sys/mman.h>
typedef unsigned u32; typedef volatile unsigned vu32; typedef unsigned short u16; typedef unsigned char u8;
#define R(a) (*(vu32*)(unsigned long)(a))
#define P(a) R(0xA05F8000u+(a))
#define CONSOLE "DREAMCAST"
static vu32* sq=(vu32*)0xE0000000; typedef union { u32 u[8]; float f[8]; } W;
static int PIXELS; static int layer,part_; static float XM[16],fog0,fog1; static u32 fogc;
static void ftrv(float* x,float* y,float* z,float* w) { float a=*x,b=*y,c=*z,d=*w; *x=XM[0]*a+XM[4]*b+XM[8]*c+XM[12]*d; *y=XM[1]*a+XM[5]*b+XM[9]*c+XM[13]*d; *z=XM[2]*a+XM[6]*b+XM[10]*c+XM[14]*d; *w=XM[3]*a+XM[7]*b+XM[11]*c+XM[15]*d; }
static void ta(const u32* d);
static void pref(void* q) { unsigned long a=(unsigned long)q; if ((a>>24)==0xE1) { memcpy((void*)(0xA4000000ul+(a&0x7fffe0)),(void*)(a&~31ul),32); return; } if ((a>>24)==0xE0) ta((u32*)(a&~31ul)); }
#include "build/base.h"
#include "build/power.h"
#include "build/shapes.h"
#include "build/colormap.h"
#include "build/art.h"
#include "build/models.h"
#include "build/load.h"
#include "build/scenes.h"
typedef struct { int magic; } Kept;
#include "build/show.h"
#include "build/mouth.h"
/* ---- the picture chip ---- */
static int PW=1280,PH=960; static float ox,oy,sx=2,sy=2; /* size of the drawing, and which part of the 640x480 screen it shows */
static float *Z,*C; static u8 *S,*D,*Y; static u32 layers=~0u; static int only0,only1=1<<30,noshadow; /* C: red, green, blue, cover */
typedef struct { float x,y,z,u,v; u32 c; } V; typedef struct { V v[3]; u32 h[4]; float far; } T3; static T3* late; static int nlate,mlate;
static float INK=1.12f,THIN=0,SAT=1.1f,GAIN=1.3f; static u32* O; static u8* LAYER_; static int HOLD; static int now_part; static u32 H[4]; static V tri[3]; static int nv; static float mv[9]; static int mt,shadowlast;
static void texel(u32 h2,u32 tcw,float u,float v,float* o) { if (h2>>15&1) v=v<0?0:v>.999f?.999f:v; if (h2>>16&1) u=u<0?0:u>.999f?.999f:u; int us=8<<(h2>>3&7),vs=8<<(h2&7),x=(int)floorf(u*us)&(us-1),y=(int)floorf(v*vs)&(vs-1); u32 at=(tcw&0x1fffff)<<3,i; if (tcw>>26&1) i=y*us+x; else { int m=us<vs?us:vs; i=(tw[y&(m-1)]|tw[x&(m-1)]<<1)+(us>vs?x/m:y/m)*m*m; } u16 c=*(u16*)(0xA4000000ul+at+i*2);
	if ((tcw>>27&7)==1) { o[0]=(c>>11)/31.f; o[1]=(c>>5&63)/63.f; o[2]=(c&31)/31.f; o[3]=1; } else { o[3]=(c>>12)/15.f; o[0]=(c>>8&15)/15.f; o[1]=(c>>4&15)/15.f; o[2]=(c&15)/15.f; } }
static void draw(const V* t,const u32* h,int solid) { float ax=(t[0].x-ox)*sx,ay=(t[0].y-oy)*sy,bx=(t[1].x-ox)*sx,by=(t[1].y-oy)*sy,cx=(t[2].x-ox)*sx,cy=(t[2].y-oy)*sy,a=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax); if (fabsf(a)<1e-6f) return; a=1/a;
	int x0=floorf(fminf(ax,fminf(bx,cx))),x1=ceilf(fmaxf(ax,fmaxf(bx,cx))),y0=floorf(fminf(ay,fminf(by,cy))),y1=ceilf(fmaxf(ay,fmaxf(by,cy))); if (x0<0) x0=0; if (y0<0) y0=0; if (x1>PW) x1=PW; if (y1>PH) y1=PH;
	for (int y=y0;y<y1;y++) for (int x=x0;x<x1;x++) { float X=x+.5f,Y_=y+.5f,p=((bx-X)*(cy-Y_)-(by-Y_)*(cx-X))*a,q=((cx-X)*(ay-Y_)-(cy-Y_)*(ax-X))*a,r=1-p-q; if (p<0||q<0||r<0) continue; int i=y*PW+x; float iz=p*t[0].z+q*t[1].z+r*t[2].z; if (iz<Z[i]) continue;
		float o[4],g[4]; for (int k=0;k<4;k++) { int s=k==3?24:16-k*8; g[k]=((t[0].c>>s&255)*p*t[0].z+(t[1].c>>s&255)*q*t[1].z+(t[2].c>>s&255)*r*t[2].z)/iz/255; }
		if (h[0]&8) { texel(h[2],h[3],(p*t[0].u*t[0].z+q*t[1].u*t[1].z+r*t[2].u*t[2].z)/iz,(p*t[0].v*t[0].z+q*t[1].v*t[1].z+r*t[2].v*t[2].z)/iz,o); if (PIXELS) { u32 tx=(h[3]&0x1fffff)<<3; if (tx==TX_SMOKE) continue; if (tx==TX_GLOW) { u32 tint=t[0].c&0xffffff; if (tint==0xff80a0||tint==0x8070ff||(now_part==BATTLE&&(Z[i]>.0004f||tint==0xff3070))) continue; o[3]=o[3]>.22f?.55f:0; } if (tx==TX_LID||tx==TX_LITTLE||tx==TX_FONT) o[3]=o[3]>.5f; if (tx>=TX_FIRE&&tx<TX_LIVE(0)) for (int k=0;k<4;k++) o[k]=floorf(o[k]*3+.5f)/3; float m=fmaxf(g[0],fmaxf(g[1],g[2])),q=m<.42f?.36f:m<.7f?.62f:m<.93f?.86f:1; if (m>.001f&&solid) for (int k=0;k<3;k++) g[k]*=q/m; } for (int k=0;k<4;k++) o[k]*=g[k]; } else memcpy(o,g,16);
		if ((h[2]>>22&3)==0) { float d=1/iz,f=(d-fog0)/(fog1-fog0); f=f<0?0:f>1?1:f; if (PIXELS) f=floorf(f*3+.5f)/3; for (int k=0;k<3;k++) o[k]+=((fogc>>(16-k*8)&255)/255.f-o[k])*f; }
		float* c=C+i*4; if (solid) { o[3]=1; memcpy(c,o,16); Z[i]=iz; O[i]=h[3]*31+layer; LAYER_[i]=layer; Y[i]=h[0]>>7&1; } else { int s=h[2]>>29,d=h[2]>>26&7; float A=s==4?o[3]:1,B=d==5?1-o[3]:1; for (int k=0;k<3;k++) { c[k]=c[k]*B+o[k]*A; if (c[k]>1) c[k]=1; } if (d==5) c[3]=c[3]*B+A; } } }
static void toggle(const float* t) { V v[3]; for (int i=0;i<3;i++) v[i]=(V){t[i*3],t[i*3+1],t[i*3+2]}; float ax=(v[0].x-ox)*sx,ay=(v[0].y-oy)*sy,bx=(v[1].x-ox)*sx,by=(v[1].y-oy)*sy,cx=(v[2].x-ox)*sx,cy=(v[2].y-oy)*sy,a=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax); if (fabsf(a)<1e-6f) return; a=1/a;
	int x0=floorf(fminf(ax,fminf(bx,cx))),x1=ceilf(fmaxf(ax,fmaxf(bx,cx))),y0=floorf(fminf(ay,fminf(by,cy))),y1=ceilf(fmaxf(ay,fmaxf(by,cy))); if (x0<0) x0=0; if (y0<0) y0=0; if (x1>PW) x1=PW; if (y1>PH) y1=PH;
	for (int y=y0;y<y1;y++) for (int x=x0;x<x1;x++) { float X=x+.5f,Y_=y+.5f,p=((bx-X)*(cy-Y_)-(by-Y_)*(cx-X))*a,q=((cx-X)*(ay-Y_)-(cy-Y_)*(ax-X))*a,r=1-p-q; if (p<0||q<0||r<0) continue; int i=y*PW+x; if (p*v[0].z+q*v[1].z+r*v[2].z>Z[i]) S[i]^=1; } }
static int hidden(void) { return !(layers>>layer&1)||(part_>0&&(part_<only0||part_>only1)); }
static void tri_(void) { int list=H[0]>>24&7; if (hidden()) return; if (list==OPAQUE) draw(tri,H,1); else { if (nlate==mlate) late=realloc(late,(mlate=mlate*2+4096)*sizeof *late); T3* t=late+nlate++; memcpy(t->v,tri,sizeof tri); memcpy(t->h,H,16); t->far=(tri[0].z+tri[1].z+tri[2].z)/3+nlate*1e-9f; } }
static void ta(const u32* d) { const float* f=(const float*)d; u32 k=d[0]>>29; if (k==4) { memcpy(H,d,16); nv=0; mt=0; shadowlast=(d[0]>>24&7)==1&&(d[1]>>29)==1; return; } if (k!=7) return;
	if ((H[0]>>24&7)==1) { if (!(d[0]&0x10000000)&&0) return; } 
	V v={f[1],f[2],f[3]}; if (H[0]&1) { u32 a=d[4]&0xffff0000,b=d[4]<<16; memcpy(&v.u,&a,4); memcpy(&v.v,&b,4); } else { v.u=f[4]; v.v=f[5]; } v.c=d[6]; if (nv<3) tri[nv++]=v; else { if (nv&1) ; tri[0]=tri[1]; tri[1]=tri[2]; tri[2]=v; } if (nv==3) tri_(); if (d[0]&0x10000000) nv=0; }
/* shadows: the solids from the limbs to the ground */
static void shades(void) { static const u8 t[36]={0,1,2,1,3,2, 4,6,5,5,6,7, 0,4,1,1,4,5, 2,3,6,3,7,6, 0,2,4,2,6,4, 1,5,3,3,5,7}; if (noshadow) return; Pose w=placed(0,0,0,0,1); at(&w); usexf();
	for (int n=0;n<nshadow;n++) { const Shadow* s=shadows_+n; P3 e[2]={s->a,s->b}; float p[8][3],q[8][3]; float dx=e[1].x-e[0].x+(e[1].y-e[0].y)*(-LX/LY),dz=e[1].z-e[0].z+(e[1].y-e[0].y)*(-LZ/LY),l=s->r/fsqrt_(dx*dx+dz*dz+1e-4f),wx=-dz*l,wz=dx*l,gx=dx*l,gz=dz*l; int bad=0;
		for (int i=0;i<2;i++) for (int j=0;j<2;j++) { float S_=j?1:-1,E=i?1:-1,X=e[i].x+wx*S_+gx*E,Z_=e[i].z+wz*S_+gz*E,h=e[i].y-s->ground; float* o=p[i*2+j]; o[0]=X; o[1]=e[i].y; o[2]=Z_; o=p[4+i*2+j]; o[0]=X-h*(LX/LY); o[1]=s->ground; o[2]=Z_-h*(LZ/LY); }
		for (int i=0;i<8;i++) { RP r=moved(p[i][0],p[i][1],p[i][2]); if (r.iz<0) { bad=1; break; } q[i][0]=r.x; q[i][1]=r.y; q[i][2]=r.iz; } if (bad) continue;
		memset(S,0,PW*PH); for (int i=0;i<12;i++) { float v[9]; for (int k=0;k<3;k++) memcpy(v+k*3,q[t[i*3+k]],12); toggle(v); } for (int i=0;i<PW*PH;i++) if (S[i]&&Y[i]) D[i]=1; }
	for (int i=0;i<PW*PH;i++) if (D[i]) for (int k=0;k<3;k++) C[i*4+k]*=120/256.f; }
static int farther(const void* a,const void* b) { float x=((T3*)a)->far,y=((T3*)b)->far; return x<y?-1:x>y; }
static void clear(void) { for (int i=0;i<PW*PH;i++) Z[i]=0; memset(C,0,PW*PH*16); memset(D,0,PW*PH); memset(Y,0,PW*PH); nlate=0; layer=0; part_=0; }
static void lay(void) { qsort(late,nlate,sizeof *late,farther); for (int i=0;i<nlate;i++) draw(late[i].v,late[i].h,0); nlate=0; }
static void size(int w,int h,int over,float x,float y,float vw,float vh) { PW=w*over; PH=h*over; ox=x; oy=y; sx=PW/vw; sy=PH/vh; free(Z); free(C); free(S); free(D); free(Y); Z=malloc(PW*PH*4); C=malloc(PW*PH*16); S=malloc(PW*PH); D=malloc(PW*PH); free(O); O=calloc(PW*PH,4); free(LAYER_); LAYER_=calloc(PW*PH,1); Y=malloc(PW*PH); }
/* the drawing goes out as red, green, blue, cover, one byte each, made smaller by "over" */
static void out(FILE* f,int over) { int w=PW/over,h=PH/over; u8* o=malloc(w*h*4); for (int y=0;y<h;y++) for (int x=0;x<w;x++) { float s[4]={0}; for (int b=0;b<over;b++) for (int a=0;a<over;a++) { float* c=C+((y*over+b)*PW+x*over+a)*4; for (int k=0;k<4;k++) s[k]+=c[k]; } float A=s[3]/(over*over); for (int k=0;k<3;k++) { float v=A>.001f&&A<.999f?s[k]/s[3]:s[k]/(over*over); o[(y*w+x)*4+k]=v>1?255:(int)(v*255+.5f); } o[(y*w+x)*4+3]=A>1?255:(int)(A*255+.5f); } fwrite(o,1,w*h*4,f); fflush(f); free(o); }
/* the drawing as pixel art: what most of the point shows, and the dark line */
static int ground_(u32 o) { for (int l=0;l<20;l++) { u32 t[3]={T565(TX_TONGUE),T565(TX_FLOOR),T565(TX_WALL)}; for (int k=0;k<3;k++) if (o==t[k]*31+l) return 1; } return 0; }
static void outplain(FILE* f,int over) { int w=PW/over,h=PH/over,n=over*over; u8* o=calloc(w*h,4),*e=calloc(w*h,1); float* z=calloc(w*h,4); u8* gr=calloc(w*h,1);
	for (int y=0;y<h;y++) for (int x=0;x<w;x++) { int best=-1,bi=0; int at[64]; for (int b=0;b<over;b++) for (int a=0;a<over;a++) at[b*over+a]=(y*over+b)*PW+x*over+a; unsigned char used[64]={0}; for (int i=0;i<n;i++) { if (used[i]) continue; int m=0; float* p=C+at[i]*4; for (int j=0;j<n;j++) { float* q=C+at[j]*4; if (fabsf(p[0]-q[0])+fabsf(p[1]-q[1])+fabsf(p[2]-q[2])+fabsf(p[3]-q[3])<.06f) m++,used[j]=1; } if (m<n&&O[at[i]]&&!ground_(O[at[i]])) m=m*5/4; if (m>best) { best=m; bi=at[i]; } } { int c=0; for (int i=0;i<n;i++) c+=C[at[i]*4+3]>.5f&&!(HOLD&&LAYER_[at[i]]==1); if (HOLD?c*2<n:c<THIN*n) { z[y*w+x]=0; continue; } } float L_=C[bi*4]*.3f+C[bi*4+1]*.59f+C[bi*4+2]*.11f; for (int k=0;k<4;k++) { float v=C[bi*4+k]; if (k<3) v=(L_+(v-L_)*SAT)*GAIN; if (v<0) v=0; o[(y*w+x)*4+k]=v>1?255:(int)(v*255+.5f); } z[y*w+x]=Z[bi]; gr[y*w+x]=ground_(O[bi]); }
	for (int y=0;y<h;y++) for (int x=0;x<w;x++) for (int k=0;k<4;k++) { int X=x+(k==0)-(k==1),Y_=y+(k==2)-(k==3); if (X<0||Y_<0||X>=w||Y_>=h) continue; if (!gr[Y_*w+X]&&z[Y_*w+X]>.0003f&&z[Y_*w+X]>z[y*w+x]*INK) e[y*w+x]=1; }
	if (INK<50) for (int i=0;i<w*h;i++) if (e[i]) { o[i*4]=10; o[i*4+1]=4; o[i*4+2]=14; o[i*4+3]=255; } fwrite(o,1,w*h*4,f); fflush(f); free(o); free(e); free(z); free(gr); }
/* every material gets one colour */
static void avg(u16* t,int x0,int y0,int w,int h,int st,int tw_) { long r=0,g_=0,b=0; for (int p=0;p<2;p++) { u16 c=r/(w*h)<<11|g_/(w*h)<<5|b/(w*h); for (int y=y0;y<y0+h;y++) for (int x=x0;x<x0+w;x++) { u16* q=t+(tw_?(tw[y]|tw[x]<<1):y*st+x); if (p) *q=c; else { r+=*q>>11; g_+=*q>>5&63; b+=*q&31; } } if (!p&&0) break; if (!p) continue; } }
static u16 sc_(u16 c,float k) { int r=(c>>11)*k,g_=(c>>5&63)*k,b=(c&31)*k; return (r>31?31:r)<<11|(g_>63?63:g_)<<5|(b>31?31:b); }
static void plain_(void) { u16* M=(u16*)0xA4000000ul; for (int s=0;s<8;s++) { u16* t=M+TX_SKIN(s)/2; avg(t,0,0,128,128,256,1); for (int c=0;c<24;c++) if (c!=EYE) avg(t,(c&7)*32,128+(c>>3)*32,32,32,256,1); else avg(t,(c&7)*32,128+(c>>3)*32,32,32,256,1); }
	avg(M+TX_TONGUE/2,0,0,256,256,256,1); avg(whole[5],0,0,256,512,256,0);
	u16 p=c565(.52f,.33f,.26f),q=c565(.26f,.17f,.14f); for (int y=0;y<256;y++) for (int x=0;x<256;x++) M[TX_FLOOR/2+(tw[y]|tw[x]<<1)]=(y&31)<3?q:p;
	for (int y=0;y<256;y++) for (int x=0;x<256;x++) { int row=y>>5,off=(row&1)*32,j=(y&31)<4||((x+off)&63)<4; u16 c=j?c565(.17f,.12f,.12f):((x+off>>6)*5+row*3)%7==0?c565(.44f,.21f,.18f):c565(.58f,.27f,.24f); whole[4][y*256+x]=whole[4][65536+y*256+x]=M[TX_WALL/2+(tw[y]|tw[x]<<1)]=c; }
	for (int y=0;y<256;y++) for (int x=0;x<256;x++) { static const int cy[2]={64,176},rr[2]={38,66}; u16 c=c565(.17f,.12f,.18f); for (int k=0;k<2;k++) { float dx=x-128,dy=y-cy[k],d=fsqrt_(dx*dx+dy*dy)/rr[k]; if (d<1) c=d>.8f?c565(.62f,.55f,.62f):d>.36f?c565(.27f,.22f,.28f):c565(.5f,.44f,.5f); } if (x<9||y<9||x>246||y>246) c=c565(.42f,.32f,.38f); M[TX_AMP/2+(tw[y]|tw[x]<<1)]=c; }
	for (int s=0;s<4;s++) for (int y=0;y<256;y++) for (int x=0;x<256;x++) { static u16 row[4][256]; if (!x) { int b=y/32*32+16; long r=0,g_=0,bl=0; for (int i=0;i<256;i++) { u16 c=M[TX_SKY(s)/2+(tw[b]|tw[i]<<1)]; if (y%32) c=row[s][0]; r+=c>>11; g_+=c>>5&63; bl+=c&31; } row[s][0]=r/256<<11|g_/256<<5|bl/256; } whole[s][y*256+x]=whole[s][65536+y*256+x]=M[TX_SKY(s)/2+(tw[y]|tw[x]<<1)]=row[s][0]; } }

static void to(int part,int want) { if (part!=now_part||want<(int)step) { now_part=part; step=0; rs=7; memset(&g,0,sizeof g); for (int i=0;i<24;i++) g.s[i]=fsin(i*.37f); if (part==BATTLE) for (int i=0;i<130;i++) fire(i&1); } while ((int)step<want) { logic(part); if (part==BATTLE) fire(step&1); step++; } }
static void scene(int part) { float T=(int)step/60.f; fogged=2u<<22; ambient=24; nshadow=0; clear(); u32 keep=layers; layers=0; step_=step^1; liveside^=1; { liveside=0; for (int k=0;k<2;k++) { step_=k; if (part==FLIGHT) living(0,0,LT,6,9); else if (part==RACE) living(1,5,LT,0,5); else if (part==CROWD) living(0,4,LT,0,2.2f); } memcpy((void*)(0xA4000000ul+TX_LIVE(0)),(void*)(0xA4000000ul+TX_LIVE(1)),0x20000); memcpy((void*)(0xA4000000ul+TX_LIVE(2)),(void*)(0xA4000000ul+TX_LIVE(3)),0x20000); } layers=keep; clear();
	layer=0; if (part==FLIGHT) flight(T); else if (part==RACE) race(T); else if (part==CROWD) crowd(T); else battle(T); shades(); layer=16; part_=0; fogged=2u<<22; if (LOOPK) travel=0; glass(part,GT>=0?GT:T); lay(); }
#ifndef TOOL
/* host SCENE STEP [STEP2 EVERY] : pictures of whole scenes. Settings by environment: LAYERS (bits, 16 = see-through things), W, H, OVER */
static int env(const char* n,int d) { return getenv(n)?(int)strtoul(getenv(n),0,0):d; }
#endif
static void begin_(void) { mmap((void*)0xA4000000ul,0x800000,3,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED,-1,0); mmap((void*)0xE0000000ul,0x2000,3,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED,-1,0); mmap((void*)0xE1000000ul,0x800000,3,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED,-1,0); mmap((void*)0xA05F8000ul,0x2000,3,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED,-1,0); textures(); clay_start(); }
#ifndef TOOL
#define env_(n) if (getenv(#n)) n=atof(getenv(#n))
int main(int c,char** v) { begin_(); if (getenv("PLAIN")) { PIXELS=atoi(getenv("PLAIN")); if (PIXELS) plain_(); } if (getenv("INK")) INK=atof(getenv("INK")); if (getenv("HOLD")) HOLD=1; if (getenv("THIN")) THIN=atof(getenv("THIN")); if (getenv("SAT")) SAT=atof(getenv("SAT")); if (getenv("GAIN_")) GAIN=atof(getenv("GAIN_")); env_(CT); env_(LOOPK); env_(HEAD); env_(NECKP); env_(CAR); env_(LEVEL); env_(KIT); env_(SAY); env_(STR); env_(ST); env_(GT); env_(SHAKE); env_(NOBITS); env_(ET); env_(LID); env_(GATE); env_(MICOFF); env_(EYES); env_(MICONLY); env_(NOTUBE); int over=env("OVER",4),w=env("W",320),h=env("H",240); layers=env("LAYERS",-1); noshadow=env("NOSHADOW",0); size(w,h,over,env("VX",0),env("VY",0),env("VW",640),env("VH",480)); int p=atoi(v[1]),a=atoi(v[2]),b=c>3?atoi(v[3]):a,e=c>4?atoi(v[4]):1; for (int s=a;s<=b;s+=e) { if (p==4) { clear(); intro(s); lay(); } else if (p==5) { clear(); results(s); lay(); } else { to(p,ST>=0?(int)ST:s); if (SHAKE>=0) g.shake=SHAKE; if (NOBITS) for (int i=0;i<96;i++) g.bits[i].life=0; { u32 k=step; step=s; scene(p); step=k; } } if (PIXELS) outplain(stdout,over); else out(stdout,over); } return 0; }
#endif
