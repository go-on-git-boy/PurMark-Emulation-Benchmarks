/* plat.c : screen, clock and sound of the Amstrad PCW */
#include "plat.h"
volatile u16 tick; extern u8 wide[512];
void draw_init(void); void copy_out(void); void beep_(u8 a);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
void blank(void) { memset((u8*)0x8000,0,23040); }
void look(u8 k) { k; }
void show(void) { copy_out(); }
/* the beeper has one height and no loudness: it only ticks, once in four notes of the tune */
void voice(u8 n,u8 note,u8 loud) { static u8 c; n; if (note==255||loud<12) { beep_(12); return; } beep_(++c&3?12:11); }
void setup(void) { u16 i,a; u8 b; u16* r=(u16*)0xDE00;
	for (i=0;i<256;++i) { a=0; for (b=0;b<8;++b) if ((u8)i&(u8)(1<<b)) a|=3<<(b*2); wide[i]=a>>8; wide[256+i]=(u8)a; }
	for (i=0;i<256;++i) { a=0x8000+(i>>3)*720; *r++=((a>>14)<<13)|((a&0x3FF0)>>1)|(i&7); }
	draw_init(); blank(); }
