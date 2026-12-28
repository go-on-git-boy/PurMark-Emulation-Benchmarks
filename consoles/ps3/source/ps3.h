/* ps3.h : the PlayStation 3's way to do what base.h and the Dreamcast's chips do, under the same names, so that scenes.h needs no change.
   The processor turns and lights every point, as the Dreamcast's does; the graphics chip draws the triangles with their depth, so pictures on them lie right.
   One picture is kept as a list and drawn in this order: solid things that take shadows, the shadows, the other solid things, then the see-through things from far to near (the Dreamcast's chip sorts those itself).
   Made by derive.py from ps3sys.h, the Switch's lists and textures, and ps3gpu.h. */
#include "ps3sys.h"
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
typedef struct { int w,h,alpha; u16* px; int dirty,side; u32 at[2]; } Tex; static Tex tex[NTEX];
static u32 chipmem(u32 n);
static void tex_new(int i,int w,int h,int alpha) { Tex* t=tex+i; t->w=w; t->h=h; t->alpha=alpha; t->px=calloc(w*h,2); for (int k=0;k<2;k++) t->at[k]=chipmem(w*h*4); t->dirty=1; }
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
/* The picture is the Dreamcast's 640 by 480 shape, drawn with 960 by 720 points in the middle of the PlayStation 3's 1280 by 720.
   Orders to the graphics chip are written as it reads them (a number for the setting, then its values), for two pictures in turn. */
#define SW 1280
#define SH 720
#define W 960
#define H 720
#define PITCH (SW*4)
typedef struct { float x,y,iz,u,v; u32 c; } GV;
#define MAXGV 400000
#define PARTB (2<<20)
#define IOB (32<<20)
static GV* gv; static int ngv;
static u8* io; static struct { U32 begin,end,current,callback; } cx; static U32* cb; static volatile U32* ctl; static int part_; static U32 frame;
static U32 local,lused,bufs[2],deep;
#define LOCAL(o) PTR(local+(o))
static U32 chipmem(U32 n) { U32 r=(lused+127)&~127u; lused=r+n; return r; } /* gives a place as the chip counts it */
#define M1(r,v) (*cb++=1<<18|(r),*cb++=(v))
#define M2(r,a,b) (*cb++=2<<18|(r),*cb++=(a),*cb++=(b))
static inline U32 fl(float f) { union { float f; U32 u; } x; x.f=f; return x.u; }
static void konst(int at,const float* f,int n) { while (n) { int k=n>7?7:n; *cb++=(1+k*4)<<18|0x1EFC; *cb++=at; memcpy(cb,f,k*16); cb+=k*4; f+=k*4; n-=k; at+=k; } }
/* a picture's points next to each other in a square of squares, as the chip reads them best and can repeat them */
static U32 swiz(int x,int y,int lw,int lh) { U32 r=0; int at=0; for (int b=0;b<lw||b<lh;b++) { if (b<lw) r|=(U32)(x>>b&1)<<at++; if (b<lh) r|=(U32)(y>>b&1)<<at++; } return r; }
static void picture_up(Tex* t) { int lw=31-__builtin_clz(t->w),lh=31-__builtin_clz(t->h); t->side^=1; U32* d=LOCAL(t->at[t->side]); static U32 col[256]; for (int x=0;x<t->w;x++) col[x]=swiz(x,0,lw,lh);
	for (int y=0;y<t->h;y++) { U32 row=swiz(0,y,lw,lh); const u16* s=t->px+y*t->w;
		if (!t->alpha) for (int x=0;x<t->w;x++) { u32 c=s[x],r=c>>11,g=c>>5&63,b=c&31; d[row|col[x]]=0xff000000u|(r<<3|r>>2)<<16|(g<<2|g>>4)<<8|(b<<3|b>>2); }
		else for (int x=0;x<t->w;x++) { u32 c=s[x]; d[row|col[x]]=(c>>12)*17<<24|(c>>8&15)*17<<16|(c>>4&15)*17<<8|(c&15)*17; } }
	t->dirty=0; }
static void bind(const Tex* t,int edge) { int w=t->w,h=t->h; *cb++=8<<18|0x1A00; *cb++=t->at[t->side]; *cb++=1|8|2<<4|0x85<<8|1<<16; *cb++=edge?3|3<<8|3<<16:1|1<<8|1<<16; *cb++=1u<<31; *cb++=0xAAE4; *cb++=2<<24|2<<16|0x2000; *cb++=(U32)w<<16|h; *cb++=0; M1(0x1840,1<<20); }
static void window(int X,int Y,int w,int h) { M2(0xA00,(U32)w<<16|X,(U32)h<<16|Y); M2(0x8C0,(U32)w<<16|X,(U32)h<<16|Y); *cb++=8<<18|0xA20; *cb++=fl(X+w*.5f); *cb++=fl(Y+h*.5f); *cb++=fl(0); *cb++=0; *cb++=fl(w*.5f); *cb++=fl(h*-.5f); *cb++=fl(1); *cb++=0; }
static void target(U32 at) { M2(0x200,(U32)SW<<16,(U32)SH<<16); *cb++=6<<18|0x208; *cb++=8|2<<5|1<<8; *cb++=PITCH; *cb++=at; *cb++=deep; *cb++=at; *cb++=PITCH; M1(0x22C,PITCH); M1(0x220,1); M1(0x1D88,SH|1<<16); }
static U32 fpat,white;
static void attr(int i,int type,int size,U32 at) { M1(0x1740+i*4,type|size<<4|sizeof(GV)<<8); M1(0x1680+i*4,at); }
/* everything that stays as it is for a whole picture */
static void fixed(void) { M1(0x324,0x01010101); M1(0x320,0x8006|0x8006u<<16); M2(0x308,0x206,0); M1(0x304,0); M1(0x310,0); M1(0x328,0); M1(0x348,0); M1(0x32C,0xFF); M1(0x34C,0xFF); M1(0x183C,0); M1(0x300,0); M1(0x1FD8,1);
	M1(0x1E9C,0); for (int i=0;i<(int)(sizeof pointvp/16);i++) { *cb++=4<<18|0xB80; memcpy(cb,pointvp+i*4,16); cb+=4; }
	M1(0x1EA0,0); M2(0x1FF0,7,1|7<<14); M1(0x08E4,fpat|1); M1(0x1D60,0x440|(U32)pointregs<<24);
	for (int i=3;i<16;i++) M1(0x1740+i*4,2); U32 at=(U32)((u8*)gv-io)|1u<<31; attr(0,2,3,at); attr(1,2,2,at+12); attr(2,4,4,at+20);
	static const float k[8]={1/320.f,-1/240.f,-1,1, 1/128.f,1e-6f,0,0}; konst(0,k,2); }
static void zstate(int test,int write) { M1(0xA74,1); M1(0xA6C,test?0x206:0x207); M1(0xA70,write); }
static void blendstate(int b) { M1(0x310,b!=0); if (b) { U32 s=b==3?0:0x302,d=b==1?0x303:b==2?1:0x302; M2(0x314,s|s<<16,d|d<<16); } } /* none, see-through, adding, 3: what is there times alpha (the shadows) */
static void hazestate(int on) { float k[8]={1,0,0,0, 0,0,0,0}; if (on) { k[0]=fog_to/(fog_to-fog_from); k[1]=1/(fog_to-fog_from); k[4]=(fog_rgb>>16&255)/255.f; k[5]=(fog_rgb>>8&255)/255.f; k[6]=(fog_rgb&255)/255.f; } konst(2,k,2); }
static void triangles(int first,int n) { if (n<1) return; M1(0x1714,0); M1(0x1808,5); while (n) { int k=(n+255)/256; if (k>500) k=500; *cb++=0x40000000|k<<18|0x1814; for (;k--;) { int c=n>256?256:n; *cb++=(U32)(c-1)<<24|first; first+=c; n-=c; } } M1(0x1808,0); }

/* ---- the clock, the files, the sound ---- */
static u32 p_vblanks(void) { return (u32)cellGcmGetVBlankCount(); }
static u32 p_seconds(void) { return (u32)(ticks()/79800000ull); }
static void p_text(const char* s) { say(s); say("\n"); }
static int f_open(const char* file,int how) { static int fd; return sc8(801,(long)file,how,(long)&fd,0666,0,0)?-1:fd; }
static void f_write(int f,const void* from,int n) { static U64 done; sc8(803,f,(long)from,n,(long)&done,0,0); }
static int p_read(const char* file,void* to,int n) { static U64 done; int f=f_open(file,0); if (f<0) return 0; done=0; sc8(802,f,(long)to,n,(long)&done,0,0); sc8(804,f,0,0,0,0,0); return done==(U64)n; }
static void p_write(const char* file,const void* from,int n) { int f=f_open(file,01|0100|01000); if (f<0) return; f_write(f,from,n); sc8(804,f,0,0,0,0,0); } /* write, make, empty */
static void (*fill_)(s16*,int); static U32 port[8];
/* a thread of its own keeps the system's ring of 16 parts filled half way */
static void sound_thread(U64 x) { volatile U64* rd=PTR(port[0]); float* ring=PTR(port[7]); static s16 s[512]; U32 last=*rd,played=0,given=1; (void)x;
	for (;;) { U32 r=*rd; played+=(r-last)&15; last=r; if (given<played+1) given=played+1; while (given<played+9) { float* o=ring+(given&15)*512; fill_(s,256); for (int i=0;i<512;i++) o[i]=s[i]*(1/32768.f); given++; } rest(1500); } }
static void p_sound(void (*fill)(s16*,int)) { static U64 p[4]={2,16,0,0},id; U32 n=0; fill_=fill; *(float*)&p[3]=1; cellAudioInit(); cellAudioPortOpen(p,&n); cellAudioGetPortConfig(n,port); cellAudioPortStart(n); sys_ppu_thread_create(&id,fnaddr(sound_thread),0,500,0x10000,0,"sound"); }

#ifdef DUMP
/* for the video (run/check_ps3.py): the game counts pictures, and writes each of them, its sound and its result to files */
static int dump_=-1,video_=-1;
static void p_dump_sound(const s16* s,int samples) { if (dump_<0) dump_=f_open("/dev_hdd0/tmp/pm-audio.pcm",01|0100|01000); f_write(dump_,s,samples*4); }
static void p_end(void) { sc8(804,dump_,0,0,0,0,0); sc8(804,video_,0,0,0,0,0); p_write("/dev_hdd0/tmp/pm-end","1",1); for (;;) rest(100000); }
/* the finished picture is read back from the chip's memory, once the chip is done with it */
static void grab(void) { static u8 line[W*3]; if (video_<0) video_=f_open("/dev_hdd0/tmp/pm-video.rgb",01|0100|01000); while ((i32)(frame-ctl[2])>0) rest(100);
	const u32* s=LOCAL(bufs[(frame-1)&1]); for (int y=0;y<H;y++) { const u32* p=s+y*SW+(SW-W)/2; for (int x=0;x<W;x++) { u32 c=p[x]; line[x*3]=c>>16; line[x*3+1]=c>>8; line[x*3+2]=c; } f_write(video_,line,sizeof line); } }
#endif

static void start(void) { io=pages(IOB); static U32 c; _cellGcmInitBody(&c,0x80000,IOB,ADR(io)); static U32 cf[6]; cellGcmGetConfiguration(cf); local=cf[0]; ctl=PTR(cellGcmGetControlRegister());
	static U8 v[16]; v[0]=2; *(U32*)(v+12)=PITCH; cellVideoOutConfigure(0,v,0,0); for (int i=0;i<2;i++) { bufs[i]=chipmem((PITCH*SH+0xFFFF)&~0xFFFF); cellGcmSetDisplayBuffer(i,bufs[i],PITCH,SW,SH); } lused=(lused+0xFFFF)&~0xFFFF; deep=chipmem(PITCH*SH); cellGcmSetFlipMode(2); memset(LOCAL(bufs[0]),0,lused);
	fpat=chipmem(sizeof pointfp); memcpy(LOCAL(fpat),pointfp,sizeof pointfp); white=chipmem(64); memset(LOCAL(white),255,64);
	/* from the system's own orders over to ours */
	{ U32* s=PTR(c); U32* q=PTR(s[2]); cx.begin=ADR(io); cx.end=ADR(io+IOB); *q=0x20000000|4096; } cb=(U32*)(io+4096); textures_new(); }
static void put(float x,float y,float iz,float u,float v,u32 c) { if (ngv<MAXGV) { GV* g_=gv+ngv++; g_->x=x; g_->y=y; g_->iz=iz; g_->u=u; g_->v=v; g_->c=c; } }
typedef struct { int first,n; Strip s; } Run; static Run run_[MAXSTRIP+8]; static int nrun,apart; /* runs before "apart" take no more strips */
static void one(const Strip* s) { const Point* p=point+s->first; int first=ngv; for (int i=2;i<s->n;i++) { const Point* a=p+i-2,*b=p+i-1,*c=p+i; if (!(a->z>0&&b->z>0&&c->z>0)) continue; put(a->x,a->y,a->z,a->u,a->v,a->c); put(b->x,b->y,b->z,b->u,b->v,b->c); put(c->x,c->y,c->z,c->u,c->v,c->c); }
	if (ngv==first) return; int w=!s->glass&&s->write; if (nrun>apart) { Run* r=run_+nrun-1; if (r->s.tex==s->tex&&r->s.clamp==s->clamp&&r->s.blend==s->blend&&(!r->s.glass&&r->s.write)==w&&r->s.fog==s->fog) { r->n+=ngv-first; return; } }
	run_[nrun].first=first; run_[nrun].n=ngv-first; run_[nrun].s=*s; nrun++; }
static int l_tex,l_blend,l_write,l_fog; static void forget(void) { l_tex=l_blend=l_write=l_fog=-1; }
static void draw_runs(int a,int b) { for (int i=a;i<b;i++) { const Strip* s=&run_[i].s; int t=s->tex?(int)((s->tex&0xffff)*2+s->clamp):-2;
		if (t!=l_tex) { l_tex=t; if (s->tex) bind(&tex[s->tex&0xffff],s->clamp); else { static Tex one_={4,4}; one_.at[0]=white; bind(&one_,0); } }
		if (s->blend!=l_blend) { l_blend=s->blend; blendstate(l_blend); }
		int w=!s->glass&&s->write; if (w!=l_write) { l_write=w; zstate(1,w); }
		int f=s->fog&&fog_to>fog_from; if (f!=l_fog) { l_fog=f; hazestate(f); }
		triangles(run_[i].first,run_[i].n); } }
static u32 order[MAXSTRIP];
static int farther(const void* a,const void* b) { u32 i=*(const u32*)a,j=*(const u32*)b; float p=strip_[i].far_,q=strip_[j].far_; return p<q?-1:p>q?1:i<j?-1:1; }
static void square(float x0,float y0,float x1,float y1,u32 c) { put(x0,y0,1,0,0,c); put(x1,y0,1,0,0,c); put(x0,y1,1,0,0,c); put(x1,y0,1,0,0,c); put(x1,y1,1,0,0,c); put(x0,y1,1,0,0,c); }
static void plain(void) { static Tex one_={4,4}; one_.at[0]=white; bind(&one_,0); hazestate(0); forget(); }
static void draw_picture(float zoom_) { (void)zoom_; int seg=frame&1; gv=(GV*)(io+(8<<20))+seg*MAXGV; ngv=0; nrun=0; apart=0;
	int ng=0; for (u32 i=0;i<nstrip;i++) if (strip_[i].glass) order[ng++]=i; else if (strip_[i].shadowed) one(strip_+i);
	int a=nrun; int sv=ngv; for (int i=0;i<nsh;i++) put(sh_[i][0],sh_[i][1],sh_[i][2],0,0,0x000000ff); int ns=ngv-sv; int full=ngv; square(-20,-20,660,500,135);
	apart=a; for (u32 i=0;i<nstrip;i++) if (!strip_[i].glass&&!strip_[i].shadowed) one(strip_+i);
	apart=nrun; qsort(order,ng,4,farther); for (int i=0;i<ng;i++) one(strip_+order[i]);
	/* pictures that changed go to the other of their two places: the chip may still be reading the one before */
	for (int i=0;i<NTEX;i++) if (tex[i].dirty) picture_up(&tex[i]);
	if (frame) cellGcmSetWaitFlip((cx.current=ADR(cb),&cx)), cb=PTR(cx.current);
	target(bufs[seg]); M1(0x1D9C,0); fixed(); forget();
	window(0,0,SW,SH); M2(0x1D8C,0,0xFF000000); M1(0x1D94,0xF3); /* black all over, depth "far", nothing counted */
	window((SW-W)/2,0,W,H); draw_runs(0,a);
	/* shadows, as the Dreamcast makes them: each is a closed solid of 12 triangles. A place is inside one if an odd number of its faces are nearer than what is there
	   (bit 1 turns over with each such face, whichever way the face looks), and in shadow if it is inside any of them (that is then kept in bit 2). Those places are darkened to 135/255 */
	if (ns) { plain(); blendstate(0); M1(0x324,0); M1(0x328,1);
		for (int i=0;i+36<=ns;i+=36) { M1(0x32C,1); *cb++=3<<18|0x330; *cb++=0x207; *cb++=0; *cb++=0xFF; *cb++=3<<18|0x33C; *cb++=0x1E00; *cb++=0x1E00; *cb++=0x150A; zstate(1,0); triangles(sv+i,36);
			M1(0x32C,3); *cb++=3<<18|0x330; *cb++=0x205; *cb++=2; *cb++=1; *cb++=3<<18|0x33C; *cb++=0x1E00; *cb++=0x1E00; *cb++=0x1E01; zstate(0,0); triangles(sv+i,36); }
		M1(0x324,0x01010101); *cb++=3<<18|0x330; *cb++=0x205; *cb++=0; *cb++=2; *cb++=3<<18|0x33C; *cb++=0x1E00; *cb++=0x1E00; *cb++=0x1E00; blendstate(3); zstate(0,0); triangles(full,6); M1(0x328,0); M1(0x32C,0xFF); }
	forget(); draw_runs(a,nrun); }
/* the picture goes on the screen at the next picture change after the chip has finished it. Never more than one whole picture ahead of the chip */
static void p_show(void) { M1(0x50,++frame); cx.current=ADR(cb); cellGcmSetPrepareFlip(&cx,(frame-1)&1); cb=PTR(cx.current); int h=(part_+1)%3; *cb++=0x20000000|(4096+h*PARTB); SYNC; part_=h; cb=(U32*)(io+4096+h*PARTB); ctl[0]=(U32)((u8*)cb-io); SYNC; while ((i32)(frame-1-ctl[2])>0) rest(100); }
