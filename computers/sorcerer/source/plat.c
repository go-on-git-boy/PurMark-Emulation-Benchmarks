/* plat.c : screen and clock of the Exidy Sorcerer. It has no sound */
#include "plat.h"
#define VRAM ((u8*)0xF080)
volatile u16 tick; static u8 paper;
void draw_init(void); void copy_out(void); void poll(void);
u16 now(void) { poll(); return tick; }
void blank(void) { u8* p=VRAM; u16 n; for (n=1920;n;--n) { *p++=32; if (!((u8)n&31)) poll(); } }
void look(u8 k) { paper=k==4; blank(); }
void show(void) { if (!paper) copy_out(); }
void type(u8 x,u8 y,const char* t) { u8* d=VRAM+(u16)y*64+x; while (*t) { *d++=*t>='a'?*t-32:*t; ++t; } }
void bar_(u8 n) { u8* d=VRAM+29*64+32; u8 i; n>>=1; for (i=0;i<16;++i) d[i]=i<=n?0xFF:0xC3; }
void setup(void) { u8 i,y,b,*g=(u8*)0xFE00;	/* our own signs: six blocks each, 3, 3 and 2 lines high */
	for (i=0;i<64;++i) for (y=0;y<8;++y) { b=y<3?i>>4:y<6?(i>>2)&3:i&3; *g++=(b&2?0xF0:0)|(b&1?0x0F:0); }
	draw_init(); blank(); }
