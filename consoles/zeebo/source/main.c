/* main.c : the Zeebo's own part of the benchmark: start, picture chip (OpenGL ES 1.1), sound and clock. The scenes are in scenes.h.
   The console calls us and wants to be answered soon, but the game is written as one long course of work. So it runs on a stack of its own (start.s, turn) and
   goes back to the console at every picture; a timer calls it again. */
#include <math.h>
#include <stddef.h>
#include <stdlib.h>
#include <string.h>
typedef short i16; typedef int i32; typedef unsigned char U8; typedef unsigned short U16; typedef unsigned U32;
#include "zeebo.h"
#ifndef PART
#define PART -1
#endif

/* ---- the console: an object is a pointer to a list of functions, called by their place in the list ---- */
#define CALL(o,n,...) ((int(*)())(*(void***)(o))[n])(o,##__VA_ARGS__)
enum { CREATE=2,TIMER=11,NOTIMER=12, E_QUERY=2,E_DISPLAY=4,E_INIT=5,E_CONFIG=9,E_WINDOW=11,E_CONTEXT=16,E_CURRENT=18,E_SWAP=25, M_SET=4,M_PLAY=6,M_STOP=8, H_MALLOC=26,H_LOG=39,H_UPTIME=44 };
enum { C_DISPLAY=0x01001001,C_EGL=0x0103D8EC,C_GLES=0x0103D8DD,C_EGL11=0x0103D8EE,C_PCM=0x01005511,C_SOURCE=0x01001012, OURS=0x0109B3C5 };
static void *shell,*egl,*gles,*media; static void** help; static int display_,surface_;
int* __errno(void) { static int e; return &e; }
void* memset(void* d,int c,size_t n) { U8* p=d; while (n&&(U32)p&3) *p++=c,n--; U32 v=(c&255)*0x01010101u; U32* q=(U32*)p; for (;n>=16;n-=16,q+=4) q[0]=v,q[1]=v,q[2]=v,q[3]=v; p=(U8*)q; while (n--) *p++=c; return d; }
static void* be_alloc(size_t n) { void* p=((void*(*)(U32))help[H_MALLOC])(n); return p; }
static U32 now(void) { return ((U32(*)(void))help[H_UPTIME])(); }
static void say(const char* s) { ((void(*)(const char*,...))help[H_LOG])("%s",s); }

/* ---- the picture chip ---- */
#define FN(name,n) name=n
enum { FN(AlphaFunc,3),FN(ClearColor,4),FN(Fogf,8),FN(Fogfv,9),FN(LightModelfv,12),FN(Lightfv,14),FN(LoadMatrixf,16),FN(TexEnvf,27),FN(TexEnvfv,28),FN(BindTexture,33),FN(BlendFunc,34),FN(Clear,35),FN(ColorPointer,42),FN(DepthFunc,49),FN(DepthMask,50),FN(Disable,52),FN(DisableClientState,53),FN(DrawArrays,54),FN(DrawElements,55),FN(Enable,56),FN(EnableClientState,57),FN(GenTextures,64),FN(MatrixMode,79),FN(NormalPointer,83),FN(Scissor,95),FN(ShadeModel,96),FN(TexCoordPointer,100),FN(TexEnvx,101),FN(TexImage2D,103),FN(TexParameterx,104),FN(VertexPointer,107),FN(Viewport,108) };
#define GL(f,...) CALL(gles,f,__VA_ARGS__)
static inline U32 fb(float f) { union { float f; U32 u; } v; v.f=f; return v.u; } /* a float goes over as its 32 bits */
enum { TEX2D=0x0DE1,BLEND_=0x0BE2,DEPTH=0x0B71,ALPHA=0x0BC0,FOG=0x0B60,LIGHTING=0x0B50,LIGHT0=0x4000,NORMALIZE=0x0BA1,COLMAT=0x0B57,SCISSOR=0x0C11,MODELVIEW=0x1700,PROJECTION=0x1701,TEXTURE=0x1702,A_VERTEX=0x8074,A_NORMAL=0x8075,A_COLOR=0x8076,A_TEX=0x8078,T_BYTE=0x1400,T_UBYTE=0x1401,T_SHORT=0x1402,T_USHORT=0x1403,T_FLOAT=0x1406,ENV=0x2300 };
typedef struct { i16 p[4]; signed char n[4]; i16 t[2]; } Vert;
typedef struct { Vert* v; int nv; float s,rad; U8* c; } Mesh;
typedef struct { float mvp[4][4],lamp[3][3],lcol[3][3],amb[3],env[2][3],solid,fog[2],eye[3]; int kind; U32 fogc; } Draw;
typedef struct { float p[4],t[2]; U8 c[4]; } Quad;
#define QUADS 256
static void qcol(U8* d,U32 s) { for (int i=0;i<4;i++,s>>=8) d[i]=s; }
#define QCOL(d,s) qcol(d,s)
static U32 vb; static int texname[128]; static U16 corners[QUADS*6]; static int lit=-1; static float solid_; static void rest(void);
/* every point's brightness as a colour: once with a fixed alpha, once as alpha itself */
static void be_mesh(Mesh* m) { U8* c=m->c=be_alloc(m->nv*8+8); for (int i=0;i<m->nv;i++) { Vert* v=m->v+i; int b=(U8)v->n[3]; c[0]=c[1]=c[2]=b; c[3]=128; c[4]=c[5]=c[6]=255; c[7]=b>>1; c+=8; } }
static U32 small_[TS*TS/2];
static void upload(int id,const U32* d) { GL(BindTexture,TEX2D,id); GL(TexImage2D,TEX2D,0,0x1908,TS,TS,0,0x1908,T_UBYTE,d); int lv=1; U32* o=small_; for (int n=TS/2;n;n>>=1,lv++) { for (int y=0;y<n;y++) for (int x=0;x<n;x++) { const U32* p=d+y*2*(n*2)+x*2; U32 a=p[0],b=p[1],c=p[n*2],e=p[n*2+1]; U32 lo=((a&0xFF00FF)+(b&0xFF00FF)+(c&0xFF00FF)+(e&0xFF00FF)+0x20002)>>2&0xFF00FF,hi=((a>>8&0xFF00FF)+(b>>8&0xFF00FF)+(c>>8&0xFF00FF)+(e>>8&0xFF00FF)+0x20002)>>2&0xFF00FF; o[y*n+x]=lo|hi<<8; } GL(TexImage2D,TEX2D,lv,0x1908,n,n,0,0x1908,T_UBYTE,o); d=o; o+=n*n; } }
static void be_tex(int n,const U32* d,int t) { GL(GenTextures,1,&texname[n]); upload(texname[n],d); GL(TexParameterx,TEX2D,0x2801,0x2701); GL(TexParameterx,TEX2D,0x2800,0x2601); GL(TexParameterx,TEX2D,0x2802,0x2901); GL(TexParameterx,TEX2D,0x2803,0x2901); }
static void be_texup(int n,const U32* d) { upload(texname[n],d); }
static void be_norm(int t,const U32* d) {} static void be_glow(int limit,int k) {}
static void be_state(int t,int mode,int holes,int test,int zw,int r) { GL(t<0?Disable:Enable,TEX2D); if (t>=0) GL(BindTexture,TEX2D,texname[t]); if (mode) { GL(Enable,BLEND_); GL(BlendFunc,0x0302,mode==2?1:0x0303); } else GL(Disable,BLEND_); GL(DepthFunc,test?0x0203:0x0207); GL(DepthMask,zw==1); if (holes) { GL(Enable,ALPHA); GL(AlphaFunc,0x0204,fb(.5f)); } else GL(Disable,ALPHA); }
static void be_draw(const Mesh* m,const Draw* d); static void be_quads(const Quad* q,int n);
static void be_view(float x,float y,float w,float h) { int X=(int)x*P_SW/P_WIDE,Y=(448-(int)y-(int)h)*P_SH/448,a=(int)w*P_SW/P_WIDE,b=(int)h*P_SH/448; GL(Viewport,X,Y,a,b); GL(Scissor,X,Y,a,b); }
static void be_clear(float x,float y,float w,float h,U32 c); static void be_begin(int c) { be_view(0,0,P_WIDE,448); GL(ClearColor,0,0,0,fb(1)); GL(DepthMask,1); GL(Clear,0x4100); }
#include "core.h"
static const U32 EXPECT=P_EXPECT;
#define POINT(...) (void)0
#include "scenes.h"
static const float unit[16]={1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1};
/* the eye looks along -z for this chip. Lamps are given to it in the directions of the eye, only when something about them has changed */
static struct { float view[9],dir[9],col[9],am[3],fx,fy,n,f,g0,g1; U32 fc; } had,want_;
static void lamps_out(void) { memcpy(want_.view,view.m,36); memcpy(want_.dir,lampdir,36); memcpy(want_.col,lampcol,36); memcpy(want_.am,amb,12); want_.fx=fx; want_.fy=fy; want_.n=znear; want_.f=zfar; want_.g0=fog0; want_.g1=fog1; want_.fc=fogc; if (!memcmp(&had,&want_,sizeof had)) return; had=want_;
	float m[16]; memset(m,0,64); m[0]=fx; m[5]=fy; m[10]=-ZA; m[11]=-1; m[14]=ZB; GL(MatrixMode,PROJECTION); GL(LoadMatrixf,m); GL(MatrixMode,MODELVIEW); GL(LoadMatrixf,unit);
	for (int k=0;k<3;k++) { V3 q=mdir(&view,lampdir[k]); float p[4]={q.x,q.y,-q.z,0},c[4]={lampcol[k][0]*(1/255.f),lampcol[k][1]*(1/255.f),lampcol[k][2]*(1/255.f),1}; GL(Lightfv,LIGHT0+k,0x1203,p); GL(Lightfv,LIGHT0+k,0x1201,c); } float a[4]={amb[0]*(1/255.f),amb[1]*(1/255.f),amb[2]*(1/255.f),1}; GL(LightModelfv,0x0B53,a);
	float c[4]={(fogc&255)/255.f,(fogc>>8&255)/255.f,(fogc>>16&255)/255.f,1}; GL(Fogfv,0x0B66,c); GL(Fogf,0x0B63,fb(fog0)); GL(Fogf,0x0B64,fb(fog1)); }
static void modes(int on) { if (lit==on) return; lit=on; int f=on?Enable:Disable; GL(f,LIGHTING); GL(f,FOG); GL(on?EnableClientState:DisableClientState,A_NORMAL); if (!on) { GL(MatrixMode,PROJECTION); GL(LoadMatrixf,unit); GL(MatrixMode,MODELVIEW); GL(LoadMatrixf,unit); GL(MatrixMode,TEXTURE); GL(LoadMatrixf,unit); had.fx=0; } }
/* how solid a whole thing is: 128 is all of it, that is in the colours already */
static void solidity(float s) { if (s==solid_) return; solid_=s; if (s==128) GL(TexEnvx,ENV,0x8589,0x8577); else { float c[4]={0,0,0,s*(1/255.f)}; GL(TexEnvfv,ENV,0x2201,c); GL(TexEnvx,ENV,0x8589,0x8576); } }
static void be_draw(const Mesh* m,const Draw* d) { modes(1); lamps_out(); solidity(d->kind==2?128:d->solid*255); float a[16]; float ix=1/fx,iy=1/fy;
	for (int i=0;i<4;i++) { a[i*4]=d->mvp[0][i]*ix; a[i*4+1]=d->mvp[1][i]*iy; a[i*4+2]=-d->mvp[3][i]; a[i*4+3]=0; } a[15]=1; GL(MatrixMode,MODELVIEW); GL(LoadMatrixf,a); GL(MatrixMode,TEXTURE); memcpy(a,unit,64);
	if (d->kind==1) { for (int i=0;i<3;i++) { a[i*4]=d->env[0][i]*(1/127.f); a[i*4+1]=d->env[1][i]*(1/127.f); } a[12]=a[13]=.5f; a[8+2]=0; } else a[0]=a[5]=1/4096.f; GL(LoadMatrixf,a);
	GL(VertexPointer,3,T_SHORT,16,m->v->p); GL(NormalPointer,T_BYTE,16,m->v->n); if (d->kind==1) GL(TexCoordPointer,3,T_BYTE,16,m->v->n); else GL(TexCoordPointer,2,T_SHORT,16,m->v->t); GL(ColorPointer,4,T_UBYTE,8,m->c+(d->kind==2?4:0)); GL(DrawArrays,5,0,m->nv); }
static void be_quads(const Quad* q,int n) { modes(0); solidity(128); GL(VertexPointer,4,T_FLOAT,sizeof(Quad),q->p); GL(TexCoordPointer,2,T_FLOAT,sizeof(Quad),q->t); GL(ColorPointer,4,T_UBYTE,sizeof(Quad),q->c); GL(DrawElements,4,n*6,T_USHORT,corners); }
/* a part of the picture is emptied by a thing at the far end: some emulators clear everything, whatever part was asked for */
static void be_clear(float x,float y,float w,float h,U32 c) { be_view(x,y,w,h); be_state(-1,PLAIN,0,0,1,-2); qn=0; q4(-1,1,1,-1,1,1,0,0,0,0,0x80000000|(c>>1&0x7F7F7F)); qflush(); }
static int chip(void) { if (CALL(shell,CREATE,C_EGL,&egl)||!egl) return 1; if (CALL(egl,E_QUERY,C_GLES,&gles)||!gles) return 2; int ok=0,a,b,cf=0,n=0,cx=0; void *dp=0,*win=0; CALL(egl,E_DISPLAY,0,&display_); CALL(egl,E_INIT,display_,&a,&b,&ok);
	static const int at[]={0x3024,5,0x3023,6,0x3022,5,0x3025,16,0x3038}; CALL(egl,E_CONFIG,display_,at,&cf,1,&n,&ok); if (!n) return 3; if (CALL(shell,CREATE,C_DISPLAY,&dp)||!dp) return 4; CALL(dp,16,&win); CALL(egl,E_WINDOW,display_,cf,win,0,&surface_); CALL(egl,E_CONTEXT,display_,cf,0,0,&cx); CALL(egl,E_CURRENT,display_,surface_,surface_,cx,&ok); if (!surface_||!cx) return 5;
	GL(Enable,DEPTH); GL(Enable,SCISSOR); GL(ShadeModel,0x1D01); GL(Enable,NORMALIZE); GL(Enable,COLMAT); for (int i=0;i<3;i++) GL(Enable,LIGHT0+i); GL(Fogf,0x0B65,0x2601); GL(EnableClientState,A_VERTEX); GL(EnableClientState,A_COLOR); GL(EnableClientState,A_TEX);
	/* picture times colour times two, like the scenes want it */
	GL(TexEnvx,ENV,0x2200,0x8570); GL(TexEnvx,ENV,0x8571,0x2100); GL(TexEnvx,ENV,0x8572,0x2100); GL(TexEnvx,ENV,0x8580,0x1702); GL(TexEnvx,ENV,0x8581,0x8577); GL(TexEnvx,ENV,0x8588,0x1702); GL(TexEnvx,ENV,0x8589,0x8577); GL(TexEnvx,ENV,0x8590,0x0300); GL(TexEnvx,ENV,0x8591,0x0300); GL(TexEnvx,ENV,0x8598,0x0302); GL(TexEnvx,ENV,0x8599,0x0302); GL(TexEnvf,ENV,0x8573,fb(2)); GL(TexEnvf,ENV,0x0D1C,fb(2)); solid_=128;
	for (int i=0;i<QUADS;i++) { static const U8 k[6]={0,1,2,0,2,3}; for (int j=0;j<6;j++) corners[i*6+j]=i*4+k[j]; } return 0; }

/* ---- clock and pictures ---- */
static int *mainsp,*gamesp; void turn(int** from,int* to); void cofirst(void); static U32 ms0; static int stopped;
static void again(void* p) { if (!stopped) turn(&mainsp,gamesp); }
static void tick(void) { vb=((now()-ms0)*6+50)/100; }
static void nap(int ms) { CALL(shell,TIMER,ms,again,0); turn(&gamesp,mainsp); tick(); }
static void swap(void) { int ok; CALL(egl,E_SWAP,display_,surface_,&ok); tick(); }
static void be_end(void) {} static void be_rest(void) { nap(1); } static void be_idle(void) { nap(200); }
/* while pictures and shapes are worked out a bar grows; the console gets a turn at every step */
static void load_step(void) { static int n; if (n++%8) { nap(0); return; } int k=n*400/1700; if (k>400) k=400; be_begin(0); be_clear(56,218,400,12,0x302418); if (k) be_clear(56,218,k,12,0x60C0FF); swap(); nap(0); }
#define FLIP static void flip(void) { swap(); nap(0); while (vb-lastflip<(U32)ticksper) be_rest(); lastflip=vb; pics++; }
static void sound_start(void);
#include "run.h"

/* ---- sound: the console asks for values when it needs some ---- */
#include "mixer.h"
static i16 block[MB*2]; static int left_;
static int s_ref(void* p) { return 1; } static int s_query(void* p,U32 id,void** o) { *o=p; return 0; } static int s_read(void* p,char* d,int n) { int got=0; while (n>=4) { if (!left_) { mix_block(block); left_=MB; } int k=n>>2; if (k>left_) k=left_; memcpy(d,block+(MB-left_)*2,k*4); left_-=k; d+=k*4; n-=k*4; got+=k*4; } return got; } static void s_ready(void* p,void* cb) {}
static void* const srclist[]={s_ref,s_ref,s_query,s_read,s_ready}; static const void* source=srclist;
static struct { U16 size; U32 cls; U16 channels; U32 rate; U16 bits; U8 uns; U32 bytes; U16 align; } spec={28,C_PCM,2,MR,16,0,MR*4,4};
static struct { U32 cls; const void* data; U32 size,mysize,caps; U8 raw; const void* spec; U32 specsize,buffer; } mdata={C_SOURCE,&source,0,36,0,1,&spec,sizeof spec,0};
static void sound_start(void) { if (CALL(shell,CREATE,C_PCM,&media)||!media) { say("no sound"); return; } if (CALL(media,M_SET,1,&mdata,1)) say("sound refused"); CALL(media,M_PLAY); }

/* ---- the game as the console sees it ---- */
void work(void) { int e=chip(); if (e) { static char t[]="no picture 0"; t[11]+=e; say(t); for (;;) nap(1000); } vb=0; ms0=now(); textures(); meshes(); trackmeshes(); mix_open(); { swap(); swap(); ms0=now(); tick(); } play_all(); }
static int ref(void* p) { return 1; }
static int event(void* p,int e,int w,U32 d) { if (e==0) { static int* st; st=be_alloc(65536); gamesp=st+16384-16; gamesp[8]=(int)cofirst; CALL(shell,TIMER,0,again,0); return 1; } if (e==1) { stopped=1; if (media) CALL(media,M_STOP); CALL(shell,NOTIMER,again,0); return 1; } return 0; }
static void* const applist[]={ref,ref,event}; static const void* app=applist;
static int create(void* m,void* sh,U32 cls,void** o) { *o=0; if (cls!=OURS) return 3; *o=&app; return 0; }
static void* const modlist[]={ref,ref,create,ref}; static const void* module=modlist;
int load(void* sh,void** h,void** o) { shell=sh; help=h; *o=&module; return 0; }
