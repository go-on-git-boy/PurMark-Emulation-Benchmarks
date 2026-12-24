/* plat.c : screen, clock and speaker of the Apple Lisa */
#include "plat.h"
extern u8* volatile where;	/* start.s: address 110. The start program of the computer leaves the screen's address there */
#define SCREEN where
#define VIA(r) (*(volatile u8*)(0xFCDD81+2*(r)))	/* the chip for the keyboard: its shift register drives the speaker */
#define LINEB 90
#define TOP 12
#define LEFT 4
static u32 mem[(PH+HUDH)*WB/4]; volatile u16 tick;
static const u16 PERIOD[52]={
#include "period.h"
};
/* a set bit is dark on this screen */
void show(void) { const u32* s=mem; u32* d=(u32*)(SCREEN+TOP*LINEB+LEFT); s16 n=PH+HUDH; do { s16 k=4; do {
	__asm__ volatile("move.l (%0)+,%%d0; not.l %%d0; move.l %%d0,(%1)+; move.l (%0)+,%%d0; not.l %%d0; move.l %%d0,(%1)+; move.l (%0)+,%%d0; not.l %%d0; move.l %%d0,(%1)+; move.l (%0)+,%%d0; not.l %%d0; move.l %%d0,(%1)+; move.l (%0)+,%%d0; not.l %%d0; move.l %%d0,(%1)+":"+a"(s),"+a"(d)::"d0","cc","memory");
	} while (--k); d=(u32*)((u8*)d+LINEB-WB); } while (--n); }
void blank(void) { s16 i; u32* p=(u32*)SCREEN; for (i=0;i<8190;++i) *p++=0xFFFFFFFFUL; for (i=0;i<(PH+HUDH)*WB/4;++i) mem[i]=0; }
void look(u8 k) { (void)k; blank(); }
/* a tone is a byte of four ones and four noughts going round; the length of a bit comes from timer 2, the loudness from three lines of port B */
void voice(u8 n,u8 note,u8 loud) { u16 p; (void)n; if (note>51||!loud) { VIA(11)&=0xE3; VIA(10)=0; return; } p=PERIOD[note]-2; if (p>255) p=255; VIA(0)=(VIA(0)&0xF1)|(loud>>2)<<1; VIA(8)=p; VIA(11)=(VIA(11)&0xE3)|0x10; VIA(10)=0xF0; }
void drum(u8 a) { (void)a; }
void pc_main(void) { VIA(2)|=0x0E; scr=(u8*)mem; draw_init(); blank(); main_(); }
