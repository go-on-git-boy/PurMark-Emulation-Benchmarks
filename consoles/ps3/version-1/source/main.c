/* main.c : the PlayStation 3's own part of the benchmark: the picture chip, the small processors, the sound and the clock. The scenes are in ../four */
#include "sys.h"
#include "maths.h"
#include "ps3.h"
#include "progs.h"
#include "job.h"
#include "spu.h"
#ifndef PART
#define PART -1
#endif
typedef struct { i16 p[4]; U8 n[4]; i16 t[2]; } Vert; typedef struct { Vert* v; int nv; float s,rad; U32 at; } Mesh; typedef struct { float mvp[4][4],lamp[3][3],lcol[3][3],amb[3],env[2][3],solid,fog[2],eye[3]; int kind; U32 fogc; } Draw; typedef struct { float p[4],t[2]; U32 c; } Quad;
#define QCOL(d,s) d=__builtin_bswap32(s)
#define QUADS 512
static inline U32 vbs(void) { return cellGcmGetVBlankCount(); }
#define vb vbs()
#define MIXALLOC(n) be_alloc(n)
#ifndef DBG
#define sayn(a,b)
#endif
enum { SW=P_SW,SH=P_SH,PITCH=SW*4 };
#define SYNC __asm__ volatile("sync":::"memory")

/* ---- memory: ours, and the picture chip's own ---- */
static U8 *heap,*heapend; static void* be_alloc(size_t n) { n=(n+127)&~127ul; if (heap+n>heapend) { size_t k=n>(16<<20)?n:16<<20; heap=ask(k); heapend=heap+k; } U8* r=heap; heap+=n; return r; }
static U32 local,lused; static U32 chipmem(U32 n) { U32 r=(lused+127)&~127u; lused=r+n; return r; } /* gives a place as the chip counts it */
#define LOCAL(o) PTR(local+(o))

/* ---- orders for the picture chip: three parts: one is worked off, one waits, one is written ---- */
#define PARTB (3<<20)
#define QPART (5<<20)
static U8* io; static struct { U32 begin,end,current,callback; } cx; static U32* cb; static volatile U32* ctl; static int seg; static U32 frame;
#define M1(r,v) (*cb++=1<<18|(r),*cb++=(v))
#define M2(r,a,b) (*cb++=2<<18|(r),*cb++=(a),*cb++=(b))
static inline U32 fl(float f) { union { float f; U32 u; } x; x.f=f; return x.u; }
static void kick(void) { SYNC; ctl[0]=(U32)((U8*)cb-io); SYNC; }

/* ---- pictures: the chip wants the points of a square of squares next to each other, and smaller versions behind it ---- */
static U32 gtex[80],nm[32],flatn,white; static U32 zig[TS]; static U32 lv[2][TS*TS],sw[TS*TS];
#define TEXBYTES (TS*TS*4*4/3+16)
#define LG(n) (31-__builtin_clz(n))
static U32 argb(U32 c) { return (c&0xFF00FF00)|(c>>16&255)|(c&255)<<16; }
static void up(U32 at,const U32* d) { U32* to=LOCAL(at); int n=TS; const U32* s=d; for (int l=0;n;l++) { for (int y=0;y<n;y++) { U32 r=zig[y]<<1; const U32* a=s+y*n; for (int x=0;x<n;x++) sw[r|zig[x]]=argb(a[x]); } memcpy(to,sw,n*n*4); to+=n*n; int h=n/2; if (!h) break; U32* o=lv[l&1];
		for (int y=0;y<h;y++) for (int x=0;x<h;x++) { U32 a=s[y*2*n+x*2],b=s[y*2*n+x*2+1],c=s[(y*2+1)*n+x*2],e=s[(y*2+1)*n+x*2+1]; o[y*h+x]=(((a&0xFF00FF)+(b&0xFF00FF)+(c&0xFF00FF)+(e&0xFF00FF))>>2&0xFF00FF)|(((a>>8&0xFF00FF)+(b>>8&0xFF00FF)+(c>>8&0xFF00FF)+(e>>8&0xFF00FF))>>2&0xFF00FF)<<8; } s=o; n=h; } }
static void be_tex(int n,const U32* d,int t) { gtex[n]=chipmem(TEXBYTES); up(gtex[n],d); } static void be_texup(int n,const U32* d) { up(gtex[n],d); } static void be_norm(int t,const U32* d) { nm[t]=chipmem(TEXBYTES); up(nm[t],d); }
static void be_mesh(Mesh* m) { if (!m->nv) return; m->at=chipmem(m->nv*sizeof(Vert)); memcpy(LOCAL(m->at),m->v,m->nv*sizeof(Vert)); }
static void bind(int s,U32 at) { *cb++=8<<18|(0x1A00+s*32); *cb++=at; *cb++=1|8|2<<4|0x85<<8|(U32)(LG(TS)+1)<<16; *cb++=1|1<<8|1<<16; *cb++=1u<<31|(U32)(LG(TS)<<8)<<7|3<<4; *cb++=0xAAE4; *cb++=2<<24|6<<16|0x2000; *cb++=TS<<16|TS; *cb++=0; M1(0x1840+s*4,1<<20); }
static void bindflat(int s,U32 at,int w,int h,int pitch) { *cb++=8<<18|(0x1A00+s*32); *cb++=at; *cb++=1|8|2<<4|0xA5<<8|1<<16; *cb++=3|3<<8|3<<16; *cb++=1u<<31; *cb++=0xAAE4; *cb++=2<<24|2<<16|0x2000; *cb++=w<<16|h; *cb++=0; M1(0x1840+s*4,1<<20|pitch); }

/* ---- the programs of the picture chip ---- */
enum { SOLIDP,FLATP,BRIGHTP,BLURP }; static int prog=-1; static U32 fpat[4];
static const U32* const FP[4]={solidfp,flatfp,brightfp,blurfp}; static const int FPN[4]={sizeof solidfp,sizeof flatfp,sizeof brightfp,sizeof blurfp},FPR[4]={solidregs,flatregs,brightregs,blurregs};
static void konst(int at,const float* f,int n) { while (n) { int k=n>7?7:n; *cb++=(1+k*4)<<18|0x1EFC; *cb++=at; memcpy(cb,f,k*16); cb+=k*4; f+=k*4; n-=k; at+=k; } }
static void attr(int i,int type,int size,int stride,U32 at) { M1(0x1740+i*4,type|size<<4|stride<<8); M1(0x1680+i*4,at); }
static void program(int n) { if (prog==n) return; if (prog<0||(prog!=SOLIDP)!=(n!=SOLIDP)) { M1(0x1EA0,n!=SOLIDP?sizeof solidvp/16:0); M2(0x1FF0,7,n!=SOLIDP?1|0x7F<<14:3|0xFF<<14); } prog=n; M1(0x08E4,fpat[n]|1); M1(0x1D60,0x440|(U32)FPR[n]<<24); }
static void loadvp(const U32* v,int n,int at) { M1(0x1E9C,at); for (int i=0;i<n;i++) { *cb++=4<<18|0xB80; memcpy(cb,v+i*4,16); cb+=4; } }
static void be_state(int t,int mode,int holes,int test,int zw,int r) { bind(0,t<0?white:gtex[t]); if (r!=-2) bind(1,r>=0?nm[r]:flatn); M1(0x310,mode!=0); if (mode) { U32 d=mode==2?1:0x303; M2(0x314,0x302|0x302<<16,d|d<<16); } M1(0x304,holes==1); M1(0xA6C,test?0x203:0x207); M1(0xA70,zw!=0); }
static void strip(int kind,int n) { M1(0x1714,0); M1(0x1710,0); M1(0x1808,kind); int at=0; while (n) { int k=(n+255)/256; if (k>500) k=500; *cb++=0x40000000|k<<18|0x1814; for (;k--;) { int c=n>256?256:n; *cb++=(U32)(c-1)<<24|at; at+=c; n-=c; } } M1(0x1808,0); }
static void sound_feed(void); static void moving(void); static void painted(void);
static void be_draw(const Mesh* m,const Draw* d) { program(SOLIDP); float c[18][4]; memcpy(c,d->mvp,64); static const float side[3]={.3f,.1f,.95f}; for (int i=0;i<3;i++) { for (int k=0;k<3;k++) { c[4+i][k]=d->lamp[i][k]; c[7+i][k]=d->lcol[i][k]; } c[4+i][3]=side[i]; c[7+i][3]=0; c[10][i]=d->amb[i]; c[11][i]=d->env[0][i]; c[12][i]=d->env[1][i]; c[14][i]=d->eye[i]; c[15][i]=(d->fogc>>(i*8)&255)*(1/255.f); }
	c[10][3]=d->kind==2; c[11][3]=c[12][3]=c[14][3]=0; c[15][3]=1; c[13][0]=d->solid; c[13][1]=d->fog[0]; c[13][2]=d->fog[1]; c[13][3]=d->kind==1; c[16][0]=1/4096.f; c[16][1]=255/127.f; c[16][2]=128/127.f; c[16][3]=.5f; c[17][0]=d->kind!=2; c[17][1]=d->kind==1?.12f:1; c[17][2]=c[17][3]=0; konst(0,c[0],18);
	attr(0,5,3,16,m->at); attr(1,4,4,16,m->at+8); attr(2,5,2,16,m->at+12); strip(6,m->nv); }
static U8* qring; static int ringn;
static void be_quads(const Quad* q,int n) { if ((ringn+n)*4*sizeof(Quad)>QPART) return; Quad* d=(Quad*)(qring+seg*QPART)+ringn*4; ringn+=n; memcpy(d,q,n*4*sizeof(Quad)); if (prog<FLATP) program(FLATP); U32 at=(U32)((U8*)d-io)|1u<<31; attr(0,2,4,28,at); attr(1,4,4,28,at+24); attr(2,2,2,28,at+16); strip(8,n*4); }
static void window(int X,int Y,int w,int h) { M2(0xA00,w<<16|X,h<<16|Y); M2(0x8C0,w<<16|X,h<<16|Y); *cb++=8<<18|0xA20; *cb++=fl(X+w*.5f); *cb++=fl(Y+h*.5f); *cb++=fl(.5f); *cb++=0; *cb++=fl(w*.5f); *cb++=fl(h*-.5f); *cb++=fl(.5f); *cb++=0; }
static void be_view(float x,float y,float w,float h) { window(x*SW/P_WIDE,y*SH/448,w*SW/P_WIDE,h*SH/448); }
static void clear(U32 c) { M2(0x1D8C,0xFFFFFF00,0xFF000000|(c&255)<<16|(c&0xFF00)|(c>>16&255)); M1(0x1D94,0xF3); }
static void be_clear(float x,float y,float w,float h,U32 c) { be_view(x,y,w,h); clear(c); }
static U32 screens[2],deep,glows[2]; enum { GW=SW/4,GH=SH/4,GP_=GW*4 };
static void target(U32 at,int w,int h,int pitch) { M2(0x200,w<<16,h<<16); *cb++=6<<18|0x208; *cb++=8|2<<5|1<<8; *cb++=pitch; *cb++=at; *cb++=deep; *cb++=at; *cb++=pitch; M1(0x22C,PITCH); M1(0x220,1); M1(0x1D88,h|1<<16); }
static void fixed(void) { M1(0x324,0x01010101); M1(0x320,0x8006|0x8006u<<16); M2(0x308,0x206,0x60); M1(0xA74,1); M1(0x328,0); M1(0x183C,0); M1(0x300,0); M1(0x1FD8,1); prog=-1; static const float z[4]; for (int i=20;i<26;i++) konst(i,z,1); for (int i=3;i<16;i++) M1(0x1740+i*4,2); }
static void be_begin(int c) { if (frame) { cx.current=ADR(cb); cellGcmSetWaitFlip(&cx); cb=PTR(cx.current); } target(screens[frame&1],SW,SH,PITCH); fixed(); ringn=0; be_view(0,0,P_WIDE,448); M1(0xA70,1); clear(0); if (c) moving(); }
/* light runs over the edges of bright places: a small copy of what is brighter than the limit, made soft twice, on top of the picture */
static void copy(int pr,U32 from,int fw,int fh,int fp,U32 to,float sx,float sy,U32 col) { int w=to?GW:SW,h=to?GH:SH; target(to?to:screens[frame&1],w,h,to?GP_:PITCH); bindflat(0,from,fw,fh,fp); M1(0x310,!to); if (!to) M2(0x314,0x302|0x302<<16,1|1<<16); M1(0x304,0); M1(0xA6C,0x207); M1(0xA70,0); program(pr); window(0,0,w,h);
	static const float at[6]={-1.411765f,1.411765f,-3.294118f,3.294118f,-5.176471f,5.176471f}; float c[6][4]; memset(c,0,sizeof c); if (pr==BRIGHTP) for (int i=0;i<4;i++) { c[i][0]=(i&1?1:-1)/(float)fw; c[i][1]=(i&2?1:-1)/(float)fh; } if (pr==BLURP) for (int i=0;i<6;i++) { c[i][0]=at[i]*sx/fw; c[i][1]=at[i]*sy/fh; } konst(20,c[0],6);
	Quad q[4]; for (int i=0;i<4;i++) { int r=i==1||i==2,b=i>1; q[i].p[0]=r?1:-1; q[i].p[1]=b?-1:1; q[i].p[2]=0; q[i].p[3]=1; q[i].t[0]=r; q[i].t[1]=b; QCOL(q[i].c,col); } be_quads(q,1); }
static void be_glow(int limit,int k) { copy(BRIGHTP,screens[frame&1],SW,SH,PITCH,glows[0],0,0,0xFF000000|limit*0x10101); for (int i=0;i<2;i++) { float s=1+i*1.2f; copy(BLURP,glows[0],GW,GH,GP_,glows[1],s,0,~0u); copy(BLURP,glows[1],GW,GH,GP_,glows[0],0,s,~0u); } copy(FLATP,glows[0],GW,GH,GP_,0,0,0,0x80000000|(U32)k*3*0x10101); fixed(); be_view(0,0,P_WIDE,448); }
/* the picture is done: it goes on the screen at the next picture change after the chip has finished it. Never more than one whole picture ahead of the chip */
static void be_end(void) { painted(); if (frame<4||frame>18) { sayn("frame",frame); sayn("cb",(U8*)cb-io); sayn("get",ctl[1]); sayn("ref",ctl[2]); } M1(0x50,++frame); cx.current=ADR(cb); int e=cellGcmSetPrepareFlip(&cx,frame-1&1); if (e<0) sayn("flip",e); cb=PTR(cx.current); int h=(seg+1)%3; *cb++=0x20000000|(4096+h*PARTB); SYNC; U32* old=cb; seg=h; cb=(U32*)(io+4096+h*PARTB); if ((U32)((U8*)old-io)>4096+PARTB*3) sayn("long",0); kick(); while ((i32)(frame-1-ctl[2])>0) { sound_feed(); rest(100);
#ifdef DBG
	static int n; if (++n>30000) { n=-1000000000; sayn("HUNG frame",frame); sayn("put",ctl[0]); sayn("get",ctl[1]); sayn("ref",ctl[2]); for (int i=-6;i<6;i++) sayn("w",*(U32*)(io+ctl[1]+i*4)); }
#endif
	} }
static void be_rest(void) { sound_feed(); rest(250); }
static void be_idle(void) { }
static void sound_start(void);
#include "core.h"
static const U32 EXPECT=P_EXPECT;
#include "scenes.h"
#include "run.h"
#include "mixer.h"

/* ---- the small processors: five make moving pictures, one mixes the sound ---- */
static long sc8(long n,long a,long b,long c,long d,long e,long f,long g) { register long r11 __asm__("11")=n,r3 __asm__("3")=a,r4 __asm__("4")=b,r5 __asm__("5")=c,r6 __asm__("6")=d,r7 __asm__("7")=e,r8 __asm__("8")=f,r9 __asm__("9")=g; __asm__ volatile("sc":"+r"(r3),"+r"(r11),"+r"(r4),"+r"(r5),"+r"(r6),"+r"(r7),"+r"(r8),"+r"(r9)::"0","10","12","cr0","ctr","lr","memory"); return r3; }
typedef struct { Job j; volatile U32 flag[8][4]; } Order; static Order *pics_,*tones; static U32 spus[6]; static U32 asked,heard; static int busy;
static void crew(int n,int first,Order* o,int prio) { static U32 seg[2][6] __attribute__((aligned(16))); static U32 img[4]; static U8 code[sizeof spucode] __attribute__((aligned(128))); memcpy(code,spucode,sizeof code); U32 *s=seg[0]; s[0]=1; s[1]=0x100; s[2]=sizeof code; s[4]=ADR(code); s=seg[1]; s[0]=2; s[1]=SPUFILL; s[2]=SPULAST-SPUFILL; s[4]=0; img[0]=0; img[1]=SPUBEGIN; img[2]=ADR(seg); img[3]=2; SYNC;
	U32 g=0,at[4]={5,ADR("crew"),0,0}; long r=sc8(170,(long)&g,n,prio,(long)at,0,0,0); sayn("crew",r); for (int i=0;i<n;i++) { U32 ta[4]={5,0,0,0}; ta[0]=ADR("work"); ta[1]=5; ta[2]=0; U64 ar[4]={ADR(o),i,0,0}; r=sc8(172,(long)&spus[first+i],g,i,(long)img,(long)ta,(long)ar,0); if (r) sayn("spu",r); } r=sc4(173,g,0,0,0); sayn("start",r); }
static void signal(int i,U32 v) { sc4(184,spus[i],0,v,0); }
static void hire(void) { sc4(169,6,0,0,0); pics_=be_alloc(sizeof(Order)); tones=be_alloc(sizeof(Order)); memset(pics_,0,sizeof(Order)); memset(tones,0,sizeof(Order)); crew(5,0,pics_,120); crew(1,5,tones,100); }
/* which picture moves in which scene. Each has two places: the chip still reads one while the other is written */
static U32 twin[80],ntwin; static void paint(int kind,int t) { int n=texid[t][t]; if (!twin[n]) twin[n]=chipmem(TEXBYTES); if (kind==K_WATER&&!ntwin) ntwin=chipmem(TEXBYTES); Job* j=&pics_->j; j->kind=kind; j->t=step; j->at=local+twin[n]; j->at2=kind==K_WATER?local+ntwin:0; static U32 colours[256] __attribute__((aligned(128))); memcpy(colours,pal[t],1024); if (kind==K_SCREEN) for (int i=0;i<62;i++) colours[i]=0xFF000000|(20+i*2)<<16|(8+i/3)<<8|(10+i); j->pal=ADR(colours); SYNC; asked++; for (int i=0;i<5;i++) signal(i,asked);
	U32 q=gtex[n]; gtex[n]=twin[n]; twin[n]=q; if (kind==K_WATER) { q=nm[T_WATER]; nm[T_WATER]=ntwin; ntwin=q; rough[T_WATER]=1; } busy=1; }
static void moving(void) { switch (part) { case 0: paint(K_WATER,T_WATER); break; case 1: paint(K_SKY,T_SKY); break; case 2: paint(K_SCREEN,T_SCREEN); break; default: if (frame&1) paint(K_FIRE,T_FIRE); else paint(K_SMOKE,T_PUFF); } }
static void painted(void) { if (!busy) return; for (int i=0;i<5;i++) while (pics_->flag[i][0]!=asked) rest(30); SYNC; busy=0; }

/* ---- sound: a thread of its own keeps the system's ring of 16 parts filled half way ---- */
static U32 port[8]; static void mixpart(float* to) { static Voice v[48] __attribute__((aligned(128))); mix_events(mixf++); memcpy(v,vo,sizeof vo); Job* j=&tones->j; j->kind=K_SOUND; j->at=ADR(to); j->pal=ADR(v); SYNC; signal(5,++heard); while (tones->flag[0][0]!=heard) rest(40); SYNC; memcpy(vo,v,sizeof vo); }
static void tune(U64 x) { static float a[MB*2] __attribute__((aligned(128))); volatile U64* rd=PTR(port[0]); float* ring=PTR(port[7]); U32 last=*rd,played=0,given=1; int at=MB; 
	for (;;) { U32 r=*rd; played+=(r-last)&15; last=r; if (given<played+1) given=played+1; while (given<played+9) { float* o=ring+(given&15)*512; for (int i=0;i<256;i++) { if (at==MB) { int to=(int)(vb-t0)+(int)(given-played)*256/MB; if (mixf<to-6) mix_skip(to); if (mixf>to+6) memset(a,0,sizeof a); else mixpart(a); at=0; } o[i*2]=a[at*2]; o[i*2+1]=a[at*2+1]; at++; } given++; } rest(1500); } }
static void sound_feed(void) {}
static void sound_start(void) { U64 p[4]={2,16,0,0}; *(float*)&p[3]=1; U32 n=0; int r=cellAudioInit(); sayn("audio",r); r=cellAudioPortOpen(p,&n); sayn("port",r); cellAudioGetPortConfig(n,port); r=cellAudioPortStart(n); sayn("play",r); static U64 id; r=sys_ppu_thread_create(&id,fnaddr(tune),0,500,0x10000,0,"sound"); sayn("thread",r); }
void cmain(void) { io=ask(32<<20); U32 c=0; _cellGcmInitBody(&c,0x80000,32<<20,ADR(io)); U32 cf[6]; cellGcmGetConfiguration(cf); local=cf[0]; ctl=PTR(cellGcmGetControlRegister()); sayn("ctl",ADR(ctl)); sayn("put",ctl[0]);
	U8 v[16]={0}; v[0]=2; *(U32*)(v+12)=PITCH; sayn("video",cellVideoOutConfigure(0,v,0,0)); for (int i=0;i<2;i++) { screens[i]=chipmem((PITCH*SH+0xFFFF)&~0xFFFF); cellGcmSetDisplayBuffer(i,screens[i],PITCH,SW,SH); } lused=(lused+0xFFFF)&~0xFFFF; deep=chipmem(PITCH*SH); for (int i=0;i<2;i++) glows[i]=chipmem(GP_*GH); cellGcmSetFlipMode(2); memset(LOCAL(screens[0]),0,lused);
	for (int i=0;i<TS;i++) { U32 k=0; for (int b=0;b<LG(TS);b++) k|=(i>>b&1)<<(b*2); zig[i]=k; } qring=io+(32<<20)-3*QPART;
	for (int i=0;i<4;i++) { fpat[i]=chipmem(FPN[i]); memcpy(LOCAL(fpat[i]),FP[i],FPN[i]); }
	/* from the system's own orders over to ours */
	{ U32* s=PTR(c); U32* q=PTR(s[2]); cb=(U32*)(io+4096); cx.begin=ADR(io); cx.end=ADR(io+(32<<20)); *q=0x20000000|4096; } cb=(U32*)(io+4096); loadvp(solidvp,sizeof solidvp/16,0); loadvp(flatvp,sizeof flatvp/16,sizeof solidvp/16);
	flatn=chipmem(TEXBYTES); white=chipmem(TEXBYTES); for (int i=0;i<TS*TS;i++) pic[i]=0xFFFF8080; up(flatn,pic); for (int i=0;i<TS*TS;i++) pic[i]=0xFFFFFFFF; up(white,pic); sayn("vb",vb);
	textures(); sayn("textures",vb); meshes(); trackmeshes(); sayn("meshes",vb); sayn("chip memory",lused); sayn("points",tris); mix_open(); hire(); sayn("ready",vb); play_all(); }
