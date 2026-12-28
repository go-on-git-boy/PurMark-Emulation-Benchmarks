/* x360.h : the Xbox 360's way to do what base.h and the Dreamcast's chips do, under the same names, so that scenes.h needs no change.
   The processor turns and lights every point, as the Dreamcast's does; the graphics chip draws the triangles with their depth, so pictures on them lie right.
   One picture is kept as a list and drawn in this order: solid things that take shadows, the shadows, the other solid things, then the see-through things from far to near (the Dreamcast's chip sorts those itself).
   Made by derive.py from x360sys.h, the Switch's lists and textures, and x360gpu.h. */
#include "x360sys.h"
#include "progs.h"
#include "font.h"
#define APART __attribute__((noinline))
static float fsin(float x) { /* period 1 */
	x-=(int)x; if (x<0) x+=1; float s=1; if (x>=.5f) { x-=.5f; s=-1; } if (x>.25f) x=.5f-x; x*=6.2831853f; float y=x*x;
	return s*x*(1-y*(1/6.f-y*(1/120.f-y/5040.f))); }
static float fcos(float x) { return fsin(x+.25f); }
static float fabsf_(float x) { return x<0?-x:x; }
static float fsqrt_(float x) { if (x<=0) return 0; return __builtin_sqrtf(x); }
static u32 rs=1; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>8; }
static float rn(void) { return (rnd()&0xffff)*(1/65536.f); }
typedef union { u32 u; float f; } U;
static inline float unhi(u32 uv) { U a; a.u=uv&0xffff0000; return a.f; }
static inline float unlo(u32 uv) { U a; a.u=uv<<16; return a.f; }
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
typedef struct { int w,h,alpha; u16* px; int dirty,side; u32 at[2]; u32* to[2]; } Tex; static Tex tex[NTEX];
static void* gpu(u32 n);
static void tex_new(int i,int w,int h,int alpha) { Tex* t=tex+i; t->w=w; t->h=h; t->alpha=alpha; t->px=calloc(w*h,2); for (int k=0;k<2;k++) { t->to[k]=gpu(w*h*4); t->at[k]=MmGetPhysicalAddress(t->to[k]); } t->dirty=1; }
static void textures_new(void) { for (int i=0;i<4;i++) tex_new(i,256,256,0); tex_new(4,256,256,0); for (int i=8;i<20;i++) tex_new(i,256,256,0); tex_new(20,128,128,1); tex_new(21,128,128,1); tex_new(22,64,128,1); tex_new(23,64,128,1); for (int i=24;i<28;i++) tex_new(i,256,256,0); tex_new(28,128,128,1); tex_new(29,128,128,1); tex_new(30,128,128,1); }
static u16* pixels(u32 place) { return tex[place/0x8000u].px; }
static void put16(u32 place,int x,int y,u32 c) { Tex* t=tex+place/0x8000u; t->px[y*t->w+x]=c; }
static void changed(u32 place,int y0,int rows) { (void)y0; (void)rows; tex[place/0x8000u].dirty=1; }
static u16 tw[256]; static float hash(int x,int y) { u32 h=x*374761393u+y*668265263u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffff)*(1/65536.f); }
static float noise(float x,float y,int m) { int i=(int)x,j=(int)y; float a=x-i,b=y-j; a=a*a*(3-2*a); b=b*b*(3-2*b);
	#define H(p,q) hash((p)&(m-1),(q)&(m-1))
	return (H(i,j)*(1-a)+H(i+1,j)*a)*(1-b)+(H(i,j+1)*(1-a)+H(i+1,j+1)*a)*b; }
#undef H
static u32 c565(float r,float g,float b) { int R=r*31,G=g*63,B=b*31; if (R>31)R=31; if (G>63)G=63; if (B>31)B=31; if(R<0)R=0; if(G<0)G=0; if(B<0)B=0; return (R<<11)|(G<<5)|B; }

/* ---- the list of one picture ---- */
typedef struct { float x,y,z,u,v; u32 c; } Point;
typedef struct { u32 tex; u8 blend,write,clamp,fog,shadowed,glass; u16 n; u32 first; float far_; } Strip;
#define MAXPOINT 200000
#define MAXSTRIP 40000
#define MAXSHADOW (160*36)
enum { BL_NONE,BL_ALPHA,BL_ADD };
enum { OPAQUE=0, SEETHROUGH=2, CUTOUT=4 };
static Point point[MAXPOINT]; static u32 npoint; static Strip strip_[MAXSTRIP]; static u32 nstrip; static Strip now; static u32 first_; static float fog_from,fog_to; static u32 fog_rgb;
static float sh_[MAXSHADOW][3]; static int nsh;
static u32 npoly,npts;
static void state(u32 t,int blend,int write,int clamp,int fog,int shadowed,int glass_) { now.tex=t; now.blend=blend; now.write=write; now.clamp=clamp; now.fog=fog; now.shadowed=shadowed; now.glass=glass_; }
/* The Dreamcast sends everything to its chip through two small queues in turn, 32 bytes a time. Its see-through sheets (mist, smoke, drool) send a point's two picture places
   packed into one word while the chip was told to expect two numbers, so the second number is whatever that queue held before. That gives the Dreamcast's sheets their ripples.
   This console has no such queues: what they would hold is kept here, so that the sheets look as they do on the Dreamcast. */
static float held[2]; static int turn_,packed;
static void sent(void) { turn_^=1; }
static void sent_v(float v) { held[turn_]=v; turn_^=1; }
static void qflush(void) { sent_v(0); }
static void hdr(int list,int src,int dst,int depth,int write,u32 tcw,int us,int vs,int cull) { packed=0; sent_v(0); state(tcw,list==OPAQUE?BL_NONE:dst==1?BL_ADD:BL_ALPHA,write,!!(us&(3<<12)),0,0,list!=OPAQUE); }
/* a point as the Dreamcast gives it: place on a screen of 640 by 480 and 1/depth */
static inline void vert(float x,float y,float iz,float u,float v,u32 c,int end) { if (npoint<MAXPOINT) { Point* p=point+npoint++; p->x=x; p->y=y; p->z=iz; p->u=u; p->v=v; p->c=c<<8|c>>24; }
	if (end) { if (npoint-first_>2&&nstrip<MAXSTRIP) { Strip* s=strip_+nstrip++; *s=now; s->first=first_; s->n=npoint-first_; float d=0; for (u32 i=first_;i<npoint;i++) d+=point[i].z; s->far_=d/s->n; } else npoint=first_; first_=npoint; } }
static void vtx(float x,float y,float z,float u,float v,u32 c,int end) { sent_v(v); vert(x,y,z,u,v,c,end); }
static void quad(float x,float y,float w,float h,float z,float u0,float v0,float u1,float v1,u32 a,u32 b) {
	vtx(x,y+h,z,u0,v1,b,0); vtx(x,y,z,u0,v0,a,0); vtx(x+w,y+h,z,u1,v1,b,0); vtx(x+w,y,z,u1,v0,a,1); npoly+=2; }
static void shadow_point(float x,float y,float iz) { if (nsh<MAXSHADOW) { sh_[nsh][0]=x; sh_[nsh][1]=y; sh_[nsh][2]=iz; nsh++; } }
static void new_picture(void) { npoint=nstrip=first_=0; nsh=0; }

/* ---- the screen ---- */
/* The picture is the Dreamcast's 640 by 480 shape, drawn with 960 by 720 points in the middle of the Xbox 360's 1280 by 720.
   Orders to the graphics chip are written as it reads them, into a list for each picture, three pictures in turn. */
#define SW 1280
#define SH 720
#define W 960
#define H 720
#define DEEP 720 /* where the depth lies in the chip's own memory, behind the picture */
#ifndef HOLD
#define HOLD 100 /* thousandths of a second */
#endif
typedef struct { float x,y,iz,u,v; u32 c; } GV;
#define MAXGV 400000
#define ORDERS (4<<20)
#define RING 4096 /* numbers in the ring */
static GV* gvb[3]; static GV* gv; static int ngv; static u32 gvp[3];
static u32 *lists[3],*cb,*ring,listp[3],ringat,frame; static int seg; static volatile u32* done; static u32 donep;
static u32 fb_[3],screenv[3],white,vcode,fcode; static float* rect[3];
#define PKT(op,n) (3u<<30|(u32)((n)-1)<<16|(op)<<8)
#define REG(r,v) (*cb++=(r),*cb++=(v))
static inline u32 fl(float f) { union { float f; u32 u; } x; x.f=f; return x.u; }
static void regs(int r,int n,const u32* v) { *cb++=(n-1)<<16|r; while (n--) *cb++=*v++; }
static void konst(int at,const float* f,int n) { *cb++=PKT(0x2D,n*4+1); *cb++=at*4; memcpy(cb,f,n*16); cb+=n*4; } /* at: 0 for the point program, 256 for the dot program */
static void picture_up(Tex* t) { t->side^=1; u32* d=t->to[t->side]; int n=t->w*t->h; const u16* s=t->px; /* red in the lowest byte */
	if (!t->alpha) for (int i=0;i<n;i++) { u32 c=s[i],r=c>>11,g=c>>5&63,b=c&31; d[i]=0xff000000u|(b<<3|b>>2)<<16|(g<<2|g>>4)<<8|(r<<3|r>>2); }
	else for (int i=0;i<n;i++) { u32 c=s[i]; d[i]=(c>>12)*17<<24|(c&15)*17<<16|(c>>4&15)*17<<8|(c>>8&15)*17; }
	t->dirty=0; }
/* a picture laid out line by line, smoothed, repeating or held at its edges */
static void bind(u32 at,int w,int h,int edge) { u32 q=edge?2:0; *cb++=PKT(0x2D,7); *cb++=1<<16; *cb++=2|q<<10|q<<13|q<<16|(u32)((w+31)/32)<<22; *cb++=6|2<<6|at; *cb++=(w-1)|(h-1)<<13; *cb++=(0|1<<3|2<<6|3<<9)<<1|1<<19|1<<21|2<<23; *cb++=0; *cb++=1<<9; }
static void window(int x,int y,int w,int h) { u32 v[6]={fl(w*.5f),fl(x+w*.5f),fl(h*-.5f),fl(y+h*.5f),fl(1),0}; regs(0x210F,6,v); u32 s[2]={(u32)x|(u32)y<<16|1u<<31,(u32)(x+w)|(u32)(y+h)<<16}; regs(0x2081,2,s); }
static void screen_of(float w,float h) { float k[4]={2/w,-2/h,-1,1}; konst(0,k,1); }
static void triangles(int first,int n) { while (n>0) { int k=n>65532?65532:n; *cb++=PKT(0x2D,3); *cb++=1<<16|95*2; *cb++=3|(gvp[seg]+first*sizeof(GV)); *cb++=2|(k*(sizeof(GV)/4))<<2; *cb++=PKT(0x36,1); *cb++=4|2<<6|(u32)k<<16; first+=k; n-=k; } }
/* depth and stencil: as the chip's register wants them. Functions: 2 equal, 5 not equal, 6 greater or equal, 7 always. Steps: 0 keep, 1 zero, 2 put, 5 turn over */
static void depth(int test,int write,int stencil,int sfunc,int pass) { REG(0x2200,(stencil?1:0)|2|(write?4:0)|(test?6:7)<<4|sfunc<<8|pass<<14); }
static void stencil_(int ref,int mask,int writes) { REG(0x210D,ref|mask<<8|writes<<16); }
static void zstate(int test,int write) { depth(test,write,0,7,0); }
static void blendstate(int b) { u32 s=b==0?1:b==3?0:6,d=b==0?0:b==1?7:b==2?1:6; REG(0x2201,s|d<<8|s<<16|d<<24); } /* none, see-through, adding, 3: what is there times alpha (the shadows) */
static void hazestate(int on) { float k[4]={1,0,0,0},c[4]={0,0,0,0}; if (on) { k[0]=fog_to/(fog_to-fog_from); k[1]=1/(fog_to-fog_from); c[0]=(fog_rgb>>16&255)/255.f; c[1]=(fog_rgb>>8&255)/255.f; c[2]=(fog_rgb&255)/255.f; } konst(2,k,1); konst(256,c,1); }
/* everything that stays as it is for a whole picture */
static void fixed(void) { static const u32 a[2]={0,8192|8192<<16}; *cb++=PKT(0x3B,1); *cb++=0x7FFF; regs(0x200E,2,a); REG(0x2080,0); REG(0x2100,0xFFFFFF); REG(0x2101,0); REG(0x2102,0); REG(0x2104,15); REG(0x210E,0); REG(0x2181,0); REG(0x2182,0xFFFF); REG(0x2202,7); REG(0x2204,1<<19); REG(0x2205,0); REG(0x2206,0x43F); REG(0x2301,0); REG(0x2302,1); for (int i=0;i<4;i++) REG(0x2303+i,fl(1)); REG(0x2307,255<<12); REG(0x2308,256|255<<12); REG(0x2312,0xFFFF); REG(0x2293,0);
	int n=sizeof FIXV/16; if (n) konst(128,FIXV,n); n=sizeof FIXF/16; if (n) konst(256+128,FIXF,n);
	*cb++=PKT(0x27,2); *cb++=vcode; *cb++=VWORDS; *cb++=PKT(0x27,2); *cb++=fcode|1; *cb++=FWORDS; REG(0x2180,(u32)(VREGS-1)|(u32)(FREGS-1)<<8|3<<16|(u32)(VOUT-1)<<20|2u<<27);
	static const float k[4]={1/128.f,1e-6f,0,0}; konst(1,k,1); }
/* from the chip's own small memory out into the picture for the screen */
static void copy_(u32 to) { float* q=rect[seg]; q[0]=0; q[1]=0; q[2]=SW; q[3]=0; q[4]=SW; q[5]=SH; *cb++=PKT(0x2D,3); *cb++=1<<16; *cb++=3|MmGetPhysicalAddress(q); *cb++=2|6<<2; u32 v[4]={1<<20,to,((SW+31)&~31)|((SH+31)&~31)<<16,2|6<<7}; regs(0x2318,4,v); REG(0x2208,6); *cb++=PKT(0x36,1); *cb++=8|2<<6|3<<16; REG(0x0A31,0x03000000); *cb++=PKT(0x26,1); *cb++=0; u32 n=((SW+31)&~31)*((SH+31)&~31)*4; REG(0x0A2F,n); REG(0x0A30,to); REG(0x0A31,0x83000000); *cb++=PKT(0x3C,5); *cb++=3; *cb++=0x0A31; *cb++=0; *cb++=0x80000000; *cb++=10; }
static void ring_(u32 v) { ring[ringat++]=v; if (ringat==RING) ringat=0; }
static void go(void) { BARRIER; *(volatile u32*)0x7FC80714=ringat; BARRIER; }

/* ---- the clock, the files, the sound ---- */
static u32 persec,last_,left_,vbl;
static u32 p_vblanks(void) { u32 t=ticks(); left_+=t-last_; last_=t; u32 one=persec/60; while (left_>=one) { left_-=one; vbl++; } return vbl; }
static u32 p_seconds(void) { u32 t[2]; KeQuerySystemTime(t); return (u32)(t[0]*429.4967296+t[1]*1e-7); }
static void p_text(const char* s) { DbgPrint("%s\n",s); }
typedef struct { u16 len,max; const char* s; } Name_; typedef struct { u32 root; Name_* name; u32 flags; } Object_;
static u32 f_open(const char* file,int write) { static u32 h,io[2]; static Name_ n; static Object_ o; n.len=strlen(file); n.max=n.len+1; n.s=file; o.root=0; o.name=&n; o.flags=0x40; h=0; if (create_(&h,write?0x40100000:0x80100000,&o,io,0,0x80,1,write?5:1,0x20|0x40)<0) return 0; return h; } /* write: make or make anew */
static int p_read(const char* file,void* to,int n) { static u32 io[2]; u32 f=f_open(file,0); if (!f) return 0; int ok=NtReadFile(f,0,0,0,io,to,n,0)>=0&&io[1]==(u32)n; NtClose(f); return ok; }
#ifdef DUMP
static char told_[240]; static int ntold;
#endif
static void p_write(const char* file,const void* from,int n) {
#ifdef DUMP
	if (file[0]=='p') { ntold=n>240?240:n; memcpy(told_,from,ntold); return; }
#endif
	static u32 io[2]; u32 f=f_open(file,1); if (!f) return; NtWriteFile(f,0,0,0,io,from,n,0); NtClose(f); }
static void (*fill_)(s16*,int); static u32 driver;
/* the system asks for the next 256 values whenever it needs them; two loudspeakers of six are used */
static void more(void) { static s16 s[512]; static float o[6][256]; fill_(s,256); for (int i=0;i<256;i++) { o[0][i]=s[i*2]*(1/32768.f); o[1][i]=s[i*2+1]*(1/32768.f); } XAudioSubmitRenderDriverFrame(driver,o); }
static void p_sound(void (*fill)(s16*,int)) { static u32 c[2]; fill_=fill; c[0]=(u32)more; c[1]=0; XAudioRegisterRenderDriverClient(c,&driver); }

static void beat(int kind) { (void)kind; }
static void start(void) { persec=KeQueryPerformanceFrequency(); last_=ticks(); ring=gpu(RING*4); done=gpu(4096); *done=0; donep=MmGetPhysicalAddress((void*)done);
	VdInitializeEngines(0x4F810000,0,0,0,0); VdSetGraphicsInterruptCallback(beat,0); VdInitializeRingBuffer(MmGetPhysicalAddress(ring),31-__builtin_clz(RING*4/8)); VdEnableRingBufferRPtrWriteBack(donep+32,6); VdSetDisplayMode(0x40000000);
	{ static const u32 me[19]={PKT(0x48,18),0x3FF,0,0,0x80,0x100,0x180,0x200,0x280,0x300,0x380,0x400,0x480,0x500,0,0,0x20000000,0,0}; for (int i=0;i<19;i++) ring_(me[i]); go(); }
	for (int i=0;i<3;i++) { void* p=gpu(SW*736*4); memset(p,0,SW*736*4); screenv[i]=(u32)p; fb_[i]=MmGetPhysicalAddress(p); lists[i]=gpu(ORDERS); listp[i]=MmGetPhysicalAddress(lists[i]); gvb[i]=gpu((MAXGV+12000)*sizeof(GV)); gvp[i]=MmGetPhysicalAddress(gvb[i]); rect[i]=gpu(4096); }
	{ u32* p=gpu(4096); memcpy(p,points_v,sizeof points_v); vcode=MmGetPhysicalAddress(p); p=gpu(4096); memcpy(p,points_f,sizeof points_f); fcode=MmGetPhysicalAddress(p); p=gpu(4096); memset(p,255,4096); white=MmGetPhysicalAddress(p); }
	textures_new(); }

static void put(float x,float y,float iz,float u,float v,u32 c) { if (ngv<MAXGV) { GV* g_=gv+ngv++; g_->x=x; g_->y=y; g_->iz=iz; g_->u=u; g_->v=v; g_->c=c; } }
typedef struct { int first,n; Strip s; } Run; static Run run_[MAXSTRIP+8]; static int nrun,apart; /* runs before "apart" take no more strips */
static void one(const Strip* s) { const Point* p=point+s->first; int first=ngv; for (int i=2;i<s->n;i++) { const Point* a=p+i-2,*b=p+i-1,*c=p+i; if (!(a->z>0&&b->z>0&&c->z>0)) continue; put(a->x,a->y,a->z,a->u,a->v,a->c); put(b->x,b->y,b->z,b->u,b->v,b->c); put(c->x,c->y,c->z,c->u,c->v,c->c); }
	if (ngv==first) return; int w=!s->glass&&s->write; if (nrun>apart) { Run* r=run_+nrun-1; if (r->s.tex==s->tex&&r->s.clamp==s->clamp&&r->s.blend==s->blend&&(!r->s.glass&&r->s.write)==w&&r->s.fog==s->fog) { r->n+=ngv-first; return; } }
	run_[nrun].first=first; run_[nrun].n=ngv-first; run_[nrun].s=*s; nrun++; }
static int l_tex,l_blend,l_write,l_fog; static void forget(void) { l_tex=l_blend=l_write=l_fog=-1; }
static void draw_runs(int a,int b) { for (int i=a;i<b;i++) { const Strip* s=&run_[i].s; int t=s->tex?(int)((s->tex&0xffff)*2+s->clamp):-2;
		if (t!=l_tex) { l_tex=t; if (s->tex) { const Tex* x=&tex[s->tex&0xffff]; bind(x->at[x->side],x->w,x->h,s->clamp); } else bind(white,32,32,0); }
		if (s->blend!=l_blend) { l_blend=s->blend; blendstate(l_blend); }
		int w=!s->glass&&s->write; if (w!=l_write) { l_write=w; zstate(1,w); }
		int f=s->fog&&fog_to>fog_from; if (f!=l_fog) { l_fog=f; hazestate(f); }
		triangles(run_[i].first,run_[i].n); } }
static u32 order[MAXSTRIP];
static int farther(const void* a,const void* b) { u32 i=*(const u32*)a,j=*(const u32*)b; float p=strip_[i].far_,q=strip_[j].far_; return p<q?-1:p>q?1:i<j?-1:1; }
static void square(float x0,float y0,float x1,float y1,float iz,u32 c) { put(x0,y0,iz,0,0,c); put(x1,y0,iz,0,0,c); put(x0,y1,iz,0,0,c); put(x1,y0,iz,0,0,c); put(x1,y1,iz,0,0,c); put(x0,y1,iz,0,0,c); }
static void plain(void) { bind(white,32,32,0); hazestate(0); forget(); }
/* the start of a list: all black, depth "far", nothing counted */
static void begin_(void) { seg=frame%3; cb=lists[seg]; gv=gvb[seg]; ngv=0; fixed(); u32 v[3]={SW,0,DEEP}; regs(0x2000,3,v); REG(0x2208,4);
	window(0,0,SW,SH); screen_of(SW,SH); plain(); blendstate(0); stencil_(0,255,255); depth(0,1,1,7,1); square(0,0,SW,SH,0,0x000000ff); triangles(0,6); }
static void draw_picture(float zoom_) { (void)zoom_; begin_(); nrun=0; apart=0;
	/* pictures that changed go to the other of their two places: the chip may still be reading the one before */
	for (int i=0;i<NTEX;i++) if (tex[i].dirty) picture_up(&tex[i]);
	int ng=0; for (u32 i=0;i<nstrip;i++) if (strip_[i].glass) order[ng++]=i; else if (strip_[i].shadowed) one(strip_+i);
	int a=nrun; int sv=ngv; for (int i=0;i<nsh;i++) put(sh_[i][0],sh_[i][1],sh_[i][2],0,0,0x000000ff); int ns=ngv-sv; int full=ngv; square(-20,-20,660,500,1,135);
	apart=a; for (u32 i=0;i<nstrip;i++) if (!strip_[i].glass&&!strip_[i].shadowed) one(strip_+i);
	apart=nrun; qsort(order,ng,4,farther); for (int i=0;i<ng;i++) one(strip_+order[i]);
	window((SW-W)/2,0,W,H); screen_of(640,480); forget(); draw_runs(0,a);
	/* shadows, as the Dreamcast makes them: each is a closed solid of 12 triangles. A place is inside one if an odd number of its faces are nearer than what is there
	   (bit 1 turns over with each such face, whichever way the face looks), and in shadow if it is inside any of them (that is then kept in bit 2). Those places are darkened to 135/255 */
	if (ns) { plain(); blendstate(0); REG(0x2104,0);
		for (int i=0;i+36<=ns;i+=36) { stencil_(0,255,1); depth(1,0,1,7,5); triangles(sv+i,36); stencil_(2,1,3); depth(0,0,1,5,2); triangles(sv+i,36); }
		REG(0x2104,15); stencil_(0,2,0); depth(0,0,1,5,0); blendstate(3); triangles(full,6); }
	forget(); draw_runs(a,nrun); }
/* the finished list goes to the chip, and its picture on the screen as soon as the chip has finished it. Never more than one whole picture ahead of the chip */
static void present(void) { copy_(fb_[seg]); frame++; *cb++=PKT(0x58,3); *cb++=0x14; *cb++=donep|2; *cb++=frame; if (cb-lists[seg]>ORDERS/4) { DbgPrint("LIST TOO LONG\n"); for (;;) nap(100000); }
	if (RING-ringat<128) while (ringat) ring_(2u<<30); BARRIER; ring_(PKT(0x3F,2)); ring_(listp[seg]); ring_(cb-lists[seg]);
	{ u32 v=screenv[seg],fmt=6,zero=0,w=SW,h=SH; static u32 a[64],b[4],d[6]; d[0]=2|2<<10|2<<13|2<<16|(u32)((SW+31)/32)<<22|1u<<31; d[1]=6|2<<6|fb_[seg]; d[2]=(SW-1)|(SH-1)<<13; d[3]=(0|1<<3|2<<6|3<<9)<<1|1<<19|1<<21; d[4]=0; d[5]=1<<9; swap_(ring+ringat,d,b,a,b,&v,&fmt,&zero,&w,&h); ringat+=64; } go(); while ((i32)(frame-1-*done)>0) nap(100); }
#ifndef DUMP
static void p_show(void) { static u32 last; present(); while (p_vblanks()==last) nap(500); last=p_vblanks(); }
#else
/* for the video (run/check_x360.py): the game counts pictures. Each one carries, in the black at its left, its number, its 800 sound values and at the end the result,
   one byte to a colour of a point; the computer reads them from the emulator's picture. Each picture stays long enough to be seen */
static void p_show(void) { }
static void grab(void) { }
static void stamp(const s16* s,int end) { static u8 b[9+3200+240+3]; static u32 n; b[0]=0xA5; b[1]=0x5A; b[2]=0xC3; b[3]=n>>16; b[4]=n>>8; b[5]=n; b[6]=end; b[7]=ntold; b[8]=0; n++;
	for (int i=0;i<1600;i++) { int x=s?s[i]:0; b[9+i*2]=x; b[9+i*2+1]=x>>8; } memcpy(b+3209,told_,240);
	window(0,0,SW,SH); screen_of(SW,SH); plain(); blendstate(0); zstate(0,0); int first=ngv; for (int i=0;i<1150;i++) { float x=i%160,y=i/160; u32 c=(u32)b[i*3]<<24|(u32)b[i*3+1]<<16|(u32)b[i*3+2]<<8|255; GV* g_=gv+ngv; float px[6]={x,x+1,x,x+1,x+1,x},py[6]={y,y,y+1,y,y+1,y+1}; for (int k=0;k<6;k++) { g_[k].x=px[k]; g_[k].y=py[k]; g_[k].iz=1; g_[k].u=0; g_[k].v=0; g_[k].c=c; } ngv+=6; }
	triangles(first,ngv-first); present(); while ((i32)(frame-*done)>0) nap(100); nap(HOLD*1000); }
static void p_dump_sound(const s16* s,int samples) { (void)samples; stamp(s,0); }
static void p_end(void) { for (;;) { begin_(); stamp(0,1); } }
#endif
