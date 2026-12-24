/* plat.c : screen, clock and sound of the VTech Laser 200 family */
#include "plat.h"
#include "quad.h"
#define VRAM ((u8*)0x7000)
#define LATCH (*(volatile u8*)0x6800)
volatile u16 tick; u8 bp; extern volatile u8 mode; static u8 paper;
/* colours: 0 green, 1 yellow, 2 blue, 3 red */
static const u8 BANDS[4][10]={ {24,1,2,32,0,2,0},{22,3,2,34,0,1,0},{33,1,2,23,3,2,0},{28,1,2,28,3,2,0} };
void draw_init(void);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
void blank(void) { if (paper) memset(VRAM,32,512); else memset(VRAM,0xAA,2048); }
void look(u8 k) { paper=k==4; if (!paper) colours(BANDS[k]); LATCH=mode=paper?0:8; blank(); }
void show(void) { if (!paper) copy_out(); }
void type(u8 x,u8 y,const char* t) { u8* d=VRAM+(u16)y*32+x; while (*t) { *d=(*t>='a'?*t-32:*t)&63; ++d; ++t; } }
void name_(const char* t) { u8 *d=VRAM+57*32,*e; const u8* f; u8 i; while (*t) { f=font8+(u16)(u8)(*t++-32)*8+1; e=d; d+=2; for (i=0;i<7;++i) { e[0]=wide(*f>>4,1)^0xAA; e[1]=wide(*f&15,1)^0xAA; ++f; e+=32; } } bar_(0); }
void bar_(u8 n) { u8* d=VRAM+60*32+17; u8 i; n>>=2; for (i=0;i<14;++i) d[i]=i<=n?0x55:0x99; }
static const u8 HALF[52]={251,237,223,211,199,188,177,167,158,149,141,133,125,118,112,105,99,94,88,84,79,74,70,66,63,59,56,53,50,47,44,42,39,37,35,33,31,30,28,26,25,23,22,21,20,19,18,17,16,15,14,13};
void voice(u8 n,u8 note,u8 loud) { if (n) return; bp=note==255||loud<10?0:HALF[note>51?51:note]; }
void setup(void) { draw_init(); paper=1; LATCH=0; blank(); }
