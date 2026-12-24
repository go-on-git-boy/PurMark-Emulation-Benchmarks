/* main.c : the PlayStation 4's own part of the benchmark: the picture chip, the sound and the clock. The scenes are in ../four */
typedef signed char i8; typedef short i16; typedef int i32; typedef long i64; typedef unsigned char U8; typedef unsigned short U16; typedef unsigned U32; typedef unsigned long U64; typedef unsigned long size_t;
#include "sys.h"
#include "maths.h"
#include "ps4.h"
#include "chips.h"
#ifndef PART
#define PART -1
#endif
typedef struct { i16 p[4]; U8 n[4]; i16 t[2]; } Vert; typedef struct { Vert* v; int nv; float s,rad; } Mesh; typedef struct { float mvp[4][4],lamp[3][3],lcol[3][3],amb[3],env[2][3],solid,fog[2],eye[3],world[3][4],lampw[3][3],eyew[3],za,zb,ahead[3]; int kind,shade; U32 fogc; } Draw; typedef struct { float p[4],t[2]; U32 c,none; } Quad;
#define QCOL(d,s) d=s
#define QUADS 1024
static int tv; static U32 vbs(void) { U64 s[5]={0}; sceVideoOutGetVblankStatus(tv,s); return s[0]; }
#define vb vbs()
#define MIXALLOC(n) be_alloc(n)
enum { SW=P_SW,SH=P_SH,GW=SW/4,GH=SH/4,AW=SW/2,AH=SH/2,SHADE=2048 };

/* ---- memory: one kind for the processor, one for the picture chip ---- */
static void* ask(size_t n,int kind) { n=(n+0x1FFFFF)&~0x1FFFFFul; i64 at=0; void* p=0; if (sceKernelAllocateDirectMemory(0,sceKernelGetDirectMemorySize(),n,0x200000,kind,&at)<0||sceKernelMapDirectMemory(&p,n,0x33,0,at,0x200000)<0) for (;;) sceKernelUsleep(100000); return p; }
static U8 *heap,*heapend; static void* be_alloc(size_t n) { n=(n+255)&~255ul; if (heap+n>heapend) { size_t k=n>(64<<20)?n:64<<20; heap=ask(k,0); heapend=heap+k; } U8* r=heap; heap+=n; return r; }
static U8 *chip,*chipend; static void* chipmem(size_t n) { n=(n+255)&~255ul; if (chip+n>chipend) { size_t k=n>(256<<20)?n:256<<20; chip=ask(k,3); chipend=chip+k; } U8* r=chip; chip+=n; return r; }

/* ---- orders for the picture chip: two lists for a picture (what the lamp sees; the picture itself), three pictures in turn ---- */
#define ORDERS (4<<20)
#define PARTS (20<<20)
static U32 *lists[3][2],*cb,*cs; static U8 *part_[3],*at_,*atend; static volatile U32* done; static U32 frame; static int seg; static U32 *lb,*ls;
#define P3(op,n) (3u<<30|(U32)((n)-1)<<16|(op)<<8)
#define CX1(r,v) (*cb++=P3(0x69,2),*cb++=(r),*cb++=(v))
#define SH2(r,p) (*cb++=P3(0x76,3),*cb++=(r),*cb++=(U32)(U64)(p),*cb++=(U64)(p)>>32)
static void cxn(int r,int n,const U32* v) { *cb++=P3(0x69,n+1); *cb++=r; while (n--) *cb++=*v++; }
static inline U32 fl(float f) { union { float f; U32 u; } x; x.f=f; return x.u; }
static void* room(int n) { U8* r=at_; at_+=(n+255)&~255; if (at_>atend) for (;;) sceKernelUsleep(100000); return r; }
/* what the last picture part wrote is read by the next one */
static void settle(void) { *cb++=P3(0x46,1); *cb++=0x16|7<<8; *cb++=P3(0x58,6); *cb++=0x2E004040|1<<22|1<<23; *cb++=~0u; *cb++=0xFF; *cb++=0; *cb++=0; *cb++=10; }

/* ---- things the programs of the chip read: descriptions of numbers, points and pictures ---- */
typedef struct { U32 w[4]; } D4; typedef struct { U32 w[8]; } D8; typedef struct { D4 d,v,f,lin,cmp,clamp,pad[2]; D8 tex[6]; } Table;
static D4 desc(const void* p,int stride,U32 n) { D4 d={{(U32)(U64)p,(U32)((U64)p>>32)|(U32)stride<<16,n,4|5<<3|6<<6|7<<9|7<<12|14u<<15}}; return d; }
#define RGBA8 10
#define HALF4 12
#define ONE32 4
static D8 image(const void* p,int w,int h,int fmt,int num,int tile,int last) { U64 a=(U64)p>>8; D8 d={{(U32)a,(U32)(a>>32)|(U32)fmt<<20|(U32)num<<26,(U32)(w-1)|(U32)(h-1)<<14,(fmt==ONE32?4|4<<3|4<<6|4<<9:4|5<<3|6<<6|7<<9)|(U32)last<<16|(U32)tile<<20|9u<<28,(U32)(w-1)<<13,0,0,0}}; return d; }
static const D4 LIN={{2<<9,0xFFF<<12,3<<20|3<<22|2<<26,0}},CMP={{2|2<<3|2<<6|3<<12,0xFFF<<12,1<<20|1<<22,0}},CLAMP={{2|2<<3|2<<6,0xFFF<<12,1<<20|1<<22|2<<26,0}};

/* ---- pictures, with smaller versions behind them ---- */
#define LG(n) (31-__builtin_clz(n))
static D8 gtex[96],nm[32],flatn,white,plain; static int water_=-1; static int iswater(int t); static U32 lv[2][TS*TS/4];
#define TEXBYTES ((size_t)TS*TS*4*4/3+4096)
static D8 up(const U32* d) { U32* at=chipmem(TEXBYTES); D8 r=image(at,TS,TS,RGBA8,0,8,LG(TS)-4); const U32* s=d; int n=TS; for (int l=0;n>=16;l++) { memcpy(at,s,(size_t)n*n*4); at+=n*n; int h=n/2; U32* o=lv[l&1]; if (h>=16) for (int y=0;y<h;y++) for (int x=0;x<h;x++) { U32 a=s[y*2*n+x*2],b=s[y*2*n+x*2+1],c=s[(y*2+1)*n+x*2],e=s[(y*2+1)*n+x*2+1]; o[y*h+x]=(((a&0xFF00FF)+(b&0xFF00FF)+(c&0xFF00FF)+(e&0xFF00FF))>>2&0xFF00FF)|(((a>>8&0xFF00FF)+(b>>8&0xFF00FF)+(c>>8&0xFF00FF)+(e>>8&0xFF00FF))>>2&0xFF00FF)<<8; } s=o; n=h; } return r; }
static void be_tex(int n,const U32* d,int t) { gtex[n]=up(d); } static void be_texup(int n,const U32* d) { } static void be_norm(int t,const U32* d) { nm[t]=up(d); }
static void be_mesh(Mesh* m) { if (!m->nv) return; Vert* v=chipmem(m->nv*sizeof(Vert)); memcpy(v,m->v,m->nv*sizeof(Vert)); m->v=v; }

/* ---- the programs of the chip, and how things are laid over each other ---- */
static U64 code[PROGS]; typedef struct { int v,f,blend,depth,prim,mask; } State; static State now[2]; static int lst; /* 0: the picture, 1: what the lamp sees */
static void programs(void) { for (int i=0;i<PROGS;i++) { void* p=chipmem(CHIP[i].n+256); memcpy(p,CHIP[i].code,CHIP[i].n); code[i]=(U64)p; } }
static void state_(State s) { State* o=&now[lst]; if (o->v!=s.v) { const Chip* c=&CHIP[s.v]; *cb++=P3(0x76,5); *cb++=0x48; *cb++=(U32)(code[s.v]>>8); *cb++=(U32)(code[s.v]>>40); *cb++=c->r1|1<<21; *cb++=2<<1; int n=s.v==SOLID_V?3:s.v==FLAT_V?2:1; CX1(0x1B1,(n-1)<<1); CX1(0x1C3,4); CX1(0x207,0); CX1(0x1B6,n); *cb++=P3(0x69,n+1); *cb++=0x191; for (int i=0;i<n;i++) *cb++=i; }
	if (o->f!=s.f) { if (s.f<0) { *cb++=P3(0x76,3); *cb++=8; *cb++=0; *cb++=0; CX1(0x1C5,0); CX1(0x08F,0); CX1(0x203,1<<4); } else { const Chip* c=&CHIP[s.f]; *cb++=P3(0x76,5); *cb++=8; *cb++=(U32)(code[s.f]>>8); *cb++=(U32)(code[s.f]>>40); *cb++=c->r1|1<<21; *cb++=2<<1; CX1(0x1C4,0); CX1(0x1C5,4); *cb++=P3(0x69,3); *cb++=0x1B3; *cb++=c->ena; *cb++=c->addr; CX1(0x1B8,0); int k=s.f==HOLES_F||s.f==SHADOW_F; CX1(0x203,k?1<<6|1<<4:1<<4); CX1(0x08F,15); } }
	if (o->blend!=s.blend) CX1(0x1E0,s.blend?4|(s.blend==2?1:5)<<8|1<<16|(s.blend==2?1:5)<<24|1<<29|1<<30:0); if (o->depth!=s.depth) CX1(0x200,s.depth); if (o->prim!=s.prim) { *cb++=P3(0x79,2); *cb++=0x242; *cb++=s.prim; } if (o->mask!=s.mask) CX1(0x08E,s.mask); *o=s; }
static void draw_(const void* table,int n) { SH2(0x4C,table); SH2(0x0C,table); *cb++=P3(0x2D,2); *cb++=n; *cb++=2; }
#define DEPTH(test,zw) (2|(zw?4:0)|(test?3:7)<<4)
static void window(float x,float y,float w,float h) { U32 v[6]={fl(w*.5f),fl(x+w*.5f),fl(h*-.5f),fl(y+h*.5f),fl(1),0}; cxn(0x10F,6,v); U32 s[2]={(U32)x|(U32)y<<16|1u<<31,(U32)(x+w)|(U32)(y+h)<<16}; cxn(0x94,2,s); }
static void target(const void* p,int w,int h,int fmt,int num) { if (p) { U32 v[11]={(U32)((U64)p>>8),w/8-1,w*h/64-1,0,(U32)fmt<<2|(U32)num<<8|(num?0:1<<15),8|8<<5}; cxn(0x318,11,v); *cb++=0xC0001000; *cb++=(U32)w|(U32)h<<16; } else CX1(0x31C,0); U32 s[2]={0,(U32)w|(U32)h<<16}; cxn(0x0C,2,s); s[0]=1u<<31; cxn(0x81,2,s); cxn(0x90,2,s); window(0,0,w,h); }
static void depthbuf(const void* p,int w,int h) { if (!p) { CX1(0x10,0); return; } U32 a=(U64)p>>8; U32 v[8]={3|5<<20,0,a,0,a,0,(U32)(w/8-1)|(U32)(h/8-1)<<11,w*h/64-1}; cxn(0x10,8,v); CX1(2,0); CX1(5,0); CX1(0xF,2<<4|12<<8); CX1(0x2AF,0); *cb++=0xC0001000; *cb++=(U32)w|(U32)h<<16; }
static void fixed(void) { *cb++=P3(0x2F,1); *cb++=1; static const float z[2]={0,1}; U32 v[2]={fl(z[0]),fl(z[1])}; cxn(0xB4,2,v); CX1(0,0); CX1(2,0); CX1(3,0); CX1(4,0); CX1(0x202,0xCC<<16|1<<4); CX1(0x204,1<<19|1<<24); CX1(0x205,0); CX1(0x206,0x43F); CX1(0x2D5,0); CX1(0x292,2); CX1(0x2F8,0); CX1(0x2A1,0); CX1(0x2A5,0); now[lst]=(State){-9,-9,-9,-9,-9,-9}; }

/* ---- one picture ---- */
static void* screens[3]; static U8 *scene_,*deep,*shade,*glows[2],*corners; static D8 iscene,ideep,ishade,iglow[2],icorner; static int inscene; static float* common; static D4 dcommon; static int points; static float lens[2]; static int lamped; 
static State want; static D8 *t0_,*t1_; static int casts;
static void be_state(int t,int mode,int holes,int test,int zw,int r) { want.v=SOLID_V; want.f=holes?HOLES_F:SOLID_F; want.blend=mode; want.depth=DEPTH(test,zw); want.prim=6; want.mask=15; t0_=t<0?&white:&gtex[t]; water_=t>=0&&iswater(t); t1_=r>=0?&nm[r]:&flatn; casts=mode==0&&zw; }
static Table* table(int nd,float (**c)[4]) { Table* t=room(sizeof(Table)+nd*16); float (*d)[4]=(void*)(t+1); t->d=desc(d,16,nd); t->f=dcommon; t->lin=LIN; t->cmp=CMP; t->clamp=CLAMP; t->tex[0]=*t0_; t->tex[1]=*t1_; t->tex[2]=ishade; for (int i=3;i<6;i++) t->tex[i]=white; *c=d; return t; }
static V3f cross_(V3f a,V3f b) { V3f r={a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x}; return r; }
/* the lamp's view: a box around what lies ahead of the eye, moved only by whole points of its picture so that edges don't crawl */
static void lampview(const Draw* d) { float R=shadereach(); V3f z={-d->lampw[0][0],-d->lampw[0][1],-d->lampw[0][2]},u={0,1,0},x=cross_(u,z); float q=1/sqrtf(x.x*x.x+x.y*x.y+x.z*x.z+1e-9f); x.x*=q; x.y*=q; x.z*=q; V3f y=cross_(z,x); V3f c={d->eyew[0]+d->ahead[0]*R*.8f,d->eyew[1]+d->ahead[1]*R*.8f,d->eyew[2]+d->ahead[2]*R*.8f}; if (part_is(2)) { c.x=0; c.y=1; c.z=0; } float s=1/R,step_=2*R/SHADE,a=-(x.x*c.x+x.y*c.y+x.z*c.z),b=-(y.x*c.x+y.y*c.y+y.z*c.z),e=-(z.x*c.x+z.y*c.y+z.z*c.z); a=floorf(a/step_)*step_; b=floorf(b/step_)*step_; float far=3*R; float m[12]={x.x*s,x.y*s,x.z*s,a*s,y.x*s,y.y*s,y.z*s,b*s,z.x/(2*far),z.y/(2*far),z.z/(2*far),e/(2*far)+.5f}; memcpy(common,m,48); common[14]=1; common[15]=1.2f*step_; lamped=1; }
static void be_point(float x,float y,float z,float reach,U32 c,float k) { if (points>=16) return; float* p=common+16+points++*8; p[0]=x; p[1]=y; p[2]=z; p[3]=1/(reach*reach); for (int i=0;i<3;i++) { float v=(c>>(i*8)&255)*(1/255.f); p[4+i]=v*v*k; } p[7]=0; common[12]=points; }
static void be_draw(const Mesh* m,const Draw* d) { if (!lens[0]) { lens[0]=d->za; lens[1]=d->zb; } float (*c)[4],dim=want.depth==DEPTH(0,0)&&d->lcol[0][0]==0?.52f:1; Table* t=table(19,&c); t->v=desc(m->v,16,m->nv); memcpy(c,d->mvp,64); memcpy(c+4,d->world,48); for (int i=0;i<3;i++) { for (int k=0;k<3;k++) { c[7+i][k]=d->lampw[i][k]; c[10+i][k]=d->lcol[i][k]; } c[7+i][3]=c[10+i][3]=0; c[13][i]=d->amb[i]*dim; c[14][i]=d->env[0][i]; c[15][i]=d->env[1][i]; float f=(d->fogc>>(i*8)&255)*(1/255.f); c[17][i]=f; c[18][i]=d->eyew[i]; } c[13][3]=d->kind; c[14][3]=c[15][3]=c[18][3]=0; c[16][0]=d->solid*(want.blend!=2?1:d->kind==1?.3f:.5f); c[16][1]=d->fog[0]; c[16][2]=d->fog[1]; c[16][3]=water_; c[17][3]=d->kind==1?0:roughness();
	state_(want); draw_(t,m->nv);
	if (casts&&d->shade&&d->kind!=2) { if (!lamped) lampview(d); const float (*w)[4]=d->world; float det=w[0][0]*(w[1][1]*w[2][2]-w[1][2]*w[2][1])-w[0][1]*(w[1][0]*w[2][2]-w[1][2]*w[2][0])+w[0][2]*(w[1][0]*w[2][1]-w[1][1]*w[2][0]); if (det>0) { U32* k=cb; cb=cs; lst=1; State s={SHADOW_V,want.f==HOLES_F?SHADOW_F:-1,0,DEPTH(1,1),6,0}; state_(s); draw_(t,m->nv); lst=0; cs=cb; cb=k; } } }
static void quads(const Quad* q,int n,int f) { float (*c)[4]; Table* t=table(2,&c); memset(c,0,32); c[0][0]=1.35f; Quad* o=room(n*4*sizeof(Quad)); memcpy(o,q,n*4*sizeof(Quad)); t->v=desc(o,16,n*8); State s={FLAT_V,f,want.blend,want.depth,4,15}; state_(s); draw_(t,n*6); }
static void be_quads(const Quad* q,int n) { quads(q,n,inscene?PUFF_F:FLAT_F); }
static void be_view(float x,float y,float w,float h) { window((int)(x*SW/P_WIDE),(int)(y*SH/448),(int)(w*SW/P_WIDE),(int)(h*SH/448)); }
static void clear(U32 c) { Quad q[4]; for (int i=0;i<4;i++) { q[i].p[0]=i==1||i==2?1:-1; q[i].p[1]=i>1?-1:1; q[i].p[2]=1; q[i].p[3]=1; q[i].t[0]=q[i].t[1]=.5f; q[i].c=(c>>1&0x7F7F7F)|0x80000000; } D8* a=t0_; State k=want; t0_=&white; want.blend=0; want.depth=DEPTH(0,1); quads(q,1,inscene?PUFF_F:FLAT_F); want=k; t0_=a; }
static void be_clear(float x,float y,float w,float h,U32 c) { be_view(x,y,w,h); clear(c); }
static void be_begin(int c) { seg=frame%3; cb=lb=lists[seg][0]; cs=ls=lists[seg][1]; at_=part_[seg]; atend=at_+PARTS; common=room(48*16); memset(common,0,48*16); dcommon=desc(common,16,48); points=0; lamped=0; lens[0]=0; common[13]=clock_(); t0_=&white; t1_=&flatn;
	cb=cs; lst=1; cb+=sceGnmDrawInitDefaultHardwareState350(cb,0x100); fixed(); target(0,SHADE,SHADE,0,0); depthbuf(shade,SHADE,SHADE); { State s={FLAT_V,FLAT_F,0,DEPTH(0,1),4,0}; float (*k)[4]; Table* t=table(2,&k); memset(k,0,32); Quad* q=room(4*sizeof(Quad)); for (int i=0;i<4;i++) { q[i].p[0]=i==1||i==2?1:-1; q[i].p[1]=i>1?-1:1; q[i].p[2]=1; q[i].p[3]=1; q[i].t[0]=q[i].t[1]=.5f; q[i].c=0; } t->v=desc(q,16,8); state_(s); draw_(t,6); } cs=cb; cb=lb; lst=0;
	cb+=sceGnmDrawInitDefaultHardwareState350(cb,0x100); fixed(); inscene=c; if (c) target(scene_,SW,SH,HALF4,7); else target(screens[seg],SW,SH,RGBA8,0); depthbuf(deep,SW,SH); clear(0); }
/* whole screen steps after the scene: dark corners, light that runs over, and the finished picture */
static void step_(int f,void* to,int w,int h,int fmt,int num,D8* a,D8* b,D8* c,float sw,float sh,float k0,float k1,float k2,float k3) { settle(); target(to,w,h,fmt,num); D8 *o0=t0_,*o1=t1_; t0_=a; t1_=b?b:&white; float (*d)[4]; Table* t=table(2,&d); if (c) t->tex[2]=*c; t0_=o0; t1_=o1; d[0][0]=1/sw; d[0][1]=1/sh; d[0][2]=sw; d[0][3]=sh; d[1][0]=k0; d[1][1]=k1; d[1][2]=k2; d[1][3]=k3; State s={FULL_V,f,0,0,4,15}; state_(s); draw_(t,3); }
static void be_glow(int limit,int k) { depthbuf(0,0,0); float r=cornerreach(); step_(CORNER_F,corners,AW,AH,RGBA8,0,&ideep,0,0,SW,SH,lens[0],lens[1],r*.8f,1/r); step_(BRIGHT_F,glows[0],GW,GH,HALF4,7,&iscene,0,0,SW,SH,limit/170.f,1.2f,0,0); for (int i=0;i<3;i++) { float s=1+i*1.4f; step_(BLUR_F,glows[1],GW,GH,HALF4,7,&iglow[0],0,0,GW,GH,s,0,0,0); step_(BLUR_F,glows[0],GW,GH,HALF4,7,&iglow[1],0,0,GW,GH,0,s,0,0); }
	step_(LAST_F,screens[seg],SW,SH,RGBA8,0,&iscene,&iglow[0],&icorner,SW,SH,k*.014f,0,0,0); inscene=0; depthbuf(deep,SW,SH); be_view(0,0,P_WIDE,448); }
/* the picture goes on the screen at the next picture change after the chip has finished it. Never more than one whole picture ahead of the chip */
static void be_end(void) { U32* k=cb; cb=cs; lst=1; settle(); cs=cb; cb=k; lst=0; U64 a=(U64)done; frame++; settle(); *cb++=P3(0x47,5); *cb++=0x14|5<<8; *cb++=(U32)a; *cb++=(U32)(a>>32)|1u<<29; *cb++=frame; *cb++=0; *cb++=0xC03E1000; *cb++=0x68750777; memset(cb,0,62*4); cb+=62;
	while (sceVideoOutIsFlipPending(tv)>1) sceKernelUsleep(200); const U32* l[2]={ls,lb}; U32 n[2]={(U32)((U8*)cs-(U8*)ls),(U32)((U8*)cb-(U8*)lb)}; sceGnmSubmitAndFlipCommandBuffers(2,l,n,0,0,tv,seg,1,frame); sceGnmSubmitDone(); while ((i32)(frame-1-*done)>0) sceKernelUsleep(100); }
static void be_rest(void) { sceKernelUsleep(250); } static void be_idle(void) { }
static void sound_start(void);
#include "core.h"
static const U32 EXPECT=P_EXPECT;
#include "scenes.h"
#include "run.h"
#include "mixer.h"
static int iswater(int t) { return t==texid[T_WATER][T_WATER]; } static int part_is(int p) { return part==p; } static float clock_(void) { return step/60.f; }
static float shadereach(void) { static const float r[4]={520,70,17,62}; return r[part&3]; } static float cornerreach(void) { static const float r[4]={14,1.6f,.5f,2.2f}; return r[part&3]; }
static float roughness(void) { static const float r[4]={.75f,.6f,.35f,.35f}; return r[part&3]; }

/* ---- sound: a thread of its own ---- */
static void* tune(void* x) { static i16 a[MB*2],o[512]; int h=sceAudioOutOpen(255,0,0,256,48000,1),at=MB; for (;;) { for (int i=0;i<256;i++) { if (at==MB) { int to=(int)(vb-t0)+2; if (mixf<to-6) mix_skip(to); if (mixf>to+6) memset(a,0,sizeof a); else mix_block(a); at=0; } o[i*2]=a[at*2]; o[i*2+1]=a[at*2+1]; at++; } sceAudioOutOutput(h,o); } return 0; }
static void sound_start(void) { static void* t; sceAudioOutInit(); scePthreadCreate(&t,0,tune,0,"sound"); }

int main(void) { tv=sceVideoOutOpen(255,0,0,0); size_t n=SW*(SH+8)*4; for (int i=0;i<3;i++) { screens[i]=chipmem((n+0xFFFF)&~0xFFFFul); if ((U64)screens[i]&0xFFFF) for (;;) sceKernelUsleep(1000); } U32 a[10]; sceVideoOutSetBufferAttribute(a,0x80002200,1,0,SW,SH,SW); sceVideoOutRegisterBuffers(tv,0,screens,3,a); sceVideoOutSetFlipRate(tv,0);
	for (int i=0;i<3;i++) { lists[i][0]=ask(ORDERS*2,0); lists[i][1]=lists[i][0]+ORDERS/4; part_[i]=ask(PARTS,0); } done=be_alloc(256); *done=0; scene_=chipmem(SW*(SH+8)*8); deep=chipmem(SW*(SH+8)*4); shade=chipmem(SHADE*SHADE*4); corners=chipmem(AW*(AH+8)*4); for (int i=0;i<2;i++) { glows[i]=chipmem(GW*(GH+8)*8); iglow[i]=image(glows[i],GW,GH,HALF4,7,8,0); }
	iscene=image(scene_,SW,SH,HALF4,7,8,0); ideep=image(deep,SW,SH,ONE32,7,5,0); ishade=image(shade,SHADE,SHADE,ONE32,7,5,0); icorner=image(corners,AW,AH,RGBA8,0,8,0); programs(); cb=lists[0][0]; cb=lists[0][0];
	for (int i=0;i<TS*TS;i++) pic[i]=0xFFFF8080; flatn=up(pic); for (int i=0;i<TS*TS;i++) pic[i]=0xFFFFFFFF; white=up(pic);
	textures(); water(0); bumps(T_WATER,.02f); meshes(); trackmeshes(); mix_open(); play_all(); return 0; }
