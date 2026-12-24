/* plat.c : screen and clock of the Nascom 2. It has no sound */
#include "plat.h"
volatile u16 tick; static u8 paper;
void draw_init(void); void copy_out(void); void poll(void);
u16 now(void) { poll(); return tick; }
static u8* place_(u8 x,u8 y) { return y?(u8*)0x07CA+(u16)y*64+x:(u8*)0x0BCA+x; }	/* the top line is the last one in the memory */
void blank(void) { u8 y,x; u8* p; for (y=0;y<16;++y) { p=place_(0,y); for (x=48;x;--x) *p++=32; poll(); } }
void look(u8 k) { paper=k==4; blank(); }
void show(void) { if (!paper) copy_out(); }
void type(u8 x,u8 y,const char* t) { u8* d=place_(x,y); while (*t) *d++=*t++; }
void bar_(u8 n) { u8* d=place_(24,15); u8 i; n>>=1; for (i=0;i<16;++i) d[i]=i<=n?0xFF:0xD2; }
void setup(void) { draw_init(); blank(); }
