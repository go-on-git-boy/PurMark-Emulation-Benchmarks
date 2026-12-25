/* PurMark Emulation Benchmarks: Master System and Game Gear, version 3. YOU ARE BEING MEASURED. Four scenes of 600 steps, one picture a step, 60 a second: FLIGHT, RACE, CROWD, BATTLE.
   All pictures come out of the Dreamcast version (build.py). In every picture RATE squares of the screen are made new, figures walk in front, the lower part is moved line by line, and the music plays as a recording.
   Every run is the same: nothing in the game looks at the time, except the pace. */
/* no division of long numbers: the library's one uses IY, which belongs to the interrupts */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16; typedef unsigned long u32;
#include "load.h"
#include "expect.h"
#ifndef PART
#define PART -1 /* 0 to 3 repeats one scene without an end, for measuring */
#endif
#define VERSION 3
#define SLOT 630
#define INTRO 240
typedef struct { u8 plate,film,per; u16 steps; u8 figs; u16 fper; u8 ns,split; u16 far; } Scene;
#include "data.h"
#if GG
#define PAL 32
#define S(v) ((v)*5/8)
#define LEFT 48
#define TOP 24
#else
#define PAL 16
#define S(v) (v)
#define LEFT 0
#define TOP 0
#endif
__sfr __at 0xBF VC; __sfr __at 0xBE VD;
__at 0xFFFE volatile u8 slot1;
extern volatile u16 tick,shown; extern volatile u8 ready,off_,x_top,vbank,cbank,split,m_on; extern const u8* volatile pal_top; extern const u8* volatile pal_low; extern const u8* volatile x_ptr; extern const u8* volatile vsp; extern const u8* volatile vtiles;
extern const u8 *s_rec,*s_info,*v_src; extern u8 s_n; extern u8 *xn,*yp; extern u16 v_dst,v_n;
void strips(void); void dots(void); void hide(void); void vram(void); void music_on(void);
typedef struct { u8 life; s16 vx; u16 x; s16 vy; u16 y; u8 none; } Grain; __at 0xDA00 Grain dust[25]; void dmove(void); void dpush(void); extern s16 d_fall; extern u8 d_floor,d_gap,d_n; static const u8 MANY[4]=DUST,WITH[4]=PAIRS; __at 0xDB00 s16 springs[50]; void pull(void); extern u8 p_at,p_n,p_kick; extern u16 seed; static u8 beat;
#define XT ((u8*)0xD000) /* 8 pages: how far each line of the lower part is moved */
#define PH ((u8*)0xD800) /* 8 sets of colours for the lower part */
#define PT ((u8*)0xD900)
u8 rnd(void);
void bank(u8 b) { cbank=b; slot1=b; }
void reg(u8 r,u8 v) { __asm__("di"); VC=v; VC=0x80|r; __asm__("ei"); }
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
void send(u16 to,const u8* from,u16 n) { v_dst=to; v_src=from; v_n=n; vram(); }

/* ---- the game ---- */
typedef struct { u8 x0,x1,x2; u8 y0,ym; u8 vm; s16 vy; u8 vym; s8 fall; u8 every,floor; } Kind; /* begins at x0 + two chances, y0 + chance; the m are masks for the chance */
#if GG
static const Kind KIND[4]={ {4,127,31,26,63,31,-38,31,-3,4,255}, {74,31,15,72,7,63,-94,127,7,4,TOP+116}, {16,127,15,12,63,31,0,15,3,4,TOP+112}, {34,7,3,66,3,63,-188,127,8,4,TOP+82} };
#else
static const Kind KIND[4]={ {4,127,127,40,127,31,-60,31,-4,4,255}, {118,63,7,116,7,127,-150,127,11,4,186}, {28,127,63,20,127,31,0,15,5,4,180}, {56,15,3,108,3,127,-300,255,12,4,130} };
#endif
u8 next,turn,third; Grain* born;
void logic(u8 part) { const Kind* k=KIND+part; u8 j,n;
	if (++turn>=k->every) { Grain* p=born; turn=0; if (++next==d_n) { next=0; born=dust; } else ++born; p->life=118; j=LEFT+k->x0+(rnd()&k->x1)+(rnd()&k->x2); if (part==3) for (n=rnd()&3;n;--n) j+=S(43); p->x=(u16)j<<8; p->y=(u16)(u8)(TOP+k->y0+(rnd()&k->ym))<<8; p->vx=(s16)(u8)(rnd()&k->vm)-(k->vm>>1); p->vy=k->vy-(s16)(u8)(rnd()&k->vym); }
	d_fall=k->fall; d_floor=k->floor; dmove(); for (n=WITH[part];n;--n) { if (++d_gap==d_n) d_gap=1; dpush(); }
	/* 24 springs that pull at their neighbours, a third of them in each step */
	p_kick=0; if (++beat>=(part==3?15:part==1?20:40)) { beat=0; p_kick=60; } if (++third==24/SPRINGS) third=0; p_at=third*(SPRINGS*4); p_n=SPRINGS; pull(); }

/* ---- pictures ---- */
static const Scene* sc; static u16 pic,fig_at,fleft; static u8 fr,film,figb,rot; static const u8* fp; static u16 phase; static u8 cyc;
void things(void) { xn=(u8*)0xDC80; yp=(u8*)0xDC00; }
/* everything for picture pic; the interrupt takes it in the next gap */
void setup(u8 n) { u8 c,k; u16 i,d; sc=SC+n; off_=1; split=0; i=now(); while (now()==i); reg(1,0xA2); reg(8,0); bank(sc->plate); send(0x4000,(const u8*)0x4000,0x3800); send(0x7800,(const u8*)0x7800,0x600); for (i=0;i<PAL*2;++i) PT[i]=((const u8*)0x7E00)[i]; if (n==1) for (i=0;i<PAL*8;++i) PH[i]=((const u8*)0x7E00+(GG?96:96))[i]; send(0xC000|PAL,(const u8*)0x7E00+PAL*2,PAL);
	if (sc->split) { k=192-sc->split; d=((256-sc->far)<<4)/(TOP+(GG?144:192)-sc->split); { u16 v0=0,dv=0; for (c=0;c<8;++c) { u8* o=XT+((u16)c<<8)+(u8)(256-k); u16 v=v0; i=k; do { *o++=(u8)(v>>8)>>4; v+=dv; } while (--i); v0+=sc->far<<4; dv+=d; } } }
	pal_top=PT; pal_low=n==1?PH:PT+PAL; pic=0; fr=0; film=sc->film; fp=(const u8*)0x4000; figb=sc->figs; fig_at=0; fleft=sc->fper; rot=0; phase=0; cyc=n==1; things(); hide(); x_top=0; x_ptr=XT+(u8)(70+2*SPLIT(sc->split)); }
#ifdef TIME
u32 idle_; u16 idles[4],idlen;
void wait_(void) { while (ready) ++idlen; }
#else
#define wait_() while (ready)
#endif
void prepare(void) { u8 c=0; const u8* r; const u8* xp; const u8* pl; const u8* vt; u8 xt;
	if (figb) { bank(figb); r=(const u8*)0x4000+fig_at; c=*r++; things(); if (sc->ns) { s_info=INFO[sc-SC]; s_rec=r; s_n=sc->ns; strips(); } dots(); hide(); fig_at+=1+3*sc->ns; if (!--fleft) { ++figb; fig_at=0; fleft=sc->fper; } }
	xt=(u8)((c*sc->far)>>8); xp=XT+((u16)c<<8)+(u8)(70+2*SPLIT(sc->split));
	pl=cyc?PH+((phase>>8)&7)*PAL:PT+PAL; vt=fp+(FRAME/34)*2;
	__asm__("di"); x_top=xt; x_ptr=xp; pal_low=pl; vbank=film; vsp=fp; vtiles=vt; ready=1; __asm__("ei");
	phase+=300; ++pic; if (pic<sc->steps) { fp+=FRAME; if (++fr==sc->per) { fr=0; ++film; fp=(const u8*)0x4000; } } }
void first(void) { u16 i; off_=0; while (ready); split=sc->split?SPLIT(sc->split):0; i=now(); while (now()==i); reg(1,0xE2); } /* the split works from the next picture on: only then the screen goes on */

/* ---- pages ---- */
u32 check; u16 fps[4],total; u8 low[4];
u16 cellat(u8 x,u8 k) { return 0x7800+(((u16)(RY+((12*k+4)>>3)))<<6)+((RX+x)<<1); }
void word(u16 at,u16 v) { __asm__("di"); VC=(u8)at; VC=at>>8; __asm__("ei"); VD=(u8)v; __asm__("nop"); __asm__("nop"); VD=v>>8; }
void sign(u8 x,u8 k,const u16* t,u8 i) { u16 a=cellat(x,k); word(a,t[i<<1]); if (!(k&1)) word(a+64,t[(i<<1)+1]); }
void number(u8 x,u8 k,u16 v,u8 point,const u16* t,u8 dot) { u8 n=0; do { sign(x--,k,t,1+(u8)(v%10)); v/=10; if (++n==point) sign(x--,k,t,dot); } while (v||n<=point); } /* ends at x */
void result(void) { static const char ok[]="NOT AS IT SHOULD BE",sg[]=" ASITHOULDBEN"; u8 i,x,j; const char* t; u32 c=check; setup(5);
	for (i=0;i<4;++i) { number(FPS_X+3,3+i,fps[i],1,(i&1)?D_G1:D_G0,11); number(LOW_X,3+i,low[i],0,(i&1)?D_B1:D_B0,17); }
	i=8; while (i) { --i; sign(CHK_X+i,CHK_Y,CHK_Y&1?D_B0:D_B1,1+((u8)c&15)); c>>=4; }
#ifdef TOT_X
	number(TOT_X-1,TOT_Y,(total+3)/6,1,TOT_Y&1?D_B0:D_B1,17);
#endif
	t=c==0&&check==EXPECT?ok+4:ok; x=GG?1:t==ok?4:6; for (;*t;++t,++x) { for (j=0;sg[j]!=*t;++j); sign(x,10,D_O1,j); if (GG&&x==16) break; }
	prepare(); first(); for (;;) { while (ready); prepare(); } }
static u16 due;
void title(void) { setup(4); while (now()<20); prepare(); first(); music_on(); while (m_on!=1); due=now()+INTRO; while ((s16)(now()-due)<-1) { while (ready); prepare(); } }
static u8 h_[4];
void mix(const u8* p,u8 n) { u8 a=h_[0],b=h_[1],c=h_[2],d=h_[3]; do { a+=*p++; b^=a; c+=b; d^=c; a=(u8)(a<<1|a>>7)+d; } while (--n); h_[0]=a; h_[1]=b; h_[2]=c; h_[3]=d; }
void scene(u8 n) { u16 start=due,t,from=0,f; u8 i,worst=60; d_n=MANY[n]; for (i=0;i<25;++i) { u8* q=(u8*)(dust+i); for (seed=0;seed<10;++seed) q[seed]=0; } for (i=0;i<24;++i) { springs[i<<1]=(s16)i*370-4000; springs[(i<<1)+1]=0; } springs[48]=springs[49]=0; next=turn=third=0; d_gap=1; born=dust; seed=n*7919+1; beat=0; setup(n); 
	t=0; i=0; logic(n); prepare(); first(); from=t=now(); /* counted from when the screen goes on */
	while (pic<600) { logic(n); prepare(); wait_(); 
#ifdef TIME
		idle_+=idlen; idlen=0;
#endif
		if (++i==60) { i=0; f=shown-from; from+=f; f=f>60?3600/f:60; if (f<worst) worst=f; } }
	
#ifdef TIME
	idles[n]=(u16)(idle_/599); idle_=0;
#endif
	t=shown-t; { u32 r=359400UL; u16 q=0; if (t<600) q=600; else while (r>=t) { r-=t; ++q; } fps[n]=q>=599?600:q; } low[n]=worst;
	mix((const u8*)dust,250); mix((const u8*)springs,96); check=*(u32*)h_;
	due=start+SLOT; if (PART<0) while ((s16)(now()-due)<0) ; else due=now()+1; }
void main(void) { u8 k; u16 z; check=0; title(); z=due; if (PART>=0) for (;;) scene(PART); for (k=0;k<4;++k) scene(k); total=now()-z; result(); }
