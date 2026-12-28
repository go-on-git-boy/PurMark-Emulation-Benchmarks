/* console_lynx.c : PurMark Emulation Benchmarks for the Atari Lynx (65C02 with 4 MHz, 160 x 102, 16 colours out of 4096, a chip that draws scaled and slanted sprites).
   The show is one long stream on the cartridge, made by make_lynx.py out of the Dreamcast program's own drawing: for every picture the sound that goes with it, the sprites that are not in memory yet, and where to draw which.
   The console draws every picture itself, runs the game's rules (logic.h) and counts what it manages. */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32;
#define ZP
#define NB 10
#include "data.h"
#include "logic.h"
#define R8(a) (*(volatile u8*)(a))
#define R16(a) (*(volatile u16*)(a))
extern volatile u16 tick; extern volatile u8 pend; extern u16 pend_adr; extern u8* volatile snd_w; extern volatile u8 sky_on;
u8 get1(void); void get(void* to,u16 n); void stream_at(u8 block);
__attribute__((section(".ring"),used)) u8 ring[2048];
u8 sky_g[102],sky_br[102];
extern u8 pool[];
/* what run/check.py reads: PMRK, 1, where the game is (0 to 4, 9: the end), check number, pictures a second x 10 of the four scenes, lowest of each */
volatile u8 report[23];
static u16 get2(void) { u8 a=get1(); return a|(u16)get1()<<8; }
static u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
/* ---- sprites: one list for every picture */
typedef struct S { u8 c0,c1,coll; struct S* next; const u8* data; s16 x,y; u16 hs,vs,stretch,tilt; u8 pen[8]; } S;
#define MOST 80
static S scb[MOST]; static u8 ns; static S* top=scb; static u8 slot_pen[MOST]; static u8 bk; static u8 drawn;
static const u8* at[256]; /* where the sprites in memory begin, by their number */
static const u16 SCREEN[2]={0xC000,0xE000};
static u8 pens[8][8]; /* 0: every colour as it is */
static const u8 dot[]={3,0x80,0x80,0}; /* one point of colour 1 */
static void list_start(void) { u8 i; for (i=0;i<MOST;i++) { scb[i].c1=0x30; scb[i].coll=0x20; scb[i].next=scb+i+1; scb[i].stretch=0; slot_pen[i]=255; } }
static __attribute__((noinline)) S* add(u8 c0,const u8* d,s16 x,s16 y,u16 hs,u16 vs,u8 pen) { if (ns==MOST) { ns--; top--; } S* s=top; s->c0=c0; s->data=d; s->x=x; s->y=y; s->hs=hs; s->vs=vs; s->tilt=0; if (slot_pen[ns]!=pen) { slot_pen[ns]=pen; const u8* p=pens[pen]; s->pen[0]=p[0]; s->pen[1]=p[1]; s->pen[2]=p[2]; s->pen[3]=p[3]; s->pen[4]=p[4]; s->pen[5]=p[5]; s->pen[6]=p[6]; s->pen[7]=p[7]; } ns++; top++; return s; }
/* a sprite of the dot in one colour (ns-1 is its place: its pens are no longer as they were) */
static __attribute__((noinline)) S* dotted(s16 x,s16 y,u16 hs,u16 vs,const u8* d,u8 col) { S* s=add(0xC4,d,x,y,hs,vs,0); s->pen[0]=col; slot_pen[ns-1]=255; return s; }
static void box(s16 x,s16 y,u8 w,u8 h,u8 col) { dotted(x,y,(u16)w<<8,(u16)h<<8,dot,col); }
static void run(void) { if (!ns) return; top[-1].next=0; while (pend); R16(0xFC04)=0; R16(0xFC06)=0; R16(0xFC08)=SCREEN[bk]; R16(0xFC10)=(u16)scb; R8(0xFC92)=0x20; R8(0xFD90)=0; R8(0xFC91)=1; do R8(0xFD91)=0; while (R8(0xFC92)&1); top[-1].next=top; ns=0; top=scb; drawn=1; }
void sound(u8 blocks);
/* ---- the numbers */
static const u8* glyphs;
static void glyph(u8 x,u8 y,u8 c,u8 col) { const char* k="0123456789.%ABCDEF"; u8 i; for (i=0;k[i];i++) if (k[i]==c) { dotted(x,y,256,256,glyphs+(u16)i*GLYPH_BYTES,col); return; } }
static void word(u8 x,u8 y,const char* t,u8 col) { for (;*t;t++,x+=4) glyph(x,y,*t,col); }
/* right end at x */
static void number(u8 x,u8 y,u16 v,u8 point,u8 col,u8 sign) { u8 n=0; if (sign) { glyph(x-4,y,sign,col); x-=4; } do { x-=4; glyph(x,y,'0'+v%10,col); v/=10; n++; if (point&&n==1) { x-=4; glyph(x,y,'.',col); } } while (v||(point&&n<2)); }
static u16 fps10[4]; static u8 low[4]; static u8 speed[4];
static void put16(u8 i,u16 v) { report[i]=v>>8; report[i+1]=(u8)v; }
static void state(u8 s) { report[5]=s; put16(6,ch); put16(8,ck); }
int main(void) { u16 due,from=0,pics=0,mark=0; u8 sc=0,inwin=0,worst=255,playing=0; u8 i;
	R8(0xFC28)=0x7F; R8(0xFC29)=0; R8(0xFC2A)=0x7F; R8(0xFC2B)=0; R8(0xFC83)=0xF3; R8(0xFC90)=1;
	for (i=0;i<4;i++) { u16 a=0xFD20+i*8; R8(a)=0; R8(a+1)=0; R8(a+2)=0; R8(a+5)=0; } R8(0xFD50)=0; R8(0xFD40)=0xFF; R8(0xFD41)=0xFF; R8(0xFD44)=0;
	for (i=0;i<8;i++) { u8 k; for (k=0;k<8;k++) pens[k][i]=(u8)(i*0x22+1); }
	list_start(); report[0]='P'; report[1]='M'; report[2]='R'; report[3]='K'; report[4]=1; ck=ch=0; state(0);
	stream_at(STREAM_BLOCK);
	R8(0xFD0C)=SOUND_PERIOD-1; R8(0xFD0D)=0x98;
	__asm__ volatile("cli");
	due=now();
	for (;;) { u8 op=get1(); 

		switch (op) {
		case 0: { u8 dt=get1(); if (drawn) { drawn=0; while ((s16)(now()-due)<0); pend_adr=SCREEN[bk]; pend=1; bk^=1; }
				else while ((s16)(now()-due)<0);
				if ((s16)(now()-due)>12) due=now(); /* a late picture can be made up; a console that is too slow all the time falls behind */ due+=dt;
				if (playing) { if (!pics) { from=mark=now(); inwin=0; } else { inwin++; u16 t=now(); if ((u16)(t-mark)>=60) { if (inwin<worst) worst=inwin; inwin=0; mark+=60; if ((u16)(t-mark)>=60) mark=t; } } pics++; } break; }
		case 1: sound(get1()); break;
		case 2: { u8 id=get1(); u16 a=get2(),n=get2(); at[id]=pool+a; get(pool+a,n); break; }
		case 3: while (pend); for (i=0;i<32;i++) { u8 v=get1(); R8(0xFDA0+i)=v; } break;
		case 4: R8(0xFD01)=0x18; sky_on=0; get(sky_g,102); get(sky_br,102); sky_on=get1(); if (sky_on) R8(0xFD01)=0x98; break;
		case 5: { u8 n=get1(); while (n--) { u8 f=get1(); const u8* d=at[get1()]; s16 x=(s16)get1()-64,y=(s16)get1()-64; u16 hs=256,vs=256,tilt=0; u8 pen=0;
				if (f&1) { hs=(u16)get1()<<2; vs=(u16)get1()<<2; } if (f&64) { hs=get2(); vs=get2(); } if (f&2) tilt=get2(); if (f&4) pen=get1();
				{ S* s=add((f&8?0xE0:0xC0)|(f&16?0x01:0x04),d,x,y,hs,vs,pen); s->tilt=tilt; if (f&32) { u8 c=get1(); s->pen[0]=c; slot_pen[ns-1]=255; } } } break; }
		case 15: { const u8* d=at[get1()]; u8 col=get1(),n=get1(); while (n--) { s16 x=(s16)get1()-64,y=(s16)get1()-64; u8 w=get1(),h=get1(); S* s=dotted(x,y,(u16)w<<8,(u16)h<<8,d,col); s->tilt=get2(); } break; }
		case 16: { const u8* d=at[get1()]; u8 col=get1(),n=get1(); while (n--) { s16 x=(s16)get1()-64,y=(s16)get1()-64; dotted(x,y,256,256,d,col); } break; }
		case 6: sc=get1(); logic_start(sc); state(sc+1); pics=0; worst=255; playing=1; break;
		case 7: {
 u16 t=now()-from; playing=0; /* pictures a second: none is left out, so a scene that runs late shows fewer */ u16 p=pics-1; fps10[sc]=t?(u16)(((u32)p*599+(t>>1))/t):0; if (fps10[sc]>RATE*10) fps10[sc]=RATE*10; low[sc]=worst>RATE?RATE:worst; put16(10+sc*2,fps10[sc]); report[18+sc]=low[sc]; speed[sc]=(u8)((fps10[sc]*10+(RATE>>1))/RATE); state(sc+1); break; }
		case 8: { u8 n=get1(); while (n--) logic(); break; }
		case 9: { u8 col=get1(),w=get1(); box(125,2,29,2,0); box(125,2,w,2,2); for (i=0;i<NB;i++) if (life[i]) box(xh[i],SPY[yh[i]],1,1,col); break; }
		case 10: { u8 k=get1(); get(pens[k],8); break; }
		case 11: run(); break;
		case 12: glyphs=at[get1()]; break;
		case 13: { /* the result page's numbers */ u16 score=0; static const u8 row[4]={R_ROW0,R_ROW0+R_STEP,R_ROW0+2*R_STEP,R_ROW0+3*R_STEP};
				for (i=0;i<4;i++) { u8 y=row[i]; number(R_FPS,y,fps10[i],1,R_GOLD,0); number(R_LOW,y,low[i],0,R_BONE,0); number(R_SPEED,y,speed[i],0,R_BONE,'%'); score+=speed[i]; }
				score=(u16)((score*10+2)>>2); if (score>1000) score=1000; number(R_SCORE_X,R_SCORE_Y,score,0,R_GOLD,0);
				{ static char h[9]; u32 v=(u32)ch<<16|ck; for (i=8;i--;) { h[i]="0123456789ABCDEF"[(u8)v&15]; v>>=4; } word(R_CHECK_X,R_CHECK_Y,h,R_BONE); }
				{ u8 good=get1(),bad=get1(); add(0xC4,at[(ch==(u16)(EXPECT>>16)&&ck==(u16)EXPECT)?good:bad],R_VERDICT_X,R_VERDICT_Y,256,256,0); }
				state(9); break; }
		case 14: { s8 x=get1(); s8 y=get1(); u8 w=get1(),h=get1(),col=get1(); box(x,y,w,h,col); break; }
		default: { R8(0xFD0D)=0; R8(0xFD22)=0; R8(0xFD2A)=0; R8(0xFD32)=0; R8(0xFD3A)=0; for (;;); }
		}
		} }
