/* main.c : the Xbox's own part of the benchmark: the picture chip, the sound chip and the clock. The scenes are in ../four */
#include <hal/video.h>
#include <hal/audio.h>
#include <pbkit/pbkit.h>
#include <xboxkrnl/xboxkrnl.h>
#include <windows.h>
#include <math.h>
#include <string.h>
#include <stdlib.h>
#ifdef DBGP
#define ENDSAY do { static int n; if (n++<6) SAYN("end",vb); } while (0)
#else
#define ENDSAY
#endif
#include <xmmintrin.h>
#undef lrintf
#define lrintf(x) _mm_cvtss_si32(_mm_set_ss(x)) /* the library has none */
typedef short i16; typedef int i32; typedef unsigned char U8; typedef unsigned short U16; typedef unsigned U32;
#include "xbox.h"
#ifndef PART
#define PART -1
#endif
typedef struct { i16 p[4]; U8 n[4]; i16 t[2]; } Vert; typedef struct { Vert* v; int nv; float s,rad; } Mesh; typedef struct { float mvp[4][4],lamp[3][3],lcol[3][3],amb[3],env[2][3],solid,fog[2],eye[3]; int kind; U32 fogc; } Draw; typedef struct { float p[4],t[2]; U32 c; } Quad;
#define QCOL(d,s) d=s
#define QUADS 256
#define vb ((U32)pb_get_vbl_counter())
#define MIXALLOC(n) MmAllocateContiguousMemoryEx(n,0,0x3FFB000,0,PAGE_READWRITE)
enum { SW=P_SW,SH=P_SH }; static void sound_feed(void);
#ifdef DBGP
static void SAYN(const char*,U32);
#else
#define SAYN(a,b)
#endif
static void* be_alloc(size_t n) { void* q=MmAllocateContiguousMemoryEx(n,0,0x3FFB000,0,PAGE_READWRITE|PAGE_WRITECOMBINE); if (n>400000) SAYN("alloc",(U32)q); return q; }
#define PHYS(p) ((U32)(p)&0x03FFFFFF)
#define R1(r,v) p=pb_push1(p,r,v)
static U32 fl(float f) { union { float f; U32 u; } x; x.f=f; return x.u; }
#ifdef DBGP
static void SAYN(const char*,U32); static void be_mesh(Mesh* m) { SAYN("mesh",m->nv); SAYN("at",vb); }
#else
static void be_mesh(Mesh* m) { }
#endif

/* ---- pictures: the chip wants the points of a square of squares next to each other, and smaller versions behind it ---- */
static U32* gtex[80]; static U32* nm[32]; static U32 *flatn,*white; static U16 zig[TS]; static U32 lv[2][TS*TS];
#define TEXBYTES (TS*TS*4*4/3+16)
static void up(U32* to,const U32* d,int lit) { static U32 sw[TS*TS]; int n=TS; const U32* s=d; for (int l=0;n;l++) { for (int y=0;y<n;y++) { U32 r=(U32)zig[y]<<1; const U32* a=s+y*n; for (int x=0;x<n;x++) sw[r|zig[x]]=a[x]; } memcpy(to,sw,n*n*4); to+=n*n; int h=n/2; if (!h) break; U32* o=lv[l&1];
		for (int y=0;y<h;y++) for (int x=0;x<h;x++) { U32 a=s[y*2*n+x*2],b=s[y*2*n+x*2+1],c=s[(y*2+1)*n+x*2],e=s[(y*2+1)*n+x*2+1]; o[y*h+x]=(((a&0xFF00FF)+(b&0xFF00FF)+(c&0xFF00FF)+(e&0xFF00FF))>>2&0xFF00FF)|(((a>>8&0xFF00FF)+(b>>8&0xFF00FF)+(c>>8&0xFF00FF)+(e>>8&0xFF00FF))>>2&0xFF00FF)<<8; } s=o; n=h; } }
static void be_tex(int n,const U32* d,int t) { gtex[n]=be_alloc(TEXBYTES); up(gtex[n],d,1); } static void be_texup(int n,const U32* d) { up(gtex[n],d,1); } static void be_norm(int t,const U32* d) { nm[t]=be_alloc(TEXBYTES); up(nm[t],d,0); }
static U32* bind(U32* p,int s,U32* t) { return pb_push2(p,NV20_TCL_PRIMITIVE_3D_TX_OFFSET(s),PHYS(t),0x0A|2<<4|0x3A<<8|(U32)(__builtin_ctz(TS)+1)<<16|(U32)__builtin_ctz(TS)<<20|(U32)__builtin_ctz(TS)<<24); }

/* ---- the programs of the picture chip ---- */
static const U32 solidvp[]={
#include "solid.vp.inl"
}, flatvp[]={
#include "flat.vp.inl"
};
enum { SOLIDP,FLATP,BRIGHTP,BLURP }; static int prog=-1,cons=-1; static float vs[4],vofs[4]; static int curr,curt,curh;
static void konst(int at,const float* f,int n) { U32* p=pb_begin(); R1(NV097_SET_TRANSFORM_CONSTANT_LOAD,96+at); while (n) { int k=n>4?4:n; pb_push(p++,NV097_SET_TRANSFORM_CONSTANT,k*4); memcpy(p,f,k*16); p+=k*4; f+=k*4; n-=k; } pb_end(p); }
static void attr(int i,int type,int size,int stride,const void* d) { U32* p=pb_begin(); R1(NV097_SET_VERTEX_DATA_ARRAY_FORMAT+i*4,type|size<<4|stride<<8); R1(NV097_SET_VERTEX_DATA_ARRAY_OFFSET+i*4,PHYS(d)); pb_end(p); }
static void program(int n) { if (prog==n) return; U32* p; int f=n!=SOLIDP; if (prog<0||(prog!=SOLIDP)!=f) { p=pb_begin(); R1(NV097_SET_TRANSFORM_PROGRAM_START,f?sizeof solidvp/16:0); pb_end(p); cons=-1; } prog=n; p=pb_begin();
	if (n==SOLIDP) {
#include "solid.fp.inl"
	} else if (n==FLATP) {
#include "flat.fp.inl"
	} else if (n==BRIGHTP) {
#include "bright.fp.inl"
	} else {
#include "blur.fp.inl"
	}
	R1(NV097_SET_SHADER_STAGE_PROGRAM,n==FLATP?1:n==SOLIDP?0x21:0x8421); pb_end(p); }
static void loadvp(const U32* v,int n,int at) { U32* p=pb_begin(); R1(NV097_SET_TRANSFORM_PROGRAM_LOAD,at); pb_end(p); for (int i=0;i<n;i++) { p=pb_begin(); pb_push(p++,NV097_SET_TRANSFORM_PROGRAM,4); memcpy(p,v+i*4,16); p+=4; pb_end(p); } }
static float moves[4][4]; static void constants(void) { if (cons==(prog!=SOLIDP)) return; cons=prog!=SOLIDP; if (cons) { float c[7][4]={{vs[0],vs[1],vs[2],vs[3]},{vofs[0],vofs[1],vofs[2],vofs[3]}}; memcpy(c[2],moves,64); c[6][0]=0; c[6][1]=1; c[6][2]=c[6][3]=0; konst(0,c[0],7); }
	else { float c[4][4]={{vs[0],vs[1],vs[2],vs[3]},{vofs[0],vofs[1],vofs[2],vofs[3]},{1/4096.f,255/127.f,128/127.f,.5f},{0,1,0,0}}; konst(13,c[0],4); } }
static void be_state(int t,int mode,int holes,int test,int zw,int r) { curr=r; curt=t; U32* p=pb_begin(); p=bind(p,0,t<0?white:gtex[t]); if (r!=-2) p=bind(p,1,r>=0?nm[r]:flatn); R1(NV097_SET_BLEND_ENABLE,mode!=0); p=pb_push2(p,NV097_SET_BLEND_FUNC_SFACTOR,NV097_SET_BLEND_FUNC_SFACTOR_V_SRC_ALPHA,mode==2?NV097_SET_BLEND_FUNC_DFACTOR_V_ONE:NV097_SET_BLEND_FUNC_DFACTOR_V_ONE_MINUS_SRC_ALPHA); R1(NV097_SET_ALPHA_TEST_ENABLE,holes==1); R1(NV097_SET_DEPTH_FUNC,test?NV097_SET_DEPTH_FUNC_V_LEQUAL:NV097_SET_DEPTH_FUNC_V_ALWAYS); R1(NV097_SET_DEPTH_MASK,zw); pb_end(p); }
static void strip(int kind,int n) { U32* p=pb_begin(); R1(NV097_SET_BEGIN_END,kind); int at=0; while (n) { int k=(n+255)/256; if (k>100) k=100; pb_push(p++,0x40000000|NV097_DRAW_ARRAYS,k); for (;k--;) { int c=n>256?256:n; *p++=(U32)(c-1)<<24|at; at+=c; n-=c; } if (n) { pb_end(p); p=pb_begin(); } } R1(NV097_SET_BEGIN_END,0); pb_end(p); }
static int busy; static void be_draw(const Mesh* m,const Draw* d) { program(SOLIDP); constants(); float c[13][4]; memcpy(c,d->mvp,64); static const float side[3]={.3f,.1f,.95f}; for (int i=0;i<3;i++) { for (int k=0;k<3;k++) c[4+i][k]=d->lamp[i][k]; c[4+i][3]=side[i]; c[7][i]=d->lcol[1][i]; c[8][i]=d->lcol[2][i]; c[9][i]=d->amb[i]; c[10][i]=d->env[0][i]; c[11][i]=d->env[1][i]; } c[7][3]=c[8][3]=c[10][3]=c[11][3]=0; c[9][3]=d->kind==2; c[12][0]=d->solid; c[12][1]=d->fog[0]; c[12][2]=d->fog[1]; c[12][3]=d->kind==1; konst(0,c[0],13);
	U32* p=pb_begin(); int r=d->lcol[0][0]*255,g=d->lcol[0][1]*255,b=d->lcol[0][2]*255; r=r>255?255:r; g=g>255?255:g; b=b>255?255:b; R1(NV097_SET_COMBINER_FACTOR0,0xFF000000|r<<16|g<<8|b); R1(NV097_SET_FOG_COLOR,d->fogc|0xFF000000); pb_end(p);
	attr(0,5,3,16,m->v->p); attr(1,4,4,16,m->v->n); attr(2,5,2,16,m->v->t); strip(NV097_SET_BEGIN_END_OP_TRIANGLE_STRIP,m->nv); if (!(++busy&31)) sound_feed(); }
#define RING 24000 /* flat pictures of one picture, four points each */
static Quad* ring; static int ringn;
static void be_quads(const Quad* q,int n) { if (ringn+n>RING) { while (pb_busy()); ringn=0; } Quad* d=ring+ringn*4; ringn+=n; memcpy(d,q,n*4*sizeof(Quad)); if (prog<FLATP) program(FLATP); constants(); attr(0,2,4,28,d->p); attr(1,4,4,28,&d->c); attr(2,2,2,28,d->t); strip(NV097_SET_BEGIN_END_OP_QUADS,n*4); }
static void window(int X,int Y,int w,int h) { vs[0]=w*.5f; vs[1]=h*-.5f; vs[2]=16777215; vs[3]=0; vofs[0]=X+w*.5f; vofs[1]=Y+h*.5f; vofs[2]=vofs[3]=0; cons=-1; U32* p=pb_begin(); R1(NV097_SET_WINDOW_CLIP_HORIZONTAL,X|(X+w-1)<<16); R1(NV097_SET_WINDOW_CLIP_VERTICAL,Y|(Y+h-1)<<16); pb_end(p); }
static void be_view(float x,float y,float w,float h) { window(x*SW/P_WIDE,y*SH/448,w*SW/P_WIDE,h*SH/448); }
static void clear(int X,int Y,int w,int h,U32 c) { U32* p=pb_begin(); R1(NV097_SET_CLEAR_RECT_HORIZONTAL,X|(X+w-1)<<16); R1(NV097_SET_CLEAR_RECT_VERTICAL,Y|(Y+h-1)<<16); p=pb_push2(p,NV097_SET_ZSTENCIL_CLEAR_VALUE,0xFFFFFF00,0xFF000000|(c&255)<<16|(c&0xFF00)|(c>>16&255)); R1(NV097_CLEAR_SURFACE,0xF3); pb_end(p); }
static void be_clear(float x,float y,float w,float h,U32 c) { be_view(x,y,w,h); clear(x*SW/P_WIDE,y*SH/448,w*SW/P_WIDE,h*SH/448,c); }
/* what never changes; set again for every picture, because the text of the system's own library may change it */
static void fixed(void) { U32* p=pb_begin(); R1(NV097_SET_CONTROL0,0x00100001); R1(NV097_SET_FOG_ENABLE,1); R1(NV097_SET_FOG_MODE,NV097_SET_FOG_MODE_V_LINEAR); R1(NV097_SET_FOG_GEN_MODE,NV097_SET_FOG_GEN_MODE_V_FOG_X); p=pb_push3(p,NV097_SET_FOG_PARAMS,fl(1),fl(1),0); R1(NV097_SET_SPECULAR_ENABLE,1); R1(NV097_SET_LIGHT_CONTROL,0x20001); R1(NV097_SET_CULL_FACE_ENABLE,0); R1(NV097_SET_DEPTH_TEST_ENABLE,1); R1(NV097_SET_STENCIL_TEST_ENABLE,0); R1(NV097_SET_ALPHA_FUNC,NV097_SET_ALPHA_FUNC_V_GEQUAL); R1(NV097_SET_ALPHA_REF,0x60); R1(NV097_SET_BLEND_EQUATION,NV097_SET_BLEND_EQUATION_V_FUNC_ADD); R1(NV097_SET_WINDOW_CLIP_TYPE,0); R1(NV097_SET_CLIP_MIN,0); R1(NV097_SET_CLIP_MAX,fl(16777215)); R1(NV097_SET_COLOR_MASK,0x01010101); R1(NV097_SET_SHADER_OTHER_STAGE_INPUT,0); pb_end(p);
	p=pb_begin(); R1(NV097_SET_TRANSFORM_EXECUTION_MODE,NV097_SET_TRANSFORM_EXECUTION_MODE_MODE_PROGRAM|NV097_SET_TRANSFORM_EXECUTION_MODE_RANGE_MODE_PRIV<<2); R1(NV097_SET_TRANSFORM_PROGRAM_CXT_WRITE_EN,0); pb_push(p++,NV097_SET_VERTEX_DATA_ARRAY_FORMAT,16); for (int i=0;i<16;i++) *p++=2; pb_end(p);
	for (int s=0;s<4;s++) { p=pb_begin(); if (s<2) p=bind(p,s,s?flatn:white); R1(NV20_TCL_PRIMITIVE_3D_TX_WRAP(s),0x00010101); R1(NV20_TCL_PRIMITIVE_3D_TX_ENABLE(s),s<2?0x4003FFC0:0x0003FFC0); R1(NV20_TCL_PRIMITIVE_3D_TX_FILTER(s),0x02062000); pb_end(p); } prog=cons=-1; }
/* where the picture chip draws to. The library changes a table entry of the chip for that, which some emulators overlook; this names the place itself */
static void target(const void* at) { U32* p=pb_begin(); R1(NV097_SET_CONTEXT_DMA_COLOR,3); R1(NV097_SET_SURFACE_COLOR_OFFSET,PHYS(at)); pb_end(p); }
static void be_begin(int c) { pb_reset(); pb_target_back_buffer(); target(pb_back_buffer()); fixed(); ringn=0; be_view(0,0,P_WIDE,448); clear(0,0,SW,SH,0); sound_feed(); }
/* light runs over the edges of bright places: a small copy of what is brighter than the limit, made soft twice, on top of the picture */
static void copy(int pr,U32* from,U32* to,int w,int h,int w1,int h1,float sx,float sy,U32 col,U32 f0,U32 f1) { while (pb_busy()); target(to?(void*)to:(void*)pb_back_buffer()); U32* p; prog=-1; int four=pr!=FLATP; for (int s=0;s<4;s++) { p=pb_begin(); p=pb_push2(p,NV20_TCL_PRIMITIVE_3D_TX_OFFSET(s),PHYS(from),0x0001122A); R1(NV20_TCL_PRIMITIVE_3D_TX_NPOT_PITCH(s),pb_back_buffer_pitch()<<16); R1(NV20_TCL_PRIMITIVE_3D_TX_NPOT_SIZE(s),SW<<16|SH); R1(NV20_TCL_PRIMITIVE_3D_TX_WRAP(s),0x00030303); R1(NV20_TCL_PRIMITIVE_3D_TX_ENABLE(s),s==0||four?0x4003FFC0:0x0003FFC0); R1(NV20_TCL_PRIMITIVE_3D_TX_FILTER(s),0x02022000); pb_end(p); }
	p=pb_begin(); R1(NV097_SET_BLEND_ENABLE,!to); p=pb_push2(p,NV097_SET_BLEND_FUNC_SFACTOR,NV097_SET_BLEND_FUNC_SFACTOR_V_SRC_ALPHA,NV097_SET_BLEND_FUNC_DFACTOR_V_ONE); R1(NV097_SET_ALPHA_TEST_ENABLE,0); R1(NV097_SET_DEPTH_FUNC,NV097_SET_DEPTH_FUNC_V_ALWAYS); R1(NV097_SET_DEPTH_MASK,0); pb_end(p); program(pr); p=pb_begin(); R1(NV097_SET_COMBINER_FACTOR0,f0); R1(NV097_SET_COMBINER_FACTOR1,f1); pb_end(p);
	window(0,0,w,h); static const float at[4]={-3.3f,-1.3f,1.3f,3.3f}; for (int i=0;i<4;i++) { moves[i][0]=pr==BRIGHTP?(i&1?1.f:-1.f):at[i]*sx; moves[i][1]=pr==BRIGHTP?(i&2?1.f:-1.f):at[i]*sy; moves[i][2]=moves[i][3]=0; } if (!four) memset(moves,0,sizeof moves); Quad q[4]; for (int i=0;i<4;i++) { int r=i==1||i==2,b=i>1; q[i].p[0]=r?1:-1; q[i].p[1]=b?-1:1; q[i].p[2]=0; q[i].p[3]=1; q[i].t[0]=r?w1:0; q[i].t[1]=b?h1:0; q[i].c=col; } be_quads(q,1); }
static void be_glow(int limit,int k) {
#ifdef NOGLOW
	return;
#endif
	 enum { w=SW/4,h=SH/4 }; U32 *a=(U32*)pb_extra_buffer(0),*b=(U32*)pb_extra_buffer(1); U32 l=limit*0x10101; copy(BRIGHTP,(U32*)pb_back_buffer(),a,w,h,SW,SH,0,0,0x80808080,l,0xFF404040); for (int i=0;i<2;i++) { float s=1+i*1.5f; copy(BLURP,a,b,w,h,w,h,s,0,0x80808080,0xFF2A2A2A,0xFF565656); copy(BLURP,b,a,w,h,w,h,0,s,0x80808080,0xFF2A2A2A,0xFF565656); }
	copy(FLATP,a,0,SW,SH,w,h,0,0,0x80000000|(U32)k*3*0x10101,0,0); while (pb_busy()); memset(moves,0,sizeof moves); fixed(); be_view(0,0,P_WIDE,448); }
/* the picture is done: tell the picture chip so in the way the games do it (some emulators show a picture only then), then let the library put it on the screen */
static void be_end(void) { ENDSAY; while (pb_busy()) sound_feed(); while (pb_finished()) sound_feed(); }
static void be_rest(void) { sound_feed(); pb_wait_for_vbl(); }
static void be_idle(void) { }
static void sound_start(void);
#include "core.h"
static const U32 EXPECT=P_EXPECT;
#include "scenes.h"
#include "run.h"
#include "mixer.h"
/* ---- sound: half a second is always ready, so a slow picture never makes it stop ---- */
#define PARTS 24
static i16* parts; static int partn,sounding; static U32 played,lastciv,given;
static volatile U32* apuvoice; static U32 apulast,apuplayed,civplayed;
/* A slow emulator may draw fewer pictures a second than the sound needs: then the music is played a little slower instead of being cut to pieces */
static void stretch(i16* b,int ahead) { static i16 from[MB*2]; static int at=MB<<12; i16 last[2]; int step=ahead<=4?4096:ahead>=20?2048:4096-(ahead-4)*128; if (step==4096&&at==MB<<12) { mix_block(b); from[MB*2-2]=b[MB*2-2]; from[MB*2-1]=b[MB*2-1]; return; }
	last[0]=from[MB*2-2]; last[1]=from[MB*2-1];
	for (int i=0;i<MB;i++) { if (at>=MB<<12) { last[0]=from[MB*2-2]; last[1]=from[MB*2-1]; mix_block(from); at-=MB<<12; } int k=at>>12,f=at&4095; i16* p=k?from+k*2-2:last; i16* q=from+k*2; b[i*2]=p[0]+((q[0]-p[0])*f>>12); b[i*2+1]=p[1]+((q[1]-p[1])*f>>12); at+=step; } }
static void sound_feed(void) { if (!sounding) return; int civ=*(volatile U8*)0xFEC00114&31,at=apuvoice?(apuvoice[22]&0xFFFFFF)/MB&31:0; civplayed+=(civ-lastciv)&31; lastciv=civ; apuplayed+=(at-apulast)&31; apulast=at; played=apuplayed?apuplayed:civplayed; for (int i=0;i<4&&given-played<PARTS;i++) { int ahead=given-played,to=(int)(vb-t0)+ahead; if (mixf<to-6) mix_skip(to); i16* b=parts+partn*MB*2; stretch(b,mixf-to); XAudioProvideSamples((U8*)b,MB*4,FALSE); partn=(partn+1)%32; given++; } }
/* The sound chip plays the 32 parts in a circle. Emulators that only let the sound processor be heard get the same circle a second time as one looping voice of that
   processor; on the console itself its last stage is kept in reset, so nothing is heard twice there. */
#define APU(r) (*(volatile U32*)(0xFE800000+(r)))
#define PIO(r) APU(0x20000+(r))
static void apu_start(void) { enum { V=64 }; U32 bytes=MB*4*32,at=PHYS(parts); U32* m=MmAllocateContiguousMemoryEx(0xE000,0,0x3FFB000,0x4000,PAGE_READWRITE|PAGE_NOCACHE); if (!m) return; memset(m,0,0xE000);
	U32* pages=m+0x8000/4; for (U32 i=0;i*4096<bytes+4096;i++) { pages[i*2]=(at&~4095)+i*4096; }
	/* the first mixing stage: a program of three words that says "ready" for every part and changes nothing; it gets 8 KB through a list of two pages */
	U32 *gp=m+0xA000/4,*gl=m+0x9800/4; gp[0]=0x08F484; gp[1]=1; gp[2]=0x0C0000; for (int i=0;i<4;i++) gl[i*2]=PHYS(gp)+i*4096;
	APU(0x3FFFC)=0; APU(0x5FFFC)=0; APU(0x2000)=0; APU(0x2040)=PHYS(gl); APU(0x20D4)=3; APU(0x1100)=0; APU(0x1004)=0; APU(0x1504)=0x8000; APU(0x202C)=PHYS(m); APU(0x2030)=PHYS(pages); APU(0x2034)=PHYS(pages)+0x400;
	APU(0x2054)=APU(0x2060)=APU(0x206C)=0xFFFF;
	PIO(0x2F8)=V; PIO(0x2FC)=1; PIO(0x300)=0|1<<5|2<<10|2<<16|2<<21|2<<26; PIO(0x304)=2|2<<5|1<<16|1<<25|1<<27|1<<28|1<<30;
	PIO(0x308)=0; PIO(0x30C)=0; PIO(0x310)=0; PIO(0x314)=0; PIO(0x318)=0; PIO(0x360)=0x000F000F; PIO(0x364)=0xFFFFFFFF; PIO(0x368)=0xFFFFFFFF; PIO(0x36C)=0; PIO(0x374)=0; PIO(0x378)=0; PIO(0x37C)=0;
	PIO(0x3A0)=at&4095; PIO(0x3A4)=0; PIO(0x3D8)=0; PIO(0x3DC)=MB*32-1; PIO(0x2FC)=0;
	PIO(0x120)=1<<16|0xFFFF; PIO(0x124)=V; APU(0x3FFFC)=3; APU(0x2000)=8; apuvoice=m+V*32; }
static void sound_start(void) {
#ifdef NOSND
	return;
#endif
	parts=MmAllocateContiguousMemoryEx(MB*4*32,0,0x3FFB000,0,PAGE_READWRITE|PAGE_WRITECOMBINE); XAudioInit(16,2,NULL,NULL); lastciv=0; sounding=1; sound_feed(); XAudioPlay(); apu_start(); SAYN("voice",PHYS(apuvoice)); SAYN("parts",PHYS(parts)); }
#ifdef DBGP
static void SAYN(const char* s,U32 v) { char b[60]; int n=0; while (s[n]&&s[n]!=10) { b[n]=s[n]; n++; } b[n++]=32; for (int i=28;i>=0;i-=4) b[n++]="0123456789ABCDEF"[v>>i&15]; b[n++]=10; b[n]=0; DbgPrint(b); }
#define SAY(s,...) SAYN(s,vb)
#else
#define SAY(...)
#endif
int main(void) { XVideoSetMode(SW,SH,32,REFRESH_DEFAULT); pb_extra_buffers(2); if (pb_init()) return 1; SAY("pb\n"); pb_show_front_screen();
	for (int i=0;i<TS;i++) { int v=0; for (int b=0;b<8;b++) v|=(i>>b&1)<<(b*2); zig[i]=v; } ring=be_alloc(RING*4*sizeof(Quad)); mix_open(); SAY("mix\n");
	flatn=be_alloc(TEXBYTES); white=be_alloc(TEXBYTES); for (int i=0;i<TS*TS;i++) pic[i]=0xFFFF8080; up(flatn,pic,0); for (int i=0;i<TS*TS;i++) pic[i]=0xFFFFFFFF; up(white,pic,1);
	loadvp(solidvp,sizeof solidvp/16,0); loadvp(flatvp,sizeof flatvp/16,sizeof solidvp/16); SAY("vp\n"); { U32* p=pb_begin(); R1(NV097_SET_FLIP_READ,0); R1(NV097_SET_FLIP_WRITE,0); pb_end(p); } textures(); SAY("tex %d\n",texs); meshes(); trackmeshes(); SAY("mesh %d\n",vb); play_all(); return 0; }
