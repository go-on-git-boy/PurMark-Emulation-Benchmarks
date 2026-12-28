/* console_vsmile.c : PurMark Emulation Benchmarks for the VTech V.Smile (SunPlus SPG200: a 16 bit processor at 27 MHz, two layers of tiles, 256 sprites of 16 to 64 points, 256 colours).
   The four scenes of the Dreamcast version, its own figures, backdrops and grounds (make_vsmile.py). For every new picture (30 a second) the cartridge holds the list of sprites, the two tile maps and
   where they stand; the chip copies them by itself (DMA). The processor runs the game's rules of logic.h 60 times a second, the check number comes from them.
   C as unspcc.py reads it: one word is 16 bits, no struct, no switch, long only in constants */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16;
#define ZP
#define NB 10
#include "logic.h"
#include "data.h"
#ifndef PART
#define PART -1
#endif
#define R(a) (*(volatile u16*)(a))
#define SPR_RAM 0x2C00
#define PAL_RAM 0x2B00
#define SCROLL_RAM 0x2900
#define SLOT 630      /* 10.5 seconds */
#define SETUP 12
#define TITLE_TICKS 240
u16 tick;
static u16 maps[2][1536];    /* the two layers' maps of 32 by 16 places (tile numbers, then lists of colours), twice: one is shown while the other is filled */
static u16 letters[2048];    /* a map of 64 by 32 places for the words of the title and result pages */
static u16 entry[16];        /* what the cartridge says about one picture */
static u16 report[11];       /* what check.py reads: PMRK, 1, where the game is, check number, pictures a second x 10, lowest */
static u8 bf; static u16 nspr_;
void vblank_irq(void) { R(0x2863)=1; tick++; }
static void until(u16 t) { while ((s16)(tick-t)<0) ; }
static void frame(void) { u16 t=tick; while (tick==t) ; }

/* ---- sound: one voice plays the recording out of the cartridge, 8 bits, 16000 a second */
static void sound(u8 piece) { u8 i; u16 c; R(0x3400)=0; for (i=0;i<4;i++) { c=0x3000+((u16)i<<4); R(c)=piece_lo[piece]; R(c+1)=0x1000|(u16)piece_hi[piece]<<6|piece_hi[piece]; R(c+2)=piece_lo[piece]; R(c+3)=0x407F; R(c+5)=0x7F; R(c+0x200)=PHASE_HI; R(c+0x204)=PHASE_LO; } R(0x340B)=15; R(0x3400)=15; }

/* ---- the screen */
static void dark(void) { R(0x2842)=0; R(0x2813)=0; R(0x2819)=0; }
static void layer(u8 i,u16 attr,u16 ctrl,const u16* map,u16 sx,u16 sy) { u16 a=0x2810+(u16)i*6; R(a)=sx; R(a+1)=sy; R(a+2)=attr; R(a+3)=ctrl; R(a+4)=(u16)map; R(a+5)=(u16)(map+512); }
static void sprites(u16 lo,u16 hi,u16 n) { u16 w=n<<2; if (n) dma_(lo,hi,SPR_RAM,w); if (nspr_>n) dma_(zero_lo,zero_hi,SPR_RAM+w,(u16)((nspr_-n)<<2)); nspr_=n; }
/* picture k of scene p: everything the chip needs, in the pause between two pictures */
static void show(u8 p,u16 k) { u16 at=k<<4; u8 b=bf^1; u16 a=at_lo[p]+at; dma_(a,(u16)(at_hi[p]+(a<at)),(u16)entry,16);
	sprites(entry[0],entry[1],entry[2]);
	dma_(entry[3],entry[4],(u16)maps[b],768); dma_(entry[5],entry[6],(u16)(maps[b]+768),768);
	if (entry[13]) dma_(entry[11],entry[12],SCROLL_RAM,256);
	layer(0,LAYER0,entry[13]==1?0x18:0x08,maps[b],entry[7],entry[8]);
	layer(1,LAYER1,entry[13]==2?0x18:0x08,maps[b]+768,entry[9],entry[10]);
	bf=b; R(0x2842)=1; }

/* ---- the game */
static u16 fps10[4]; static u16 low[4];
static void put_report(u8 state) { report[2]=1|(u16)state<<8; report[3]=ch>>8|ch<<8; report[4]=ck>>8|ck<<8; }
static void scene(u8 p) { u16 t0=tick,last,from,t,d; u16 k,prev; u8 i; u16 f,worst=600; dark(); put_report(p+1); sprites(0,0,0);
	dma_(pal_lo[p],pal_hi[p],PAL_RAM,256); logic_start(p); until(t0+2); sound(p+1); show(p,0); until(t0+SETUP);
	from=last=tick; t=tick; prev=0; i=0;
	while (step<600||PART>=0) { if (step==600) { logic_start(p); prev=1000; } logic(); k=step>>1; if (k>299) k=299;
		frame(); if (k!=prev) { show(p,k); prev=k; }
		if (++i==60) { d=tick-last; last=tick; i=0; f=d<61?300:18000/d; if (f<worst) worst=f; } }
	d=tick-from; if (d<600) d=600; fps10[p]=d<601?300:(u16)(300*(u16)(600/10))/(u16)(d/10); low[p]=worst/10; report[5+p]=fps10[p]>>8|fps10[p]<<8; report[9+(p>>1)]|=low[p]<<((p&1)<<3);
	until(t0+SLOT); }

/* ---- the pages with words: the backdrop as the lower layer, letters of 8 points as the upper one */
static void text(u16 x,u16 y,const char* s,u16 c) { u16* o=letters+(y<<6)+x; for (;*s;s++,o++) if (*s!=32) *o=FONT_CH+(c<<6)+(*s-32); }
static void middle(u16 y,const char* s,u16 c) { u16 n=0; while (s[n]) n++; text((u16)(40-n)>>1,y,s,c); }
static void number(u16 right,u16 y,u16 v,u8 dot,u16 c) { char b[9]; u8 i=8,n=0; b[8]=0; do { b[--i]='0'+v%10; v/=10; n++; if (n==dot) b[--i]='.'; } while (v||n<=dot); text(right+i-8,y,b+i,c); }
static void hex(u16 x,u16 y,u16 v,u16 c) { char b[5]; u8 i; b[4]=0; for (i=4;i--;) { u8 d=v&15; b[i]=d<10?'0'+d:'A'-10+d; v>>=4; } text(x,y,b,c); }
static void page(u8 p) { u16 i; u8 b=bf^1; dark(); sprites(0,0,0); dma_(pal_lo[p],pal_hi[p],PAL_RAM,256);
	for (i=0;i<2048;i++) letters[i]=0; dma_(page_lo[p-4],page_hi[p-4],(u16)maps[b],768); layer(0,LAYER0,0x08,maps[b],PAGE_SX,PAGE_SY); bf=b; }
static void page_on(void) { frame(); R(0x2818)=0x3F01; R(0x2816)=0; R(0x2817)=0; R(0x281A)=(u16)letters; R(0x2819)=0x0A; R(0x2842)=1; }
static const char* const NAMES[4]={"FLIGHT","RACE","CROWD","BATTLE"};
int main(void) { u8 p; u16 first,took,s10;
	irq_off(); R(0x2820)=SEG; R(0x2821)=SEG; R(0x2822)=SEG; R(0x282A)=3; R(0x2830)=0; R(0x283C)=0x20; R(0x2842)=0; nspr_=256; sprites(0,0,0);
	R(0x3401)=0x7F; R(0x340D)=0x80; R(0x3415)=0xFFFF; R(0x3400)=0;
	report[0]='P'|'M'<<8; report[1]='R'|'K'<<8; put_report(0);
	R(0x2863)=7; R(0x2862)=1; irq_on(); ck=0; ch=0;
	if (PART<0) { page(4); middle(5,"EMULATION BENCHMARKS",0); middle(25,CONSOLE,0); middle(27,"YOU ARE BEING MEASURED",2); text(1,29,"VERSION " VERSION,3); first=tick; page_on(); sound(0); until(first+TITLE_TICKS); }
	first=tick; if (PART>=0) for (;;) scene(PART); for (p=0;p<4;p++) scene(p);
	took=tick-first; put_report(9); page(5); middle(5,"YOU HAVE BEEN MEASURED",1); text(9,7,"SCENE",3); text(17,7,"GAME FPS",3); text(27,7,"LOWEST",3);
	for (p=0;p<4;p++) { u16 y=9+(p<<1); text(9,y,NAMES[p],0); number(25,y,fps10[p],1,1); number(33,y,low[p],0,0); }
	middle(17,"THAT IS ALL OF YOU.",4); s10=took/6; text(6,19,"FULL SPEED",3); number(24,19,s10,1,0); text(25,19,"SECONDS",3);
	text(6,21,"YOUR SPEED",3); number(24,21,s10*10,0,1); text(25,21,"/ SECONDS",1);
	text(8,23,"SAME RUN CHECK",3); { u8 good=ch==EXPECT_HI&&ck==EXPECT_LO; hex(24,23,ch,good?0:5); hex(28,23,ck,good?0:5); middle(25,good?"AS IT SHOULD BE":"NOT AS IT SHOULD BE",good?4:5); }
	middle(27,CONSOLE ", VERSION " VERSION,3); page_on(); sound(5); for (;;) ; return 0; }
