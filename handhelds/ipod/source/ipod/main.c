/* main.c : "iPod Benchmark" for the iPod of 2004 (4th generation, screen of 160 x 128 points in four shades). It runs without any other system: the main processor
   plays and draws, and the DMA walks round a ring of sound. No library but the compiler's own. */
#include <string.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef signed short s16; typedef signed int s32;
#define W_ 160
#define H_ 128
#define HOT __attribute__((optimize("O3")))
#include "../game.h"
#define REG(a) (*(volatile u32*)(a))
#define NOW() REG(0x60005010) /* millionths of a second */

/* ---- sound: a ring of 16384 points that the DMA walks round for ever; a quarter of the points is made and each is played four times ---- */
#include "../beep.h"
#define RING 16384
static u32 ring[RING] __attribute__((aligned(4))),put_,lastat,total;
static void feed(void) { u32 at=(RING-(REG(0x6000b004)>>2&16383)-1)&(RING-1); total+=(at-lastat)&(RING-1); lastat=at; if ((s32)(put_-total)<0) put_=(total+64)&~3u; s32 want=4000-(s32)(put_-total);
	while (want>0) { for (int i=0;i<64;i++) { u32 v=(u16)beep(); v|=v<<16; u32* d=ring+(put_&(RING-1)); d[0]=d[1]=d[2]=d[3]=v; put_+=4; } want-=256; } }
static void sound_ready(void) { REG(0x7000280c)=0x1100; REG(0x7000280c)=0; REG(0x70002800)=0x20000070|2u<<8; REG(0x6000a000)=0x80000000u; REG(0x6000b010)=(u32)ring; REG(0x6000b014)=4u<<24; REG(0x6000b018)=0x70002840; REG(0x6000b01c)=2u<<28|1u<<16; REG(0x6000b000)=0x80000000u|1u<<27|1u<<24|1u<<21|2u<<16|(RING-1)<<2; }
static void tone_(u8 v) { feed(); note(v); }

/* ---- the clock: 32 ticks a second ---- */
static u32 next; static void halt_(void) { feed(); for (u32 k=0;k<400;k++) __asm__ volatile("nop"); /* Clicky's clock loses the rest below a microsecond at every look, so don't look all the time */ while ((s32)(NOW()-next)>=0) { next+=31250; if (tick<255) tick++; } }

/* ---- the screen: two bits a point, 0 is white, 3 is black; the place counts down from 20 in each line ---- */
static void lcd(u32 where,u32 v) { while (REG(0x70003000)&0x8000) { } REG(where)=v>>8; while (REG(0x70003000)&0x8000) { } REG(where)=v&255; }
static void lcdset(u32 n,u32 v) { lcd(0x70003008,n); lcd(0x70003010,v); }
static u16 wide[256]; static void lcd_ready(void) { for (int i=0;i<256;i++) for (int k=0;k<8;k++) if (i>>k&1) wide[i]|=(u16)(1<<k*2); lcdset(1,0x000f); lcdset(5,0); lcdset(7,9); for (int y=0;y<132;y++) { lcdset(0x11,(u32)y<<5|20); lcd(0x70003008,0x12); for (int x=0;x<21;x++) lcd(0x70003010,0); } }
HOT static void flip_(void) { const u8 *a=ink,*b=tone; for (int y=0;y<H_;y++) { lcdset(0x11,(u32)y<<5|20); lcd(0x70003008,0x12); for (int x=0;x<W_/8;x++) lcd(0x70003010,(u32)wide[*a++]<<1|wide[*b++]); } halt_(); }

int main(void) { lcd_ready(); sound_ready(); next=NOW()+31250; main_(); for (;;) halt_(); }
