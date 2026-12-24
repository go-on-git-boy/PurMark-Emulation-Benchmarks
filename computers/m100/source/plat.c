/* plat.c : display, time and sound of the TRS-80 Model 100 */
#include "plat.h"
#include "letters.h"
extern u16 tick,half; extern u8 lx,lp,lv; void copy_out(void); void lcd_out(void); void poll(void); void tone(void);
static u8 i,play,beat;
static const u16 NOTE[8]={98,82,65,55,73,61,49,41};	/* half waves in steps of 24 clocks */
u16 now(void) { poll(); return tick; }
void look(u8 k) { k; lv=0; for (lp=0;lp<8;++lp) for (lx=0;lx<240;++lx) { lcd_out(); if (!(lx&15)) poll(); } }
void show(void) { copy_out(); if (play) { half=NOTE[(beat>>2^beat<<1)&7]; ++beat; tone(); } }	/* the buzzer needs the processor: a short note after every picture */
void type(u8 x,u8 y,const char* t) { const u8* f; lx=x*6; lp=y; while (*t) { if (*t>32) { f=FONT+(u16)(*t-33)*6; for (i=0;i<6;++i) { lv=*f++; lcd_out(); ++lx; } } else lx+=6; ++t; } }
void gauge(u8 a) { u8 j; lp=7; lx=56+(a<<3); lv=0x3C; for (j=0;j<8;++j) { lcd_out(); ++lx; } }
void song(u8 on) { beat=0; play=on; }
void hush(void) { play=0; }
