/* ps4.h : the PlayStation 4's way to do what base.h and the Dreamcast's chips do, under the same names, so that scenes.h needs no change.
   The processor turns and lights every point, as the Dreamcast's does; the graphics chip draws the triangles with their depth, so pictures on them lie right.
   One picture is kept as a list and drawn in this order: solid things that take shadows, the shadows, the other solid things, then the see-through things from far to near (the Dreamcast's chip sorts those itself).
   Made by derive.py from ps4sys.h, the Switch's lists and textures, and ps4gpu.h. */
#include "ps4sys.h"
#include "chips.h"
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
typedef struct { int w,h,alpha; u16* px; u32* seen; u32 d[8]; } Tex; static Tex tex[NTEX];
static void picture_of(u32* d,const void* p,int w,int h);
static void tex_new(int i,int w,int h,int alpha) { Tex* t=tex+i; t->w=w; t->h=h; t->alpha=alpha; t->px=calloc(w*h,2); t->seen=chipmem(w*h*4); picture_of(t->d,t->seen,w,h); }
static void textures_new(void) { for (int i=0;i<4;i++) tex_new(i,256,256,0); tex_new(4,256,256,0); for (int i=8;i<20;i++) tex_new(i,256,256,0); tex_new(20,128,128,1); tex_new(21,128,128,1); tex_new(22,64,128,1); tex_new(23,64,128,1); for (int i=24;i<28;i++) tex_new(i,256,256,0); tex_new(28,128,128,1); tex_new(29,128,128,1); tex_new(30,128,128,1); }
static u16* pixels(u32 place) { return tex[place/0x8000u].px; }
static void put16(u32 place,int x,int y,u32 c) { Tex* t=tex+place/0x8000u; t->px[y*t->w+x]=c; }
static void changed(u32 place,int y0,int rows) { Tex* t=tex+place/0x8000u; const u16* s=t->px+y0*t->w; u32* d=t->seen+y0*t->w; /* the chip reads 8 bits a color */
	if (!t->alpha) for (int i=0;i<rows*t->w;i++) { u32 c=s[i],r=c>>11,g=c>>5&63,b=c&31; d[i]=(r<<3|r>>2)|(g<<2|g>>4)<<8|(b<<3|b>>2)<<16|0xff000000u; }
	else for (int i=0;i<rows*t->w;i++) { u32 c=s[i]; d[i]=(c>>8&15)*17|(c>>4&15)*17<<8|(c&15)*17<<16|(c>>12)*17<<24; } }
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
/* The picture is the Dreamcast's 640 by 480 shape, drawn with 1440 by 1080 points in the middle of the PlayStation 4's 1920 by 1080.
   Orders to the graphics chip are written as it reads them (PM4), for two pictures in turn. */
#define SW 1920
#define SH 1080
#define W 1440
#define H 1080
typedef struct { float x,y,iz,u,v; u32 c,none0,none1; } GV; /* two lines of 16 bytes */
#define MAXGV (MAXPOINT*3+MAXSHADOW+64)
#define ORDERS (8<<20)
#define PARTS (16<<20)
static GV* gv; static int ngv; static GV* gv_[2]; static u32* list_[2]; static u8* part_[2]; static u8 *pa_,*pend_; static u32* cb; static volatile u32* done; static u32 frame; static int tv; static void* outs[2]; static u8 *depth_,*stencil_;
static u64 code_v,code_f;
#define PKT3(op,n) (3u<<30|(u32)((n)-1)<<16|(op)<<8)
#define CX1(r,v) (*cb++=PKT3(0x69,2),*cb++=(r),*cb++=(v))
#define SH2(r,p) (*cb++=PKT3(0x76,3),*cb++=(r),*cb++=(u32)(u64)(p),*cb++=(u64)(p)>>32)
static void cxn(int r,int n,const u32* v) { *cb++=PKT3(0x69,n+1); *cb++=r; while (n--) *cb++=*v++; }
static inline u32 fl(float f) { union { float f; u32 u; } x; x.f=f; return x.u; }
static void* part_room(int n) { u8* r=pa_; pa_+=(n+255)&~255; if (pa_>pend_) for (;;) sceKernelUsleep(100000); return r; }
static void settle(void) { *cb++=PKT3(0x46,1); *cb++=0x16|7<<8; *cb++=PKT3(0x58,6); *cb++=0x2E004040|1<<22|1<<23; *cb++=~0u; *cb++=0xFF; *cb++=0; *cb++=0; *cb++=10; }
typedef struct { u32 w[4]; } D4;
typedef struct { D4 v,f,s,pad; u32 tex[8]; } Table;
static D4 desc(const void* p,int stride,u32 n) { D4 d={{(u32)(u64)p,(u32)((u64)p>>32)|(u32)stride<<16,n,4|5<<3|6<<6|7<<9|7<<12|14u<<15}}; return d; }
static const D4 REPEAT={{0,0xFFFu<<12,1<<20|1<<22,0}},EDGE={{2|2<<3|2<<6,0xFFFu<<12,1<<20|1<<22,0}}; /* smooth reading, no smaller versions */
static void picture_of(u32* d,const void* p,int w,int h) { u64 a=(u64)p>>8; d[0]=(u32)a; d[1]=(u32)(a>>32)|10u<<20; d[2]=(u32)(w-1)|(u32)(h-1)<<14; d[3]=4|5<<3|6<<6|7<<9|8u<<20|9u<<28; d[4]=(u32)(w-1)<<13; d[5]=d[6]=d[7]=0; }

/* stencil: 0 none, 1 clear, 2 count the shadow solids, 3 only where counted */
enum { ST_NONE,ST_CLEAR,ST_COUNT,ST_IN };
static void zstate(int test,int write,int st) { u32 d=2|(write?4:0)|(u32)(test?6:7)<<4;
	if (st==ST_CLEAR) { d|=1|7<<8; CX1(0x10B,3<<4|3<<16); CX1(0x10C,0x01FFFF00); CX1(0x10D,0x01FFFF00); }
	if (st==ST_COUNT) { d|=1|1<<7|7<<8|7<<20; CX1(0x10B,8<<4|9<<16); CX1(0x10C,0x01FFFF00); CX1(0x10D,0x01FFFF00); }
	if (st==ST_IN) { d=1|5<<8|7<<4; CX1(0x10B,0); CX1(0x10C,0x0100FF00); CX1(0x10D,0x0100FF00); }
	CX1(0x200,d); }
/* blend: BL_NONE, BL_ALPHA, BL_ADD, and 3: what is there times alpha (the shadows) */
static void blendstate(int b) { static const u32 v[4]={0,4|5<<8|4<<16|5<<24|1<<30,4|1<<8|4<<16|1<<24|1<<30,0|4<<8|0<<16|4<<24|1<<30}; CX1(0x1E0,v[b]); }
static void programs(void) { const Chip* c=&CHIP[POINT_V]; void* p=chipmem(c->n+256); memcpy(p,c->code,c->n); code_v=(u64)p; c=&CHIP[POINT_F]; p=chipmem(c->n+256); memcpy(p,c->code,c->n); code_f=(u64)p; }
static void bind_programs(void) { const Chip* c=&CHIP[POINT_V]; *cb++=PKT3(0x79,2); *cb++=0x242; *cb++=4; /* triangles, three points each */ *cb++=PKT3(0x76,5); *cb++=0x48; *cb++=(u32)(code_v>>8); *cb++=(u32)(code_v>>40); *cb++=c->r1|1<<21; *cb++=2<<1; CX1(0x1B1,1<<1); CX1(0x1C3,4); CX1(0x207,0); CX1(0x1B6,2); *cb++=PKT3(0x69,3); *cb++=0x191; *cb++=0; *cb++=1;
	c=&CHIP[POINT_F]; *cb++=PKT3(0x76,5); *cb++=8; *cb++=(u32)(code_f>>8); *cb++=(u32)(code_f>>40); *cb++=c->r1|1<<21; *cb++=2<<1; CX1(0x1C4,0); CX1(0x1C5,4); *cb++=PKT3(0x69,3); *cb++=0x1B3; *cb++=c->ena; *cb++=c->addr; CX1(0x1B8,0); CX1(0x203,1<<4); CX1(0x08F,15); }
static void window(float x,float y,float w,float h) { u32 v[6]={fl(w*.5f),fl(x+w*.5f),fl(h*-.5f),fl(y+h*.5f),fl(1),0}; cxn(0x10F,6,v); u32 s[2]={(u32)x|(u32)y<<16|1u<<31,(u32)(x+w)|(u32)(y+h)<<16}; cxn(0x94,2,s); }
static void target(const void* p) { u32 v[11]={(u32)((u64)p>>8),SW/8-1,SW*SH/64-1,0,10<<2|1<<15,8|8<<5}; cxn(0x318,11,v); *cb++=0xC0001000; *cb++=(u32)SW|(u32)SH<<16; u32 s[2]={0,(u32)SW|(u32)SH<<16}; cxn(0x0C,2,s); s[0]=1u<<31; cxn(0x81,2,s); cxn(0x90,2,s);
	u32 z=(u64)depth_>>8,st=(u64)stencil_>>8; u32 d[8]={3|5<<20,1|5<<20,z,st,z,st,(u32)(SW/8-1)|(u32)((SH+8)/8-1)<<11,SW*(SH+8)/64-1}; cxn(0x10,8,d); CX1(2,0); CX1(5,0); CX1(0xF,2<<4|12<<8); CX1(0x2AF,0); *cb++=0xC0001000; *cb++=(u32)SW|(u32)SH<<16; }
static void fixed(void) { *cb++=PKT3(0x2F,1); *cb++=1; u32 v[2]={fl(0),fl(1)}; cxn(0xB4,2,v); CX1(0,0); CX1(2,0); CX1(3,0); CX1(4,0); CX1(0x202,0xCC<<16|1<<4); CX1(0x204,1<<19|1<<24); CX1(0x205,0); CX1(0x206,0x43F); CX1(0x2D5,0); CX1(0x292,2); CX1(0x2F8,0); CX1(0x2A1,0); CX1(0x2A5,0); CX1(0x08E,15); }
/* one call: these points, this picture or none, with or without haze */
static void draw_(int first,int n,const u32* tex,int edge,float to,float per,u32 rgb) { if (n<1) return; Table* t=part_room(sizeof(Table)+64); float* k=(float*)(t+1); k[0]=tex?1:0; k[1]=to; k[2]=per; k[3]=0; k[4]=(rgb>>16&255)/255.f; k[5]=(rgb>>8&255)/255.f; k[6]=(rgb&255)/255.f; k[7]=0;
	t->v=desc(gv+first,16,n*2); t->f=desc(k,16,2); t->s=edge?EDGE:REPEAT; if (tex) memcpy(t->tex,tex,32); else memset(t->tex,0,32); SH2(0x4C,t); SH2(0x0C,t); *cb++=PKT3(0x2D,2); *cb++=n; *cb++=2; *cb++=PKT3(0x2F,1); *cb++=1; }

/* ---- the clock, the files, the sound ---- */
static u32 p_vblanks(void) { u64 s[5]={0}; sceVideoOutGetVblankStatus(tv,s); return (u32)s[0]; }
static u32 p_seconds(void) { return (u32)(sceKernelGetProcessTime()/1000000ull); }
static void p_text(const char* s) { (void)s; }
static int p_read(const char* file,void* to,int n) { int f=sceKernelOpen(file,0,0); if (f<0) return 0; long r=sceKernelRead(f,to,n); sceKernelClose(f); return r==n; }
static void p_write(const char* file,const void* from,int n) { int f=sceKernelOpen(file,0x601,0666); if (f<0) return; sceKernelWrite(f,from,n); sceKernelClose(f); } /* write, make, empty */
static void (*fill_)(s16*,int);
static void* sound_thread(void* x) { static s16 o[2][512]; int h=sceAudioOutOpen(255,0,0,256,48000,1),k=0; for (;;) { fill_(o[k],256); sceAudioOutOutput(h,o[k]); k^=1; } return 0; }
static void p_sound(void (*fill)(s16*,int)) { static void* th; fill_=fill; sceAudioOutInit(); scePthreadCreate(&th,0,sound_thread,0,"sound"); }

#ifdef DUMP
/* for the video (run/check_ps4.py): the game counts pictures, and its sound and its result go to files. Pictures are taken from the emulator, one for each:
   a small square beside the picture, outside its 4 by 3 shape, has a new color every time */
static int dump_=-1;
static void p_dump_sound(const s16* s,int samples) { if (dump_<0) dump_=sceKernelOpen("/data/pm-audio.pcm",0x601,0666); sceKernelWrite(dump_,s,samples*4); }
static void p_end(void) { sceKernelClose(dump_); p_write("/data/pm-end","1",1); for (;;) sceKernelUsleep(100000); }
static void grab(void) { }
#endif
static void start(void) { tv=sceVideoOutOpen(255,0,0,0); for (int i=0;i<2;i++) { outs[i]=chipmem((SW*(SH+8)*4+0xFFFF)&~0xFFFFul); } u32 a[10]; sceVideoOutSetBufferAttribute(a,0x80002200,1,0,SW,SH,SW); sceVideoOutRegisterBuffers(tv,0,outs,2,a); sceVideoOutSetFlipRate(tv,0);
	depth_=chipmem(SW*(SH+8)*4); stencil_=chipmem(SW*(SH+8)*2); for (int i=0;i<2;i++) { gv_[i]=chipmem(sizeof(GV)*MAXGV); list_[i]=ask_memory(ORDERS,0); part_[i]=ask_memory(PARTS,0); } gv=gv_[0]; done=malloc(256); *done=0; programs(); textures_new(); }
static void put(float x,float y,float iz,float u,float v,u32 c) { if (ngv<MAXGV) { GV* g_=gv+ngv++; g_->x=x; g_->y=y; g_->iz=iz; g_->u=u; g_->v=v; g_->c=c>>24|(c>>16&255)<<8|(c>>8&255)<<16|(c&255)<<24; } }
typedef struct { int first,n; Strip s; } Run; static Run run_[MAXSTRIP+8]; static int nrun,apart; /* runs before "apart" take no more strips */
static void one(const Strip* s) { const Point* p=point+s->first; int first=ngv; for (int i=2;i<s->n;i++) { const Point* a=p+i-2,*b=p+i-1,*c=p+i; if (!(a->z>0&&b->z>0&&c->z>0)) continue; put(a->x,a->y,a->z,a->u,a->v,a->c); put(b->x,b->y,b->z,b->u,b->v,b->c); put(c->x,c->y,c->z,c->u,c->v,c->c); }
	if (ngv==first) return; int w=!s->glass&&s->write; if (nrun>apart) { Run* r=run_+nrun-1; if (r->s.tex==s->tex&&r->s.clamp==s->clamp&&r->s.blend==s->blend&&(!r->s.glass&&r->s.write)==w&&r->s.fog==s->fog) { r->n+=ngv-first; return; } }
	run_[nrun].first=first; run_[nrun].n=ngv-first; run_[nrun].s=*s; nrun++; }
static void draw_runs(int a,int b) { int blend=-1,w=-1; for (int i=a;i<b;i++) { const Strip* s=&run_[i].s; int ww=!s->glass&&s->write; if (s->blend!=blend) { blend=s->blend; blendstate(blend); } if (ww!=w) { w=ww; zstate(1,w,ST_NONE); }
	int haze_=s->fog&&fog_to>fog_from; draw_(run_[i].first,run_[i].n,s->tex?tex[s->tex&0xffff].d:0,s->clamp,haze_?fog_to:0,haze_?1/(fog_to-fog_from):0,haze_?fog_rgb:0); } }
static u32 order[MAXSTRIP];
static int farther(const void* a,const void* b) { u32 i=*(const u32*)a,j=*(const u32*)b; float p=strip_[i].far_,q=strip_[j].far_; return p<q?-1:p>q?1:i<j?-1:1; }
static void square(float x0,float y0,float x1,float y1,float iz,u32 c) { put(x0,y0,iz,0,0,c); put(x1,y0,iz,0,0,c); put(x0,y1,iz,0,0,c); put(x1,y0,iz,0,0,c); put(x1,y1,iz,0,0,c); put(x0,y1,iz,0,0,c); }
static void draw_picture(float zoom_) { (void)zoom_; int seg=frame&1; gv=gv_[seg]; ngv=0; nrun=0; apart=0;
	int clr=ngv; square(-400,-20,1040,500,1,0x000000ff); ((GV*)gv)[0].iz=1; /* clears */
	int ng=0; for (u32 i=0;i<nstrip;i++) if (strip_[i].glass) order[ng++]=i; else if (strip_[i].shadowed) one(strip_+i);
	int a=nrun; int sv=ngv; for (int i=0;i<nsh;i++) put(sh_[i][0],sh_[i][1],sh_[i][2],0,0,0x000000ff); int ns=ngv-sv; int full=ngv; square(-20,-20,660,500,1,135);
	apart=a; for (u32 i=0;i<nstrip;i++) if (!strip_[i].glass&&!strip_[i].shadowed) one(strip_+i);
	apart=nrun; qsort(order,ng,4,farther); for (int i=0;i<ng;i++) one(strip_+order[i]);
	cb=list_[seg]; pa_=part_[seg]; pend_=pa_+PARTS; cb+=sceGnmDrawInitDefaultHardwareState350(cb,0x100); fixed(); target(outs[seg]); bind_programs();
	window(0,0,SW,SH); blendstate(0); zstate(0,1,ST_CLEAR); /* black all over, depth "far", nothing counted: the square's depth is made 0 by the window's */
	u32 z0[2]={fl(0),0}; cxn(0x113,2,z0); draw_(clr,6,0,0,0,0,0); u32 z1[2]={fl(1),0}; cxn(0x113,2,z1);
#ifdef DUMP
	{ int m=ngv; square(2,2,30,30,1,(frame+1)<<8|255); zstate(0,0,ST_NONE); draw_(m,6,0,0,0,0,0); }
#endif
	window((SW-W)/2,0,W,H); draw_runs(0,a);
	/* shadows, as the Dreamcast makes them with closed solids: faces that look one way count up, the others down, where they are nearer than what is there; where the count is not nothing the place is darkened to 135/255 */
	if (ns) { blendstate(0); CX1(0x08E,0); zstate(1,0,ST_COUNT); draw_(sv,ns,0,0,0,0,0); CX1(0x08E,15); blendstate(3); zstate(0,0,ST_IN); draw_(full,6,0,0,0,0,0); }
	draw_runs(a,nrun);
	u64 d=(u64)done; frame++; settle(); *cb++=PKT3(0x47,5); *cb++=0x14|5<<8; *cb++=(u32)d; *cb++=(u32)(d>>32)|1u<<29; *cb++=frame; *cb++=0; *cb++=0xC03E1000; *cb++=0x68750777; memset(cb,0,62*4); cb+=62; }
/* the picture goes on the screen at the next picture change after the chip has finished it. Never more than one whole picture ahead of the chip */
static void p_show(void) { int seg=(frame-1)&1; while (sceVideoOutIsFlipPending(tv)>0) sceKernelUsleep(200); const u32* l[1]={list_[seg]}; u32 n[1]={(u32)((u8*)cb-(u8*)list_[seg])}; sceGnmSubmitAndFlipCommandBuffers(1,l,n,0,0,tv,seg,1,frame); sceGnmSubmitDone(); while ((int32_t)(frame-*done)>0) sceKernelUsleep(100); }
