/* plat.c : screen, clock and sound of the Microbee */
#include "plat.h"
#include "letters.h"
#define VRAM ((u8*)0xF000)
#define PCG ((u8*)0xF800)
__sfr __at 0x08 COL; __sfr __at 0x0B LETTERS;
volatile u16 tick; u8 bp; static u8 paper;
void draw_init(void); void copy_out(void); void poll(void);
u16 now(void) { poll(); return tick; }
void blank(void) { u8* p=VRAM; u16 n; for (n=1920;n;--n) { *p++=0xC0; if (!((u8)n&31)) poll(); } }
void look(u8 k) { paper=k==4; blank(); }
void show(void) { if (!paper) copy_out(); }
void type(u8 x,u8 y,const char* t) { u8* d=VRAM+(u16)y*64+x; u8 c; while (*t) { c=*t++; if (c>='a') c-=32; *d++=c>32?c+95:0xC0; } }
void bar_(u8 n) { u8* d=VRAM+29*64+32; u8 i; n>>=1; for (i=0;i<16;++i) d[i]=i<=n?0xFF:0xCC; }
static const u8 HALF[52]={251,237,223,211,199,188,177,167,158,149,141,133,125,118,112,105,99,94,88,84,79,74,70,66,63,59,56,53,50,47,44,42,39,37,35,33,31,30,28,26,25,23,22,21,20,19,18,17,16,15,14,13};
void voice(u8 n,u8 note,u8 loud) { if (n) return; bp=note==255||loud<10?0:HALF[note>51?51:note]; }
void setup(void) { u8 i,y,b,*g=PCG+0x400; const u8* f=FONT; u16 n;
	LETTERS=0; COL=0x40; b=PCG[0]; if (!(b&31)) b=15; for (n=0;n<2048;++n) PCG[n]=b; COL=0;	/* the colour that the computer writes with, everywhere */
	for (i=0;i<64;++i) for (y=0;y<16;++y) { b=y<3?i>>4:y<6?(i>>2)&3:y<8?i&3:0; *g++=(b&2?0xF0:0)|(b&1?0x0F:0); }	/* our own signs: six blocks each, 3, 3 and 2 lines high */
	g=PCG; for (i=0;i<58;++i) for (y=0;y<16;++y) *g++=y<8?*f++:0;		/* and our own letters */
	draw_init(); blank(); }
