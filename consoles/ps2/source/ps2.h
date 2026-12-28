/* ps2.h : the PlayStation 2's way to do what base.h and the Dreamcast's chips do, under the same names, so that scenes.h needs no change.
   The processor turns and lights every point, as the Dreamcast's does; the Graphics Synthesizer draws the triangles with their depth, so pictures on them lie right.
   One picture is kept as a list and drawn in this order: solid things that take shadows, the shadows, the other solid things, then the see-through things from far to near (the Dreamcast's chip sorts those itself).
   The chip's memory is 4 MB: two pictures of 512 by 448, the depths, a picture in which the shadow solids are counted, and four places for surface pictures, filled as they are needed. */
#include <tamtypes.h>
#include <kernel.h>
#include <sifrpc.h>
#include <loadfile.h>
#include <iopheap.h>
#include <sbv_patches.h>
#include <graph.h>
#include <string.h>
#include <stdlib.h>
#include <malloc.h>
#include <stdio.h>
#include <math.h>
typedef volatile unsigned int vu32_; typedef unsigned char u8_; typedef signed short s16_;
#include "font.h"
#define APART __attribute__((noinline))
#define REG(a) (*(volatile u32*)(a))
#define REG64(a) (*(volatile u64*)(a))

static float fsin(float x) { /* period 1 */
	x-=(int)x; if (x<0) x+=1; float s=1; if (x>=.5f) { x-=.5f; s=-1; } if (x>.25f) x=.5f-x; x*=6.2831853f; float y=x*x;
	return s*x*(1-y*(1/6.f-y*(1/120.f-y/5040.f))); }
static float fcos(float x) { return fsin(x+.25f); }
static float fabsf_(float x) { return x<0?-x:x; }
static float fsqrt_(float x) { if (x<=0) return 0; float r; __asm__("sqrt.s %0,%1":"=f"(r):"f"(x)); return r; }
static u32 rs=1; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>8; }
static float rn(void) { return (rnd()&0xffff)*(1/65536.f); }
typedef union { u32 u; float f; } U;
static inline float unhi(u32 uv) { U a; a.u=uv&0xffff0000; return a.f; }
static inline float unlo(u32 uv) { U a; a.u=uv<<16; return a.f; }
static void flush(void* p,u32 n) { FlushCache(0); }

/* ---- textures: all calculated at the start. A "place" is a number times 0x8000, as the Dreamcast's addresses are places ---- */
#define TX(i) ((u32)(i)*0x8000u)
#define TX_SKY(i) TX(i)
#define TX_WALL   TX(4)
#define TX_SKIN(i) TX(8+(i))
#define TX_AMP    TX(16)
#define TX_TONGUE TX(17)
#define TX_FLOOR  TX(18)
#define TX_MAP    TX(19)
#define TX_GLOW   TX(20)
#define TX_FONT   TX(21)
#define TX_FIRE   TX(22)   /* two of 64x128 */
#define TX_LIVE(i) TX(24+(i))
#define TX_SMOKE  TX(28)
#define TX_LID    TX(29)
#define TX_LITTLE TX(30)
#define NTEX 31
#define T565(a) (0x10000u|((a)/0x8000u))
#define T4444(a) (0x20000u|((a)/0x8000u))
typedef struct { int w,h,alpha,slot; u16* px; void* native; } Tex; static Tex tex[NTEX];
static void tex_new(int i,int w,int h,int alpha) { Tex* t=tex+i; t->w=w; t->h=h; t->alpha=alpha; t->slot=-1; t->px=calloc(w*h,2); t->native=memalign(64,w*h*(alpha?4:2)); memset(t->native,0,w*h*(alpha?4:2)); }
static void textures_new(void) { for (int i=0;i<4;i++) tex_new(i,256,256,0); tex_new(4,256,256,0); for (int i=8;i<20;i++) tex_new(i,256,256,0); tex_new(20,128,128,1); tex_new(21,128,128,1); tex_new(22,64,128,1); tex_new(23,64,128,1); for (int i=24;i<28;i++) tex_new(i,256,256,0); tex_new(28,128,128,1); tex_new(29,128,128,1); tex_new(30,128,128,1); }
static u16* pixels(u32 place) { return tex[place/0x8000u].px; }
static void put16(u32 place,int x,int y,u32 c) { Tex* t=tex+place/0x8000u; t->px[y*t->w+x]=c; }
#define NSLOT 4
static int slot_of[NSLOT]={-1,-1,-1,-1}; static u32 used_[NSLOT],use_count;
/* into the order the graphics chip reads: red lowest; a picture changed is sent to the chip's memory again when it is next used */
static void changed(u32 place,int y0,int rows) { Tex* t=tex+place/0x8000u; const u16* s=t->px+y0*t->w; int n=rows*t->w;
	if (!t->alpha) { u16* d=(u16*)t->native+y0*t->w; for (int i=0;i<n;i++) { u32 c=s[i]; d[i]=0x8000|(c>>11)|((c>>6&31)<<5)|((c&31)<<10); } }
	else { u32* d=(u32*)t->native+y0*t->w; for (int i=0;i<n;i++) { u32 c=s[i]; d[i]=(c>>8&15)*17|((c>>4&15)*17)<<8|((c&15)*17)<<16|((((c>>12)*17+1)>>1)<<24); } }
	if (t->slot>=0) { slot_of[t->slot]=-1; t->slot=-1; } }
static u16 tw[256]; static float hash(int x,int y) { u32 h=x*374761393u+y*668265263u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffff)*(1/65536.f); }
static float noise(float x,float y,int m) { int i=(int)x,j=(int)y; float a=x-i,b=y-j; a=a*a*(3-2*a); b=b*b*(3-2*b);
	#define H(p,q) hash((p)&(m-1),(q)&(m-1))
	return (H(i,j)*(1-a)+H(i+1,j)*a)*(1-b)+(H(i,j+1)*(1-a)+H(i+1,j+1)*a)*b; }
#undef H
static u32 c565(float r,float g,float b) { int R=r*31,G=g*63,B=b*31; if (R>31)R=31; if (G>63)G=63; if (B>31)B=31; if(R<0)R=0; if(G<0)G=0; if(B<0)B=0; return (R<<11)|(G<<5)|B; }

typedef struct { float x,y,z,u,v; u32 c; } Point;
typedef struct { u32 tex; u8 blend,write,clamp,fog,shadowed,glass,bad; u16 n; u32 gs; u32 first; float far_; } Strip;
#define MAXPOINT 200000
#define MAXSTRIP 40000
#define MAXSHADOW (160*36)
enum { BL_NONE,BL_ALPHA,BL_ADD };
enum { OPAQUE=0, SEETHROUGH=2, CUTOUT=4 };
static Point point[MAXPOINT]; static u32 npoint; static Strip strip_[MAXSTRIP]; static u32 nstrip; static Strip now; static u32 first_; static float fog_from,fog_to; static u32 fog_rgb;
static float sh_[MAXSHADOW][3]; static int nsh;
static u32 npoly,npts;
static float fog_k;
static void state(u32 t,int blend,int write,int clamp,int fog,int shadowed,int glass_) { now.tex=t; now.blend=blend; now.write=write; now.clamp=clamp; now.fog=fog; now.shadowed=shadowed; now.glass=glass_; if (fog) fog_k=fog_to>fog_from?255/(fog_to-fog_from):0; }
static void hdr(int list,int src,int dst,int depth,int write,u32 tcw,int us,int vs,int cull) { state(tcw,list==OPAQUE?BL_NONE:dst==1?BL_ADD:BL_ALPHA,write,!!(us&(3<<12)),0,0,list!=OPAQUE); }
/* a point as the Dreamcast gives it: place on a screen of 640 by 480 and 1/depth.
   It is written at once the way the graphics chip reads it, three 16-byte pieces a point, each strip behind its own heading; the chip's transfer unit takes it from there, so no point is handled twice.
   A strip with a point behind the eye or far outside the screen is marked and cut into triangles later. */
#define W 512
#define H 448
#define MAXGS (4<<20)
static u64 gbuf[MAXGS/8] __attribute__((aligned(64))); static u32 ng_;   /* counted in 64-bit words */
#define X0_ -600.f
#define X1_ 1240.f
#define Y0_ -500.f
#define Y1_ 980.f
static inline void gsv(u64* o,float x,float y,float iz,float u,float v,u32 cr,u32 cg,u32 cb,u32 ca,int fog) { union { float f[2]; u64 d; } st; union { float f; u32 u; } qq; st.f[0]=u*iz; st.f[1]=v*iz; qq.f=iz;
	o[0]=st.d; o[1]=qq.u; o[2]=(u64)cr|(u64)cg<<32; o[3]=(u64)cb|(u64)ca<<32;
	float z=iz*3200000.f; if (z>16777215.f) z=16777215.f;
	u32 X=(int)((2048-W/2)*16+x*(16*W/640.f)),Y=(int)((2048-H/2)*16+y*(16*H/480.f));
	o[4]=(u64)X|(u64)Y<<32; o[5]=(u64)((u32)(int)z<<4)|(u64)(u32)(fog<<4)<<32; }
static inline int haze_at(float iz) { float k=(fog_to-1/iz)*fog_k; return k<0?0:k>255?255:(int)k; }
static float zsum_;
static inline void vert(float x,float y,float iz,float u,float v,u32 c,int end) { if (npoint<MAXPOINT&&ng_+16<MAXGS/8) { if (npoint==first_) { now.gs=ng_; now.bad=0; ng_+=2; zsum_=0; } zsum_+=iz;
		Point* p=point+npoint++; p->x=x; p->y=y; p->z=iz; p->u=u; p->v=v; p->c=c<<8|c>>24;
		if (!(iz>0&&x>=X0_&&x<=X1_&&y>=Y0_&&y<=Y1_)) now.bad=1;
		else { u32 r_=c>>16&255,g_=c>>8&255,b_=c&255; if (now.tex) { r_=(r_+1)>>1; g_=(g_+1)>>1; b_=(b_+1)>>1; }
			gsv(gbuf+ng_,x,y,iz,u,v,r_,g_,b_,((c>>24)+1)>>1,now.fog?haze_at(iz):255); }
		ng_+=6; }
	if (end) { u32 n=npoint-first_; if (n>2&&nstrip<MAXSTRIP) { Strip* s=strip_+nstrip++; *s=now; s->first=first_; s->n=n; s->far_=zsum_/n;
				u32 prim=4|1<<3|(now.tex?1<<4:0)|(now.fog?1<<5:0)|(now.blend!=BL_NONE?1<<6:0); gbuf[now.gs]=(u64)n|1ull<<15|1ull<<46|(u64)prim<<47|3ull<<60; gbuf[now.gs+1]=0x412; }
			else if (n) { npoint=first_; ng_=now.gs; } first_=npoint; } }
static void vtx(float x,float y,float z,float u,float v,u32 c,int end) { vert(x,y,z,u,v,c,end); }
static void quad(float x,float y,float w,float h,float z,float u0,float v0,float u1,float v1,u32 a,u32 b) {
	vtx(x,y+h,z,u0,v1,b,0); vtx(x,y,z,u0,v0,a,0); vtx(x+w,y+h,z,u1,v1,b,0); vtx(x+w,y,z,u1,v0,a,1); npoly+=2; }
static void shadow_point(float x,float y,float iz) { if (nsh<MAXSHADOW) { sh_[nsh][0]=x; sh_[nsh][1]=y; sh_[nsh][2]=iz; nsh++; } }
static void new_picture(void) { npoint=nstrip=first_=ng_=0; nsh=0; }

/* ---- the screen ---- */
#define FBPAGE(n) ((n)*112)
#define ZPAGE 224
#define SHPAGE 336
#define TEXPAGE 448
#define NEAR_ .2f
#define FAR_ 6000.f
/* At every picture change one setting of the graphics chip is written again, to nothing new. The emulator Play! hands out a picture only when the chip has been written to since the last
   picture change: without this a game that draws 30 a second would run at twice the right speed on a screen, and its sound and time with it */
static u64 poke_[4] __attribute__((aligned(16)))={1|1ull<<15|1ull<<60,0xE,0,0x49};
static volatile int shown_; static volatile u32 ticks; static int onvb(int c) { ticks++; if (shown_&&!(REG(0x1000A000)&0x100)) { REG(0x1000A010)=(u32)poke_&0x1FFFFFFF; REG(0x1000A020)=2; REG(0x1000A000)=0x101; } ExitHandler(); return 0; }
static void wait_vsync(void) { u32 v=ticks; while (ticks==v); }
/* what goes to the chip: stretches of memory, sent one after the other by the transfer unit */
#define ROOM (4<<20)
static u32 packet[ROOM/4] __attribute__((aligned(64)));
#define MAXCHAIN 65536
static u64 chain_[MAXCHAIN*2] __attribute__((aligned(64))); static int nchain,side; static u32 end_at;
static u64* out; static u64* from_; static u64* tag_; static int nvert;
/* q pieces of 16 bytes from "at" come next; one entry takes 65535 at most */
static void seg(const void* at,u32 q) { u32 a=(u32)at&0x1FFFFFFF;
	while (q) { u32 n=q>0xFFF0?0xFFF0:q;
		if (nchain&&end_at==a&&(chain_[nchain*2-2]&0xffff)+n<=0xFFF0) chain_[nchain*2-2]+=n;
		else if (nchain<MAXCHAIN) { chain_[nchain*2]=(u64)n|3ull<<28|(u64)a<<32; chain_[nchain*2+1]=0; nchain++; }
		a+=n*16; end_at=a; q-=n; } }
static void cut(void) { if (out>from_) seg(from_,(out-from_)/2); from_=out; }
static inline void q2(u64 lo,u64 hi) { out[0]=lo; out[1]=hi; out+=2; }
static u64* ad_; static void aopen(void) { ad_=out; out+=2; }
static inline void r(int reg,u64 v) { q2(v,reg); }
static void aclose(void) { ad_[0]=(u64)((out-ad_)/2-1)|1ull<<15|1ull<<60; ad_[1]=0xE; }
enum { rPRIM=0,rTEX0=6,rCLAMP=8,rTEX1=0x14,rXYOFF=0x18,rCONT=0x1A,rTEXA=0x3B,rFOGCOL=0x3D,rTFLUSH=0x3F,rSCI=0x40,rALPHA=0x42,rDTHE=0x45,rCOLCLAMP=0x46,rTEST=0x47,rPABE=0x49,rFBA=0x4A,rFRAME=0x4C,rZBUF=0x4E,rBLT=0x50,rTPOS=0x51,rTREG=0x52,rTDIR=0x53,rFINISH=0x61 };
#define ALPHA_(a,b,c,d,fix) ((u64)(a)|(u64)(b)<<2|(u64)(c)<<4|(u64)(d)<<6|(u64)(fix)<<32)
#define TEST_(zt) (1ull<<16|(u64)(zt)<<17)   /* zt 1 always, 2 nearer or as near */
#define ZBUF_(mask) ((u64)ZPAGE|1ull<<24|(u64)(mask)<<32)
#define FRAME_(page) ((u64)(page)|(u64)(W/64)<<16)
/* triangles */
static void topen_(void) { tag_=out; out+=2; nvert=0; }
static u32 prim_;
static void tclose_(void) { if (!nvert) { out=tag_; return; } tag_[0]=(u64)(nvert/3*3)|1ull<<15|1ull<<46|(u64)prim_<<47|3ull<<60; tag_[1]=0x412; }
typedef struct { float x,y,iz,u,v,c[4]; } V;
static int fog_on,tex_on;
static inline void emit(const V* p) { gsv(out,p->x,p->y,p->iz,p->u,p->v,(u32)p->c[0],(u32)p->c[1],(u32)p->c[2],(u32)p->c[3],fog_on?haze_at(p->iz):255); out+=6; nvert++; }
/* a triangle cut at the edges of a wide border round the screen: the chip cannot take points far outside. Weights are even in 1/depth, as a real cut would be */
static inline V mix(const V* a,const V* b,float t) { V r; r.x=a->x+(b->x-a->x)*t; r.y=a->y+(b->y-a->y)*t; r.iz=a->iz+(b->iz-a->iz)*t; float wa=(1-t)*a->iz,wb=t*b->iz,k=1/(wa+wb); r.u=(a->u*wa+b->u*wb)*k; r.v=(a->v*wa+b->v*wb)*k; for (int i=0;i<4;i++) r.c[i]=a->c[i]+(b->c[i]-a->c[i])*t; return r; }
static int room_left(void) { return (u8*)out<(u8*)packet+ROOM-0x40000; }
static void tri_(const V* a,const V* b,const V* c) {
	if (!(a->iz>0&&b->iz>0&&c->iz>0)) return;
	if ((a->x<0&&b->x<0&&c->x<0)||(a->x>640&&b->x>640&&c->x>640)||(a->y<0&&b->y<0&&c->y<0)||(a->y>480&&b->y>480&&c->y>480)) return;
	if (!room_left()) return;
	#define IN_(p) ((p)->x>=X0_&&(p)->x<=X1_&&(p)->y>=Y0_&&(p)->y<=Y1_)
	if (IN_(a)&&IN_(b)&&IN_(c)) { emit(a); emit(b); emit(c); return; }
	static V A[12],B[12]; V* in=A; V* o=B; int n=3; A[0]=*a; A[1]=*b; A[2]=*c;
	for (int e=0;e<4&&n;e++) { int m=0; for (int i=0;i<n;i++) { const V* p=in+i; const V* q=in+(i+1)%n; float dp=e==0?p->x-X0_:e==1?X1_-p->x:e==2?p->y-Y0_:Y1_-p->y,dq=e==0?q->x-X0_:e==1?X1_-q->x:e==2?q->y-Y0_:Y1_-q->y; if (dp>=0) o[m++]=*p; if ((dp>=0)!=(dq>=0)) o[m++]=mix(p,q,dp/(dp-dq)); } V* t=in; in=o; o=t; n=m; }
	for (int i=2;i<n;i++) { emit(in); emit(in+i-1); emit(in+i); } }
/* ---- surface pictures in the chip's memory ---- */
static void upload(int page,const Tex* t) { int bytes=t->w*t->h*(t->alpha?4:2),q=bytes/16;
	aopen(); r(rBLT,(u64)(page*32)<<32|(u64)(t->w/64)<<48|(u64)(t->alpha?0:2)<<56); r(rTPOS,0); r(rTREG,(u64)t->w|(u64)t->h<<32); r(rTDIR,0); aclose();
	q2((u64)q|1ull<<15|2ull<<58,0); cut(); seg(t->native,q); aopen(); r(rTFLUSH,0); aclose(); }
static int lg(int v) { int n=0; while ((1<<n)<v) n++; return n; }
static u64 use_tex(int i) { Tex* t=tex+i; if (t->slot<0) { int best=0; for (int s=1;s<NSLOT;s++) if (slot_of[s]<0||used_[s]<used_[best]) best=s; if (slot_of[0]<0) best=0; if (slot_of[best]>=0) tex[slot_of[best]].slot=-1; slot_of[best]=i; t->slot=best; upload(TEXPAGE+best*16,t); } used_[t->slot]=++use_count;
	return (u64)((TEXPAGE+t->slot*16)*32)|(u64)(t->w/64)<<14|(u64)(t->alpha?0:2)<<20|(u64)lg(t->w)<<26|(u64)lg(t->h)<<30|1ull<<34; }
/* ---- drawing the list ---- */
static int l_tex,l_blend,l_write,l_fog; static void forget(void) { l_tex=l_blend=l_write=l_fog=-1; }
static void apply(const Strip* s) { int t=s->tex?(int)((s->tex&0xffff)*2+s->clamp):0,w=!s->glass&&s->write;
	tex_on=!!s->tex; fog_on=s->fog;
	if (t==l_tex&&s->blend==l_blend&&w==l_write&&s->fog==l_fog) return;
	u64 t0=0; if (s->tex) t0=use_tex(s->tex&0xffff);
	aopen(); if (s->tex) { r(rTEX0,t0); r(rCLAMP,s->clamp?5:0); } r(rALPHA,s->blend==BL_ADD?ALPHA_(0,2,0,1,0):ALPHA_(0,1,0,1,0)); r(rZBUF,ZBUF_(!w)); r(rTEST,TEST_(2));
	if (s->fog) r(rFOGCOL,(fog_rgb>>16&255)|(fog_rgb&0xff00)|(fog_rgb&255)<<16); aclose();
	l_tex=t; l_blend=s->blend; l_write=w; l_fog=s->fog; }
static inline void take(V* v,const Point* p) { u32 c=p->c; int r_=c>>24,g_=c>>16&255,b_=c>>8&255,a_=c&255; v->x=p->x; v->y=p->y; v->iz=p->z; v->u=p->u; v->v=p->v;
	if (tex_on) { v->c[0]=(r_+1)>>1; v->c[1]=(g_+1)>>1; v->c[2]=(b_+1)>>1; } else { v->c[0]=r_; v->c[1]=g_; v->c[2]=b_; } v->c[3]=(a_+1)>>1; }
static void one(const Strip* s) { apply(s);
	if (!s->bad) { cut(); seg(gbuf+s->gs,s->n*3+1); return; }
	prim_=3|1<<3|(tex_on?1<<4:0)|(fog_on?1<<5:0)|(s->blend!=BL_NONE?1<<6:0); topen_(); const Point* p=point+s->first; V v[3]; take(v,p); take(v+1,p+1); for (int i=2;i<s->n;i++) { take(v+i%3,p+i); tri_(v+(i-2)%3,v+(i-1)%3,v+i%3); } tclose_(); }
/* shadows, as the Dreamcast makes them with closed solids: every face that looks to the eye and is nearer than what is there counts one up, every face that looks away counts one down;
   where the count is not nothing the place is inside a solid, and it is darkened to 135/255 */
static void plain_(u32 prim) { prim_=prim; tex_on=0; fog_on=0; topen_(); }
static void shadow_pass(void) { forget();
	aopen(); r(rFRAME,FRAME_(SHPAGE)); r(rZBUF,ZBUF_(1)); r(rTEST,TEST_(1)); aclose(); plain_(3); { V v[3]; memset(v,0,sizeof v); for (int i=0;i<3;i++) v[i].iz=1; v[0].x=-20; v[0].y=-20; v[1].x=1340; v[1].y=-20; v[2].x=-20; v[2].y=1000; tri_(v,v+1,v+2); } tclose_();
	for (int pass=0;pass<2;pass++) { aopen(); r(rTEST,TEST_(2)); r(rALPHA,pass?ALPHA_(2,0,2,1,128):ALPHA_(0,2,2,1,128)); aclose(); plain_(3|1<<6);
		for (int i=0;i+2<nsh;i+=3) { const float* q0=sh_[i]; const float* q1=sh_[i+1]; const float* q2_=sh_[i+2];
			float a=(q1[0]-q0[0])*(q2_[1]-q0[1])-(q2_[0]-q0[0])*(q1[1]-q0[1]); if ((a>0)!=(pass==0)) continue; if (nvert>30000) { tclose_(); plain_(3|1<<6); }
			if (!(q0[2]>0&&q1[2]>0&&q2_[2]>0)) continue;
			#define OK_(q) ((q)[0]>=X0_&&(q)[0]<=X1_&&(q)[1]>=Y0_&&(q)[1]<=Y1_)
			if (OK_(q0)&&OK_(q1)&&OK_(q2_)&&room_left()) { gsv(out,q0[0],q0[1],q0[2],0,0,8,0,0,128,255); gsv(out+6,q1[0],q1[1],q1[2],0,0,8,0,0,128,255); gsv(out+12,q2_[0],q2_[1],q2_[2],0,0,8,0,0,128,255); out+=18; nvert+=3; continue; }
			V v[3]; for (int k=0;k<3;k++) { memset(v+k,0,sizeof *v); v[k].x=sh_[i+k][0]; v[k].y=sh_[i+k][1]; v[k].iz=sh_[i+k][2]; v[k].c[0]=8; v[k].c[3]=128; } tri_(v,v+1,v+2); }
		tclose_(); }
	/* the counted picture read as one whose black is nothing: a sprite over the whole screen */
	aopen(); r(rTFLUSH,0); r(rFRAME,FRAME_(FBPAGE(side))); r(rTEST,TEST_(1)); r(rTEXA,60ull|1ull<<15|60ull<<32); r(rTEX0,(u64)(SHPAGE*32)|(u64)(W/64)<<14|1ull<<20|9ull<<26|9ull<<30|1ull<<34); r(rCLAMP,5); r(rALPHA,ALPHA_(2,1,0,1,0)); aclose();
	plain_(3|1<<4|1<<6); tex_on=1; { V v[4]; memset(v,0,sizeof v); for (int i=0;i<4;i++) { v[i].iz=1; v[i].x=(i&1)*640; v[i].y=(i>>1)*480; v[i].u=(i&1)*(W/512.f); v[i].v=(i>>1)*(H/512.f); v[i].c[0]=v[i].c[1]=v[i].c[2]=128; v[i].c[3]=128; } emit(v); emit(v+1); emit(v+2); emit(v+1); emit(v+3); emit(v+2); } tclose_();
	aopen(); r(rTEXA,0x80ull<<32); aclose(); forget(); }
static u32 order[MAXSTRIP];
/* solid things may be drawn in any order: by surface picture, so that each goes to the chip's memory only once */
/* one pass to count the strips of every surface picture, one to lay them in order */
static void solids(int shadowed) { static u32 o[MAXSTRIP]; u32 count[NTEX*2+2]; memset(count,0,sizeof count);
	#define KEY_(s) ((s)->tex?((s)->tex&0xffff)+((s)->tex>>17)*NTEX+1:0)
	for (u32 i=0;i<nstrip;i++) if (!strip_[i].glass&&!!strip_[i].shadowed==shadowed) count[KEY_(strip_+i)+1]++;
	for (int k=1;k<NTEX*2+2;k++) count[k]+=count[k-1];
	u32 n=count[NTEX*2+1]; for (u32 i=0;i<nstrip;i++) if (!strip_[i].glass&&!!strip_[i].shadowed==shadowed) o[count[KEY_(strip_+i)]++]=i;
	for (u32 i=0;i<n;i++) one(strip_+o[i]); }
static APART void far_to_near(u32* o,int n) { static u32 key[2][MAXSTRIP],idx[2][MAXSTRIP];
	for (int i=0;i<n;i++) { U a; a.f=strip_[o[i]].far_; key[0][i]=a.u>>8; idx[0][i]=o[i]; }
	int from=0; for (int sh=0;sh<24;sh+=8) { u32 c[256]; memset(c,0,sizeof c); for (int i=0;i<n;i++) c[key[from][i]>>sh&255]++; for (int k=0,t=0;k<256;k++) { int v=c[k]; c[k]=t; t+=v; }
		for (int i=0;i<n;i++) { u32 at=c[key[from][i]>>sh&255]++; key[from^1][at]=key[from][i]; idx[from^1][at]=idx[from][i]; } from^=1; }
	memcpy(o,idx[from],n*4); }
/* ---- the transfer ---- */
static int inflight;
static void send_(void) { if (!nchain) return; chain_[nchain*2-2]&=~(7ull<<28); FlushCache(0);
	for (;;) { DIntr(); if (!(REG(0x1000A000)&0x100)) break; EIntr(); } REG(0x1000A030)=(u32)chain_&0x1FFFFFFF; REG(0x1000A020)=0; REG(0x1000A000)=0x105; EIntr(); while (REG(0x1000A000)&0x100); }
/* the picture that has just been sent goes on the screen when the chip is through with it, at a picture change */
static void show_(void) { while (!(REG64(0x12001000)&2)); wait_vsync(); REG64(0x12000070)=REG64(0x12000090)=(u64)FBPAGE(side)|(u64)(W/64)<<9; }
static void start(void) { sceSifInitRpc(0); sbv_patch_enable_lmb();
	graph_set_mode(GRAPH_MODE_INTERLACED,GRAPH_MODE_NTSC,GRAPH_MODE_FIELD,GRAPH_DISABLE); graph_set_screen(0,0,W,H); graph_set_bgcolor(0,0,0); graph_set_output(1,1,1,0,1,255); graph_enable_output();
	REG(0x1000E000)=1; AddIntcHandler(INTC_VBLANK_S,onvb,0); EnableIntc(INTC_VBLANK_S); REG64(0x12001000)=2; textures_new(); }
static void draw_picture(float zoom_) { side^=1; nchain=0; out=from_=(u64*)packet; forget();
	aopen(); r(rFRAME,FRAME_(FBPAGE(side))); r(rZBUF,ZBUF_(0)); r(rXYOFF,(u64)((2048-W/2)*16)|(u64)((2048-H/2)*16)<<32); r(rSCI,(u64)(W-1)<<16|(u64)(H-1)<<48); r(rCONT,1); r(rCOLCLAMP,1); r(rDTHE,0); r(rPABE,0); r(rFBA,0); r(rTEXA,0x80ull<<32); r(rTEX1,1<<5|1<<6); r(rTEST,TEST_(1)); r(rPRIM,6); r(1,0); r(5,(u64)((2048-W/2)*16)|(u64)((2048-H/2)*16)<<16); r(5,(u64)((2048+W/2)*16)|(u64)((2048+H/2)*16)<<16); aclose();
	int ng=0; for (u32 i=0;i<nstrip;i++) if (strip_[i].glass) order[ng++]=i;
	solids(1);
	if (nsh) shadow_pass();
	solids(0);
	far_to_near(order,ng); for (int i=0;i<ng;i++) one(strip_+order[i]);
	aopen(); r(rFINISH,0); aclose(); cut();
	if (inflight) while (!(REG64(0x12001000)&2)); REG64(0x12001000)=2;
	send_(); inflight=1; shown_=1; show_(); }
