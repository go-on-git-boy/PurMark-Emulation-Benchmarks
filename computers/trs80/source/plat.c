/* plat.c : screen, clock and sound of the TRS-80 */
#include "plat.h"
#define VRAM ((u8*)0x3C00)
volatile u16 tick; u8 bp; static u8 paper;
void draw_init(void); void copy_out(void);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
void blank(void) { memset(VRAM,128,1024); }
void look(u8 k) { paper=k==4; blank(); }
void show(void) { if (!paper) copy_out(); }
void type(u8 x,u8 y,u8 c,const char* t) { u8* d=VRAM+(u16)y*64+x; c; while (*t) { *d=*t>='a'?*t-32:*t; ++d; ++t; } }	/* the first model has capitals only */
void bar_(u8 n) { u8* d=VRAM+15*64+32; u8 i; n>>=1; for (i=0;i<16;++i) d[i]=i<=n?0xBF:0x8C; }
static const u8 HALF[52]={251,237,223,211,199,188,177,167,158,149,141,133,125,118,112,105,99,94,88,84,79,74,70,66,63,59,56,53,50,47,44,42,39,37,35,33,31,30,28,26,25,23,22,21,20,19,18,17,16,15,14,13};
void voice(u8 n,u8 note,u8 loud) { if (n) return; bp=note==255||loud<10?0:HALF[note>51?51:note]; }
void setup(void) { draw_init(); blank(); }
