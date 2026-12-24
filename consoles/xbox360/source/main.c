/* main.c : the Xbox 360's own part of the benchmark: the picture chip, the sound and the clock. The scenes are in ../four */
typedef signed char i8; typedef short i16; typedef int i32; typedef long long i64; typedef unsigned char U8; typedef unsigned short U16; typedef unsigned U32; typedef unsigned long long U64; typedef __SIZE_TYPE__ size_t;
#include "sys.h"
#include "maths.h"
#include "x360.h"
#include "chips.h"
#ifndef PART
#define PART -1
#endif
typedef struct { i16 p[4]; U8 n[4]; i16 t[2]; } Vert; typedef struct { Vert* v; int nv; float s,rad; } Mesh; typedef struct { float mvp[4][4],lamp[3][3],lcol[3][3],amb[3],env[2][3],solid,fog[2],eye[3],world[3][4],lampw[3][3],eyew[3],za,zb,ahead[3]; int kind,shade; U32 fogc; } Draw; typedef struct { float p[4],t[2]; U32 c; } Quad;
#define QCOL(d,s) d=s
#define QUADS 1024
/* the clock: the processor's own counter, turned into 60 picture changes a second. Each of the two programs (game, sound) follows it with its own copy */
typedef struct { U32 last,left,n; } Clock; static Clock mine,his; static U32 persec;
static U32 vbs(Clock* c) { U32 t=ticks(); c->left+=t-c->last; c->last=t; U32 one=persec/60; while (c->left>=one) { c->left-=one; c->n++; } return c->n; }
#define vb vbs(&mine)
#define MIXALLOC(n) be_alloc(n)
enum { SW=P_SW,SH=P_SH,GW=SW/4,GH=SH/4,SHADE=1024 };

/* ---- memory: all of it can be seen by the picture chip ---- */
static void* chipmem(size_t n) { n=(n+4095)&~4095u; void* p=MmAllocatePhysicalMemoryEx(0,n,4|0x400|0x20000000,0,~0u,4096); if (!p) { DbgPrint("NO MEMORY\n"); for (;;) nap(100000); } return p; }
static U8 *heap,*heapend; static void* be_alloc(size_t n) { n=(n+63)&~63u; if (heap+n>heapend) { size_t k=n>(4<<20)?n:4<<20; heap=chipmem(k); heapend=heap+k; } U8* r=heap; heap+=n; return r; }
#define PHYS(p) MmGetPhysicalAddress(p)

/* ---- orders for the picture chip: two lists for a picture (what the lamp sees; the picture itself), three pictures in turn ---- */
#define ORDERS (6<<20)
#define PARTS (4<<20)
#define RING 4096 /* numbers in the ring */
static U32 *lists[3],*cb,*cs,*ring; static U32 ringat; static U8 *part_[3],*at_,*atend; static U32 partp[3],listp[3]; static volatile U32* done; static U32 donep,frame; static int seg; static U32 *lb,*ls;
#define P3(op,n) (3u<<30|(U32)((n)-1)<<16|(op)<<8)
#define REG(r,v) (*cb++=(r),*cb++=(v))
static void regs(int r,int n,const U32* v) { *cb++=(n-1)<<16|r; while (n--) *cb++=*v++; }
static inline U32 fl(float f) { union { float f; U32 u; } x; x.f=f; return x.u; }
static void* room(int n) { U8* r=at_; at_+=(n+63)&~63; if (at_>atend) { DbgPrint("ORDERS TOO LONG\n"); for (;;) nap(100000); } return r; }
static U32 partphys(const void* p) { return partp[seg]+((U8*)p-part_[seg]); }
static U32* numbers(int at,int n) { *cb++=P3(0x2D,n*4+1); *cb++=at*4; U32* r=cb; cb+=n*4; return r; } /* at: 0 for the point program, 256 for the surface program */
static void idle_(void) { *cb++=P3(0x26,1); *cb++=0; }

/* ---- pictures: laid out in the chip's own order, with smaller versions behind them ---- */
typedef struct { U32 d[6]; } Tex; static Tex gtex[96],nm[32],flatn,white; static int water_; static int iswater(int t); static U32 lv[2][TS*TS/4];
#define LG(n) (31-__builtin_clz(n))
enum { RGBA8=6,Z24=22,HALF4=32 };
static Tex image(U32 a,int w,int h,int fmt,int clamp,int filter,U32 mips,int last) { U32 q=clamp?2:0; Tex t={{2|q<<10|q<<13|q<<16|(U32)((w+31)/32)<<22|1u<<31,fmt|2<<6|a,(w-1)|(h-1)<<13,(fmt==Z24?0:0|1<<3|2<<6|3<<9)<<1|(U32)filter<<19|(U32)filter<<21|(U32)(last?1:0)<<23,(U32)last<<6,1<<9|mips}}; return t; }
static U32 place(U32 x,U32 y,U32 w) { U32 o=((x>>5)+(y>>5)*((w+31)>>5))<<9,m=((x&7)+((y&6)<<2))<<2; o+=((m&~15u)<<1)+(m&15)+((y&8)<<5)+((y&1)<<4); return (((o&~511u)<<3)+((o&448)<<2)+(o&63)+((y&16)<<7)+(((((y&8)>>2)+(x>>3))&3)<<6))>>2; }
static void tiled(U32* to,const U32* s,int n) { for (int y=0;y<n;y+=1) for (int x=0;x<n;x+=4) { U32* o=to+place(x,y,n); const U32* i=s+y*n+x; o[0]=i[0]; o[1]=i[1]; o[2]=i[2]; o[3]=i[3]; } }
static Tex up(const U32* d) { U32* at=chipmem(TS*TS*4*3/2+65536); U32 a=PHYS(at); const U32* s=d; int n=TS,k=0,last=0; U32 mip=0; for (int l=0;n>=8;l++) { if (l==1) mip=a+k*4; tiled(at+k,s,n); last=l; int q=n<32?32:n; k+=q*q; int h=n/2; U32* o=lv[l&1]; if (h>=8) for (int y=0;y<h;y++) for (int x=0;x<h;x++) { U32 a=s[y*2*n+x*2],b=s[y*2*n+x*2+1],c=s[(y*2+1)*n+x*2],e=s[(y*2+1)*n+x*2+1]; o[y*h+x]=(((a&0xFF00FF)+(b&0xFF00FF)+(c&0xFF00FF)+(e&0xFF00FF))>>2&0xFF00FF)|(((a>>8&0xFF00FF)+(b>>8&0xFF00FF)+(c>>8&0xFF00FF)+(e>>8&0xFF00FF))>>2&0xFF00FF)<<8; } s=o; n=h; } return image(a,TS,TS,RGBA8,0,1,mip,last); }
static void be_tex(int n,const U32* d,int t) { gtex[n]=up(d); } static void be_texup(int n,const U32* d) { } static void be_norm(int t,const U32* d) { nm[t]=up(d); }
static void be_mesh(Mesh* m) { }

/* ---- the programs of the chip, and how things are laid over each other ---- */
static U32 code[PROGS]; typedef struct { int v,f,blend,depth,mask; } State; static State now[2]; static int lst; /* 0: the picture, 1: what the lamp sees */
static void programs(void) { for (int i=0;i<PROGS;i++) { void* p=be_alloc(CHIP[i].n*4); memcpy(p,CHIP[i].code,CHIP[i].n*4); code[i]=PHYS(p); } }
static void state_(State s) { State* o=&now[lst]; if (o->v!=s.v) { *cb++=P3(0x27,2); *cb++=code[s.v]; *cb++=CHIP[s.v].n; } if (o->f!=s.f) { *cb++=P3(0x27,2); *cb++=code[s.f]|1; *cb++=CHIP[s.f].n; }
	if (o->v!=s.v||o->f!=s.f) { REG(0x2180,(U32)(CHIP[s.v].regs-1)|(U32)(CHIP[s.f].regs-1)<<8|3<<16|(U32)(CHIP[s.v].out-1)<<20|2u<<27); }
	if (o->blend!=s.blend) REG(0x2201,s.blend?6|(s.blend==2?1:7)<<8|1<<16|(s.blend==2?1:7)<<24:1|1<<16); if (o->depth!=s.depth) REG(0x2200,s.depth); if (o->mask!=s.mask) REG(0x2104,s.mask); *o=s; }
#define DEPTH(test,zw) (2|(zw?4:0)|(test?3:7)<<4)
static void points_(U32 a,int words) { *cb++=P3(0x2D,3); *cb++=1<<16|95*2; *cb++=3|a; *cb++=2|words<<2; }
static void pictures_(const Tex* a,const Tex* b,const Tex* c) { *cb++=P3(0x2D,c?19:b?13:7); *cb++=1<<16; memcpy(cb,a,24); cb+=6; if (b) { memcpy(cb,b,24); cb+=6; } if (c) { memcpy(cb,c,24); cb+=6; } }
static void draw_(int prim,int n) { *cb++=P3(0x36,1); *cb++=prim|2<<6|(U32)n<<16; }
static void window(int x,int y,int w,int h) { U32 v[6]={fl(w*.5f),fl(x+w*.5f),fl(h*-.5f),fl(y+h*.5f),fl(1),0}; regs(0x210F,6,v); U32 s[2]={(U32)x|(U32)y<<16|1u<<31,(U32)(x+w)|(U32)(y+h)<<16}; regs(0x2081,2,s); }
/* where the chip draws: in its own small memory, from there copy_ takes the finished picture out */
enum { C8888=0,CHDR=3 };
static void target(int w,int h,int base,int fmt,int zbase,int mode) { U32 v[3]={w,(U32)base|(U32)fmt<<16,zbase}; regs(0x2000,3,v); REG(0x2208,mode); window(0,0,w,h); }
static void copy_(U32 to,int w,int h,int fmt,int depth) { float* q=room(24); q[0]=0; q[1]=0; q[2]=w; q[3]=0; q[4]=w; q[5]=h; *cb++=P3(0x2D,3); *cb++=1<<16; *cb++=3|partphys(q); *cb++=2|6<<2; U32 v[4]={(depth?4:0)|1<<20,to,((w+31)&~31)|((h+31)&~31)<<16,2|fmt<<7}; regs(0x2318,4,v); REG(0x2208,6); draw_(8,3); REG(0x0A31,0x03000000); idle_(); U32 n=((w+31)&~31)*((h+31)&~31)*(fmt==HALF4?8:4); REG(0x0A2F,n); REG(0x0A30,to); REG(0x0A31,0x83000000); *cb++=P3(0x3C,5); *cb++=3; *cb++=0x0A31; *cb++=0; *cb++=0x80000000; *cb++=10; }
static void fixed_(void) { static const U32 a[2]={0,8192|8192<<16}; *cb++=P3(0x3B,1); *cb++=0x7FFF; regs(0x200E,2,a); REG(0x2080,0); REG(0x2100,0xFFFFFF); REG(0x2101,0); REG(0x2102,0); REG(0x210E,0); REG(0x2181,0); REG(0x2182,0xFFFF); REG(0x2202,7); REG(0x2204,1<<19); REG(0x2205,0); REG(0x2206,0x43F); REG(0x2301,0); REG(0x2302,1); for (int i=0;i<4;i++) REG(0x2303+i,fl(1)); /* how far over the edge things may reach */  REG(0x2307,255<<12); REG(0x2308,256|255<<12); REG(0x2312,0xFFFF); REG(0x2293,0);
	int n=sizeof FIXV/16; memcpy(numbers(128,n),FIXV,n*16); n=sizeof FIXF/16; memcpy(numbers(256+128,n),FIXF,n*16); now[lst]=(State){-9,-9,-9,-9,-9}; }

/* ---- one picture ---- */
static U32 screens[3],screenv[3],scene_,shade_,glows[2],soft_; static Tex iscene,ishade,iglow[2],isoft; static int inscene,lamped,haveshade; static State want; static const Tex *t0_,*t1_; static int casts; static float lampm[3][4],offs;
static float shadereach(void); static float roughness(void); static float lampk(void); static int part_is(int); static float clock_(void);
typedef struct { float x,y,z,rad; U32* at; int n; } Lit; static Lit lits[4000]; static int nlit; static float pts[48][8]; static int npts; static void be_point(float x,float y,float z,float reach,U32 c,float k) { if (npts>=48) return; float* p=pts[npts++]; p[0]=x; p[1]=y; p[2]=z; p[3]=1/(reach*reach); for (int i=0;i<3;i++) { float v=(c>>(i*8)&255)*(1/255.f); p[4+i]=v*v*k; } p[7]=0; }
/* every thing gets the points of light that are nearest to it; known only when the whole picture is laid out */
static void lights(void) { for (int i=0;i<nlit;i++) { Lit* l=&lits[i]; U32 used[2]={0,0}; for (int k=0;k<l->n;k++) { int b=-1; float bd=1e30f; for (int j=0;j<npts;j++) if (!(used[j>>5]>>(j&31)&1)) { float *p=pts[j],x=p[0]-l->x,y=p[1]-l->y,z=p[2]-l->z,d=sqrtf(x*x+y*y+z*z)-l->rad; d=d<0?d*.001f:d; if (d<bd&&(d<=0||d*d*p[3]<1)) { bd=d; b=j; } } if (b<0) memset(l->at+k*8,0,32); else { memcpy(l->at+k*8,pts[b],32); used[b>>5]|=1u<<(b&31); } } } nlit=0; }
static void be_state(int t,int mode,int holes,int test,int zw,int r) { want.v=SOLID_V; want.f=holes?HOLES_F:SOLID_F; want.blend=mode; want.depth=DEPTH(test,zw); want.mask=15; t0_=t<0?&white:&gtex[t]; water_=t>=0&&iswater(t); if (water_) want.f=WATER_F; t1_=r>=0?&nm[r]:&flatn; casts=mode==0&&zw; }
typedef struct { float x,y,z; } V3f; static V3f cross_(V3f a,V3f b) { V3f r={a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x}; return r; }
/* the lamp's view: a box around what lies ahead of the eye, moved only by whole points of its picture so that edges don't crawl */
static void lampview(const Draw* d) { float R=shadereach(); V3f z={-d->lampw[0][0],-d->lampw[0][1],-d->lampw[0][2]},u={0,1,0},x=cross_(u,z); float q=1/sqrtf(x.x*x.x+x.y*x.y+x.z*x.z+1e-9f); x.x*=q; x.y*=q; x.z*=q; V3f y=cross_(z,x); V3f c={d->eyew[0]+d->ahead[0]*R*.8f,d->eyew[1]+d->ahead[1]*R*.8f,d->eyew[2]+d->ahead[2]*R*.8f}; if (part_is(2)) { c.x=0; c.y=1; c.z=0; } float s=1/R,step_=2*R/SHADE,a=-(x.x*c.x+x.y*c.y+x.z*c.z),b=-(y.x*c.x+y.y*c.y+y.z*c.z),e=-(z.x*c.x+z.y*c.y+z.z*c.z); a=floorf(a/step_)*step_; b=floorf(b/step_)*step_; float far=3*R; float m[12]={x.x*s,x.y*s,x.z*s,a*s,y.x*s,y.y*s,y.z*s,b*s,z.x/(2*far),z.y/(2*far),z.z/(2*far),e/(2*far)+.5f}; memcpy(lampm,m,48); offs=1.2f*step_; lamped=1; }
static U32 heapphys(const void* p) { return PHYS(p); }
static void be_draw(const Mesh* m,const Draw* d) { int casts_=casts&&d->shade&&d->kind!=2; if (casts_&&!lamped) lampview(d); int plain=d->lcol[0][0]==0; float dim=want.depth==DEPTH(0,0)&&plain?.6f:1; State s=want; float rad=m->rad*sqrtf(d->world[0][0]*d->world[0][0]+d->world[1][0]*d->world[1][0]+d->world[2][0]*d->world[2][0])/m->s; int n=0; if (s.f==SOLID_F&&s.blend==0&&!plain) { s.f=rad>14?WIDE_F:LIT_F; n=rad>14?8:3; }
	state_(s); points_(heapphys(m->v),m->nv*4); pictures_(t0_,t1_,&ishade);
	float* c=(float*)numbers(0,15); memcpy(c,d->mvp,64); memcpy(c+16,d->world,48); for (int i=0;i<3;i++) { c[28+i]=d->env[0][i]; c[32+i]=d->env[1][i]; } c[31]=c[35]=0; c[36]=d->solid*(want.blend!=2?1:d->kind==1?.3f:.5f); c[37]=d->fog[0]; c[38]=d->fog[1]; c[39]=0; c[40]=d->kind==1; c[41]=d->kind!=2; c[42]=d->kind==2; c[43]=0; memcpy(c+44,lampm,48); c[56]=offs; c[57]=c[58]=c[59]=0;
	c=(float*)numbers(256,10+n*2); float r=d->kind==1?.3f:roughness(); for (int i=0;i<3;i++) { c[i]=d->amb[i]*dim*(part_is(2)?.7f:1); float f=(d->fogc>>(i*8)&255)*(1/255.f); c[4+i]=f*f; for (int k=0;k<3;k++) { c[8+k*4+i]=d->lcol[k][i]*lampk(); c[20+k*4+i]=d->lampw[k][i]; } c[32+i]=d->eyew[i]; } c[3]=2/(r*r*r*r); c[7]=(1-r)*1.2f; for (int k=2;k<8;k++) c[k*4+3]=0; c[35]=lamped; float t=clock_(); c[36]=t*.021f; c[37]=t*.013f; c[38]=t*-.017f; c[39]=t*.009f;
	if (n) { Lit* l=&lits[nlit++]; if (nlit>=4000) nlit=3999; l->x=d->world[0][3]; l->y=d->world[1][3]; l->z=d->world[2][3]; l->rad=rad; l->at=(U32*)(c+40); l->n=n; }
	draw_(6,m->nv);
	if (casts_) { const float (*w)[4]=d->world; float det=w[0][0]*(w[1][1]*w[2][2]-w[1][2]*w[2][1])-w[0][1]*(w[1][0]*w[2][2]-w[1][2]*w[2][0])+w[0][2]*(w[1][0]*w[2][1]-w[1][1]*w[2][0]); if (det>0) { U32* k=cb; cb=cs; lst=1; State s={SHADOW_V,SHADOW_F,0,DEPTH(1,1),0}; state_(s); points_(heapphys(m->v),m->nv*4); pictures_(want.f==HOLES_F?t0_:&white,0,0); float* c=(float*)numbers(4,3); memcpy(c,d->world,48); c=(float*)numbers(11,3); memcpy(c,lampm,48); draw_(6,m->nv); lst=0; cs=cb; cb=k; } } }
static void quads(const Quad* q,int n,int f) { State s={FLAT_V,f,want.blend,want.depth,15}; state_(s); Quad* o=room(n*4*sizeof(Quad)); memcpy(o,q,n*4*sizeof(Quad)); points_(partphys(o),n*28); pictures_(t0_,0,0); draw_(13,n*4); }
static void be_quads(const Quad* q,int n) { quads(q,n,inscene?PUFF_F:FLAT_F); }
static void be_view(float x,float y,float w,float h) { window((int)(x*SW/P_WIDE),(int)(y*SH/448),(int)(w*SW/P_WIDE),(int)(h*SH/448)); }
static void full(Quad* q,U32 c) { for (int i=0;i<4;i++) { q[i].p[0]=i==1||i==2?1:-1; q[i].p[1]=i>1?-1:1; q[i].p[2]=1; q[i].p[3]=1; q[i].t[0]=i==1||i==2; q[i].t[1]=i>1; q[i].c=c; } }
static void clear(U32 c) { Quad q[4]; full(q,(c>>1&0x7F7F7F)|0x80000000); const Tex* a=t0_; State k=want; t0_=&white; want.blend=0; want.depth=DEPTH(0,1); want.mask=15; quads(q,1,inscene?PUFF_F:FLAT_F); want=k; t0_=a; }
static void be_clear(float x,float y,float w,float h,U32 c) { be_view(x,y,w,h); clear(c); }
#define DEEP 720 /* where the depth lies in the chip's own memory: behind the picture (80 by 16 points each piece) */
static void be_begin(int c) { seg=frame%3; cb=lb=lists[seg]+ORDERS/16; cs=ls=lists[seg]; at_=part_[seg]; atend=at_+PARTS; npts=nlit=0; lamped=0; t0_=&white; t1_=&flatn; inscene=c; haveshade=c;
	if (c) { cb=cs; lst=1; fixed_(); target(SHADE,SHADE,1024,C8888,0,5); const Tex* a=t0_; State k=want; want.blend=0; want.depth=DEPTH(0,1); Quad q[4]; full(q,0x80808080); quads(q,1,FLAT_F); want=k; cs=cb; cb=lb; lst=0; }
	fixed_(); target(SW,SH,0,c?CHDR:C8888,DEEP,4); clear(0); }
/* whole screen steps after the scene: light that runs over, the finished picture, smoother edges */
static void step_(int f,U32 to,int w,int h,int fmt,const Tex* a,const Tex* b,float sw,float sh,float k0,float k1) { target(w,h,0,fmt,DEEP,4); State s={FLAT_V,f,0,DEPTH(0,0),15}; state_(s); Quad* q=room(4*sizeof(Quad)); full(q,~0u); points_(partphys(q),28); pictures_(a,b,0); float* c=(float*)numbers(256,2); c[0]=1/sw; c[1]=1/sh; c[2]=c[3]=0; c[4]=k0; c[5]=k1; c[6]=c[7]=0; draw_(13,4); if (to) copy_(to,w,h,fmt==CHDR?HALF4:RGBA8,0); }
static void be_glow(int limit,int k) { lights(); copy_(scene_,SW,SH,HALF4,0); step_(BRIGHT_F,glows[0],GW,GH,CHDR,&iscene,0,SW,SH,limit/170.f,1.2f); for (int i=0;i<2;i++) { float s=1+i*1.4f; step_(BLUR_F,glows[1],GW,GH,CHDR,&iglow[0],0,GW,GH,s/GW,0); step_(BLUR_F,glows[0],GW,GH,CHDR,&iglow[1],0,GW,GH,0,s/GH); }
	step_(TONE_F,soft_,SW,SH,C8888,&iscene,&iglow[0],SW,SH,k*.014f,0); step_(EDGE_F,0,SW,SH,C8888,&isoft,0,SW,SH,0,0); inscene=0; be_view(0,0,P_WIDE,448); }
static void ring_(U32 v) { ring[ringat++]=v; if (ringat==RING) ringat=0; }
static void go(void) { BARRIER; volatile U32* w=(volatile U32*)0x7FC80714; *w=ringat; BARRIER; }
/* the picture goes on the screen as soon as the chip has finished it. Never more than one whole picture ahead of the chip */
#ifdef WALK
static void walk(const U32* a,const U32* e,int w) { const U32 *p=a,*l=a; int n=0; while (p<e) { U32 h=*p; l=p; if (h>>30==2) p++; else if (h>>30==1) p+=3; else p+=(h>>16&0x3FFF)+2; n++; if (p>e||(h>>30==3&&(h&0xFF))||h>>30==1) { DbgPrint("WALK %d frame %d: at %d of %d, %08X, step %d\n",w,frame,(int)(l-a),(int)(e-a),h,n); for (int i=-12;i<4;i++) DbgPrint("%d: %08X\n",i,l[i]); for (;;) nap(100000); } } }
#endif
static void be_end(void) { copy_(screens[seg],SW,SH,RGBA8,0); if (haveshade) { U32* k=cb; cb=cs; copy_(shade_,SHADE,SHADE,Z24,1); cs=cb; cb=k; } frame++; *cb++=P3(0x58,3); *cb++=0x14; *cb++=donep|2; *cb++=frame; if (cs-ls>ORDERS/16||cb-lb>ORDERS/4-ORDERS/16) { DbgPrint("LISTS TOO LONG\n"); for (;;) nap(100000); }

#ifdef WALK
	DbgPrint("ORDERS %d %d\n",(int)(cs-ls),(int)(cb-lb)); walk(ls,cs,1); walk(lb,cb,0);
#endif
	if (RING-ringat<128) while (ringat) ring_(2u<<30); if (haveshade) { ring_(P3(0x3F,2)); ring_(listp[seg]); ring_(cs-ls); } ring_(P3(0x3F,2)); ring_(listp[seg]+(U32)(lb-ls)*4); ring_(cb-lb);
	if (!hidden) { U32 v=screenv[seg],fmt=RGBA8,zero=0,w=SW,h=SH; Tex t=image(v,SW,SH,RGBA8,1,1,0,0); static U32 a[64],b[4]; swap_(ring+ringat,t.d,b,a,b,&v,&fmt,&zero,&w,&h); ringat+=64; } go(); while ((i32)(frame-1-*done)>0) nap(100); }
static void be_rest(void) { nap(250); } static void be_idle(void) { }
static void sound_start(void);
#include "core.h"
static const U32 EXPECT=P_EXPECT;
#include "scenes.h"
#include "run.h"
#include "mixer.h"
static int iswater(int t) { return t==texid[T_WATER][T_WATER]; } static int part_is(int p) { return part==p; } static float clock_(void) { return step/60.f; }
static float shadereach(void) { static const float r[4]={520,70,17,62}; return r[part&3]; } static float roughness(void) { static const float r[4]={.75f,.6f,.35f,.35f}; return r[part&3]; }

static float lampk(void) { static const float r[4]={1.6f,1.55f,1.05f,1.45f}; return r[part&3]; }

/* ---- sound: the system asks for the next 256 values whenever it needs them; two loudspeakers of six are used ---- */
static U32 driver; static void more(void) { static i16 a[MB*2]; static float o[6][256]; static int at=MB; for (int i=0;i<256;i++) { if (at==MB) { int to=(int)(vbs(&his)-t0)+2; if (mixf<to-6) mix_skip(to); if (mixf>to+6) memset(a,0,sizeof a); else mix_block(a); at=0; } o[0][i]=a[at*2]*(1/32768.f); o[1][i]=a[at*2+1]*(1/32768.f); at++; } XAudioSubmitRenderDriverFrame(driver,o); }
static void sound_start(void) { static U32 c[2]; c[0]=(U32)more; c[1]=0; his=mine; XAudioRegisterRenderDriverClient(c,&driver); }

static void beat(int kind) { }
void cmain(void) { persec=KeQueryPerformanceFrequency(); mine.last=ticks(); ring=chipmem(RING*4); done=chipmem(4096); *done=0; done[8]=0; donep=PHYS((void*)done); VdInitializeEngines(0x4F810000,0,0,0,0); VdSetGraphicsInterruptCallback(beat,0); VdInitializeRingBuffer(PHYS(ring),LG(RING*4/8)); VdEnableRingBufferRPtrWriteBack(donep+32,6); VdSetDisplayMode(0x40000000);
	{ static const U32 me[19]={P3(0x48,18),0x3FF,0,0,0x80,0x100,0x180,0x200,0x280,0x300,0x380,0x400,0x480,0x500,0,0,0x20000000,0,0}; for (int i=0;i<19;i++) ring_(me[i]); go(); }
	U32 n=SW*736*4; for (int i=0;i<3;i++) { void* p=chipmem(n); screenv[i]=(U32)p; screens[i]=PHYS(p); lists[i]=chipmem(ORDERS); listp[i]=PHYS(lists[i]); part_[i]=chipmem(PARTS); partp[i]=PHYS(part_[i]); }
	scene_=PHYS(chipmem(n*2)); soft_=PHYS(chipmem(n)); shade_=PHYS(chipmem(SHADE*SHADE*4)); iscene=image(scene_,SW,SH,HALF4,1,1,0,0); isoft=image(soft_,SW,SH,RGBA8,1,1,0,0); ishade=image(shade_,SHADE,SHADE,Z24,1,0,0,0); for (int i=0;i<2;i++) { glows[i]=PHYS(chipmem(GW*192*8)); iglow[i]=image(glows[i],GW,GH,HALF4,1,1,0,0); } programs(); cb=lists[0];
	for (int i=0;i<TS*TS;i++) pic[i]=0xFFFF8080; flatn=up(pic); for (int i=0;i<TS*TS;i++) pic[i]=0xFFFFFFFF; white=up(pic);
	textures(); water(0); bumps(T_WATER,.02f); meshes(); trackmeshes(); DbgPrint("ALL MADE\n"); mix_open();
#ifdef SNDSUM /* a test: is the music the same as on the PC? */
	{ static i16 a[MB*2]; U32 h=2166136261u; for (int i=0;i<3360;i++) { mix_block(a); for (int k=0;k<MB*2;k++) h=(h^(U16)a[k])*16777619u; if (i%7==0) DbgPrint("SUM %d %d %d %d\n",i,a[100],a[701],a[1500]); if (i==3359) DbgPrint("SUMS %08X\n",h); } }
#endif
	play_all(); }
