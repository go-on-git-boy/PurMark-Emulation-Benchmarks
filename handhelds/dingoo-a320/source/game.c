/* game.c : Dingoo A320 Benchmark, PurMark Emulation Benchmarks: four scenes that always play the same. The processor does everything by itself:
   it turns and moves the points (gte.h), puts the surfaces in order and draws them (gpu.h), and feeds the sound.
   What is seen follows the Dreamcast version (scenes.h). Every scene is 600 steps, 60 a second; a picture is drawn for every PACE steps.
   PART=0..3 repeats one scene */
typedef unsigned u32; typedef unsigned short u16; typedef short s16; typedef unsigned char u8; typedef signed char s8; typedef int s32;
#include "data.h"
#include "font.h"
#ifndef PART
#define PART -1
#endif
#ifndef PACE
#define PACE 2 /* steps of the game for one picture: 30 pictures a second */
#endif
#define CONSOLE "DINGOO A320"
#define fby() 0
#define STEPS_ 600
#define SLOT 630  /* 60ths of a second for a scene */
#define INTRO 240
#include "load.h"
void* memset(void* d,int c,u32 n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,u32 n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }
#include "gte.h"
#include "gpu.h"
#include "console.h"
typedef struct { s16 m[9],pad; s32 t[3]; } M;
#define wide 0
static s32 ab(s32 a) { return a<0?-a:a; }
static int root(u32 v) { u32 r=0,b=1u<<30; while (b>v) b>>=2; while (b) { if (v>=r+b) { v-=r+b; r=(r>>1)+b; } else r>>=1; b>>=2; } return r; }
static int zm=256,zx,zy; static void focal(int h) { static int was; if (h==was) return; was=zm=h; CT(26,h); zx=160*256/h; zy=120*256/h; } /* how many points one step to the side is at depth 1 */
#define E(...) E_(__VA_ARGS__)
static s32 isin(int a) { return sint[a&1023]; } static s32 icos(int a) { return sint[(a&1023)+256]; }
static u32 rs; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>16; }
static void setrot(const M* a) { const u32* w=(const u32*)a->m; CT(0,w[0]); CT(1,w[1]); CT(2,w[2]); CT(3,w[3]); CT(4,(s32)a->m[8]); }
static void settr(const M* a) { CT(5,a->t[0]); CT(6,a->t[1]); CT(7,a->t[2]); }
static void setlight(const M* a) { const u32* w=(const u32*)a->m; CT(8,w[0]); CT(9,w[1]); CT(10,w[2]); CT(11,w[3]); CT(12,(s32)a->m[8]); }
/* r = a * b, the turning part */
static void mmul(M* r,const M* a,const M* b) { setrot(a); for (int i=0;i<3;i++) { MT(0,(u16)b->m[i]|(u32)b->m[3+i]<<16); MT(1,b->m[6+i]); GO(0x0486012); s32 x=MF(9),y=MF(10),z=MF(11); r->m[i]=x; r->m[3+i]=y; r->m[6+i]=z; } }
static void mvec(const M* a,s32 x,s32 y,s32 z,s32* o) { setrot(a); MT(0,(x&0xFFFF)|y<<16); MT(1,z); GO(0x0486012); o[0]=MF(25); o[1]=MF(26); o[2]=MF(27); }
static void mvec_again(s32 x,s32 y,s32 z,s32* o) { MT(0,(x&0xFFFF)|y<<16); MT(1,z); GO(0x0486012); o[0]=MF(25); o[1]=MF(26); o[2]=MF(27); } /* with the turning of the last mvec */
static void turn(M* m,int ax,int ay,int az) { if (!(ax|az)) { s32 c=isin(ay),d=icos(ay); m->m[0]=d; m->m[1]=0; m->m[2]=c; m->m[3]=0; m->m[4]=4096; m->m[5]=0; m->m[6]=-c; m->m[7]=0; m->m[8]=d; return; } s32 a=isin(ax),b=icos(ax),c=isin(ay),d=icos(ay),e=isin(az),f=icos(az); /* y, then x, then z */
	s32 ca=c*a>>12,da=d*a>>12; m->m[0]=(d*f+ca*e)>>12; m->m[1]=(ca*f-d*e)>>12; m->m[2]=c*b>>12; m->m[3]=b*e>>12; m->m[4]=b*f>>12; m->m[5]=-a; m->m[6]=(da*e-c*f)>>12; m->m[7]=(da*f+c*e)>>12; m->m[8]=d*b>>12; }
static s32 farz=13000; static M cam; static s32 cx,cy,cz; /* where the eye is and how it looks */
static void look(s32 x,s32 y,s32 z,int yaw,int pitch,int roll) { M t; turn(&t,-pitch,yaw,roll); for (int i=0;i<3;i++) for (int j=0;j<3;j++) cam.m[i*3+j]=t.m[j*3+i]<<(i?0:wide); cx=x; cy=y; cz=z; cam.t[0]=cam.t[1]=cam.t[2]=0; setrot(&cam); settr(&cam); }
/* ---- the list of surfaces, far to near ---- */
#define OTN 1640
#define PKW 90000
#define FAR 264 /* 0 to 7: letters and bars; from FAR on: the scene */
#define NIL 0xFFFFFFu
static u32 ot[OTN], pkt[PKW]; static u32 *pk,*o;
#define LINK(z,n) (pk[0]=(u32)(n)<<24|o[z],o[z]=(u32)(pk-pkt),pk+=(n)+1)
#define CLUT(n) (((480+((n)>>4))<<6|(20+((n)&15)))<<16)
#define FONT CLUT(24)
#define TP(abr) ((10|(abr)<<5)<<16)

#define WD (320<<wide)
#define CELL(n) (((n)&1)<<7|((n)>>1&1)<<15)
#define TQ(n,abr) (((n)<12?13+((n)>>2):26+((n)-12>>2))|(abr)<<5)<<16
#define CS 127
#define SKYCLUT ((482<<6|20)<<16)
#define FCLUT (((483<<6)|20)<<16)
static void box(int z,int x,int y,int w,int h,u32 c) { x<<=wide; w<<=wide; u32* p=pk; p[1]=c; p[2]=y<<16|(x&0xFFFF); p[3]=h<<16|w; LINK(z,3); }
static void mode(int z,u32 tp) { pk[1]=0xE1000400|tp; LINK(z,1); }
static char* num(char* e,int v,int point) { *--e=0; int k=0; do { *--e='0'+v%10; v/=10; if (++k==point) *--e='.'; } while (v||k<=point); return e; }
static void gt4(int z,u32 a,u32 b,u32 c,u32 d,u32 ca,u32 cb,u32 cc,u32 cd,u32 uv,int s,u32 cl,u32 tp) { u32* p=pk; p[1]=0x3C000000|ca; p[2]=a; p[3]=uv|cl; p[4]=cb; p[5]=b; p[6]=(uv+s)|tp; p[7]=cc; p[8]=c; p[9]=uv+(s<<8); p[10]=cd; p[11]=d; p[12]=uv+s+(s<<8); LINK(z,12); }
static void ft4(int z,u32 a,u32 b,u32 c,u32 d,u32 col,u32 uv,int s,u32 cl,u32 tp) { u32* p=pk; p[1]=0x2C000000|col; p[2]=a; p[3]=uv|cl; p[4]=b; p[5]=(uv+s)|tp; p[6]=c; p[7]=uv+(s<<8); p[8]=d; p[9]=uv+s+(s<<8); LINK(z,9); }
static void g4(int z,u32 a,u32 b,u32 c,u32 d,u32 ca,u32 cb,u32 cc,u32 cd) { u32* p=pk; p[1]=0x38000000|ca; p[2]=a; p[3]=cb; p[4]=b; p[5]=cc; p[6]=c; p[7]=cd; p[8]=d; LINK(z,8); }
static inline s32 side(u32 a,u32 b,u32 c) { MT(12,a); MT(13,b); MT(14,c); GO(0x1400006); return MF(24); }
#define XY(x,y) ((u32)(y)<<16|((x)&0xFFFF))
/* all four on the same side outside of the picture? both halves of a place at once; one line more at the bottom doesn't hurt */
static inline int out4(u32 a,u32 b,u32 c,u32 d) { const u32 K=240u<<16|(WD-1); return ((a&b&c&d)|((K-a)&(K-b)&(K-c)&(K-d)))&0x80008000; }
static inline int depth(int z) { z=FAR+(z>>3); return z>OTN-4?OTN-4:z; }
/* a picture that always faces the eye; k: 0x2E.. see-through */
static void sprite(s32 x,s32 y,s32 z,int size,int cell,u32 col,int abr) { x-=cx; y-=cy; z-=cz; if (x>16000||x<-16000||z>16000||z<-16000) return; MT(0,(x&0xFFFF)|y<<16); MT(1,z); GO(0x0180001); int sz=MF(19); if (sz<120) return; u32 q=MF(14); int w=size*zm/sz,W=w<<wide,px=(s16)q,py=(s32)q>>16; if (px+W<0||px-W>=WD||py+w<0||py-w>239||w<1) return; if (w>250) return; ft4(depth(sz),XY(px-W,py-w),XY(px+W,py-w),XY(px-W,py+w),XY(px+W,py+w),col|(abr<0?0:0x02000000),CELL(cell),CS,CLUT(cell),TQ(cell,abr<0?0:abr)); }

/* a thing made of points and faces, with its light already in it. r: how it stands in the world; its columns may be longer or shorter than 1 */
static u32 padmem[512];
#define PAD ((char*)padmem)
#define sxy ((u32*)PAD)
#define szz ((u32*)(PAD+512)) /* same step as sxy, so one address serves both */
static void eye(void) { setrot(&cam); settr(&cam); }
static int big=4096; static void size(M* m,int x,int y,int z) { for (int i=0;i<9;i+=3) { m->m[i]=m->m[i]*x>>12; m->m[i+1]=m->m[i+1]*y>>12; m->m[i+2]=m->m[i+2]*z>>12; } big=x>y?x:y; if (z>big) big=z; }
static void place(M* m,s32 x,s32 y,s32 z) { m->t[0]=x; m->t[1]=y; m->t[2]=z; }
/* the faces of one part. in: all of it is in the picture, so nothing has to be cut; near_: some of it may be too close */
#define IDX u32 q=f[0]; int A=q&255,B=q>>8&255,C=q>>16&255,D=q>>24; u32 a=sxy[A],b=sxy[B],c=sxy[C]; if (side(a,b,c)<=0) continue
#define SKIP(d) if (!in) { if (out4(a,b,c,d)) continue; if (near_&&(szz[A]<110||szz[B]<110||szz[C]<110)) continue; }
#define DEPTH(sum) (in?FAR+((sum)>>5):depth((sum)>>2))
#define FAST(z,n) (P[0]=(u32)(n)<<24|O[z],O[z]=(u32)(P-pkt),P+=(n)+1)
static inline __attribute__((always_inline)) void faces(const Part* m,const int in,const int near_) { const u32 *f=m->f,*fe; u32 *e,*P=pk,*const O=o;
	for (fe=f+m->g4*5;f<fe;f+=5) { IDX; u32 dd=sxy[D]; SKIP(dd); if (!in&&near_&&szz[D]<110) continue; e=P; e[1]=0x38000000|f[1]; e[2]=a; e[3]=f[2]; e[4]=b; e[5]=f[3]; e[6]=c; e[7]=f[4]; e[8]=dd; int o_=DEPTH(szz[A]+szz[B]+szz[C]+szz[D]); FAST(o_,8); }
	for (fe=f+m->g3*4;f<fe;f+=4) { IDX; (void)D; SKIP(c); e=P; e[1]=0x30000000|f[1]; e[2]=a; e[3]=f[2]; e[4]=b; e[5]=f[3]; e[6]=c; int o_=DEPTH(szz[A]+szz[B]+2*szz[C]); FAST(o_,6); }
	for (fe=f+m->t4*8;f<fe;f+=8) { IDX; u32 dd=sxy[D]; SKIP(dd); if (!in&&near_&&szz[D]<110) continue; e=P; u32 u=f[7]; e[1]=0x3C000000|f[1]; e[2]=a; e[3]=f[5]; e[4]=f[2]; e[5]=b; e[6]=f[6]; e[7]=f[3]; e[8]=c; e[9]=u; e[10]=f[4]; e[11]=dd; e[12]=u>>16; int o_=DEPTH(szz[A]+szz[B]+szz[C]+szz[D]); FAST(o_,12); }
	for (fe=f+m->t3*7;f<fe;f+=7) { IDX; (void)D; SKIP(c); e=P; e[1]=0x34000000|f[1]; e[2]=a; e[3]=f[4]; e[4]=f[2]; e[5]=b; e[6]=f[5]; e[7]=f[3]; e[8]=c; e[9]=f[6]; int o_=DEPTH(szz[A]+szz[B]+2*szz[C]); FAST(o_,9); } 
	for (fe=f+m->f4*2;f<fe;f+=2) { IDX; u32 dd=sxy[D]; SKIP(dd); if (!in&&near_&&szz[D]<110) continue; e=P; e[1]=0x28000000|f[1]; e[2]=a; e[3]=b; e[4]=c; e[5]=dd; int o_=DEPTH(szz[A]+szz[B]+szz[C]+szz[D]); FAST(o_,5); }
	for (fe=f+m->f3*2;f<fe;f+=2) { IDX; (void)D; SKIP(c); e=P; e[1]=0x20000000|f[1]; e[2]=a; e[3]=b; e[4]=c; int o_=DEPTH(szz[A]+szz[B]+2*szz[C]); FAST(o_,4); }
	for (fe=f+m->u4*5;f<fe;f+=5) { IDX; u32 dd=sxy[D]; SKIP(dd); if (!in&&near_&&szz[D]<110) continue; e=P; u32 u=f[4]; e[1]=0x2C000000|f[1]; e[2]=a; e[3]=f[2]; e[4]=b; e[5]=f[3]; e[6]=c; e[7]=u; e[8]=dd; e[9]=u>>16; int o_=DEPTH(szz[A]+szz[B]+szz[C]+szz[D]); FAST(o_,9); }
	for (fe=f+m->u3*5;f<fe;f+=5) { IDX; (void)D; SKIP(c); e=P; e[1]=0x24000000|f[1]; e[2]=a; e[3]=f[2]; e[4]=b; e[5]=f[3]; e[6]=c; e[7]=f[4]; int o_=DEPTH(szz[A]+szz[B]+2*szz[C]); FAST(o_,7); }
	pk=P; }
static int fine_; /* 1: the world of this scene is twice as fine */
static void thing(const Thing* t,const M* r,int k) { int sh=t->sh-fine_; M* const w=(M*)(PAD+768); /* the turning of the eye always lies in the geometry unit here */ s32 x=r->t[0]-cx,y=r->t[1]-cy,z=r->t[2]-cz; int reach=(t->reach*k>>12)<<fine_; if (x>15000||x<-15000||z>15000||z<-15000) return; MT(0,(x&0xFFFF)|y<<16); MT(1,z); GO(0x0486012); w->t[0]=MF(25); w->t[1]=MF(26); w->t[2]=MF(27); s32 d=w->t[2],qx=(w->t[0]<0?-w->t[0]:w->t[0])>>wide,qy=w->t[1]<0?-w->t[1]:w->t[1]; if (d+reach<130||d-reach>farz||qx>((d+reach)*zx>>8)+reach||qy>((d+reach)*zy>>8)+reach) return;
	s32 n=d-reach; int in=n>140&&d+reach<10900&&qx+reach<(n*zx>>8)&&qy+reach<(n*zy>>8),near_=n<140; for (int i=0;i<3;i++) { MT(0,(u16)(r->m[i]>>sh)|(u32)(r->m[3+i]>>sh)<<16); MT(1,r->m[6+i]>>sh); GO(0x0486012); s32 a=MF(9),b=MF(10),e=MF(11); w->m[i]=a; w->m[3+i]=b; w->m[6+i]=e; } setrot(w); settr(w);
	for (int k=0;k<t->n;k++) { const Part* m=&t->p[k]; const V3* p=m->v; u32* s=sxy; for (int i=m->nv;i>0;i-=3,p+=3,s+=3) { LW3(p); GO(0x0280030); SW(12,s); SW(13,s+1); SW(14,s+2); SW(17,s+128); SW(18,s+129); SW(19,s+130); }
		if (in) faces(m,1,0); else if (near_) faces(m,0,1); else faces(m,0,0); } eye(); }

/* ---- what all scenes share ---- */
static u32 ch,ck;
static int step,now,half_;
#define GOLD 0x206880
#define BONE 0x647278
#define PINKT 0x463870
#define DIMT 0x504050
#define ROSE 0x463870
#define GREY 0x605860
static void hud(void) { box(3,252,15,57,4,0x60100818); box(2,252,15,1+step*56/STEPS_,4,0x6040D0FF); mode(3,10); }
#define T(i)
#include "draw.h"
#include "scenes.h"
#include "run.h"
