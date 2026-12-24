/* plat.c : screen, clock and sound of the Sharp MZ-80K */
#include "plat.h"
#define VRAM ((u8*)0xD000)
#define PORT(n) (*(volatile u8*)(0xE000+(n)))
volatile u16 tick; static u8 paper; void draw_init(void); void copy_out(void);
void poll(void); u16 now(void) { poll(); return tick; }
void blank(void) { memset(VRAM,0,1000); }
void look(u8 k) { paper=k==4; blank(); }
void show(void) { if (!paper) copy_out(); }
/* the signs have an order of their own: letters from 1, digits from 32 */
static u8 sign(char c) { if (c>='a') return c-96; if (c>='A') return c-64; if (c>='0'&&c<='9') return c-16; switch (c) { case '.': return 0x2E; case ',': return 0x2F; case '/': return 0x2D; case '=': return 0x2B; case ':': return 0x4F; case '-': return 0x2A; } return 0; }
void type(u8 x,u8 y,const char* t) { u8* d=VRAM+(u16)y*40+x; while (*t) *d++=sign(*t++); }
void bar_(u8 n) { u8* d=VRAM+24*40+20; u8 i; n=(u8)(n+3)>>2; for (i=0;i<16;++i) d[i]=i<n?0xFF:0xFC; }
static const u16 PERIOD[12]={15290,14432,13622,12858,12136,11455,10812,10205,9632,9092,8581,8100};
void voice(u8 n,u8 note,u8 loud) { u16 p; u8 o; if (n) return; if (note==255||loud<8) { PORT(8)=0; return; } p=PERIOD[note%12]; for (o=note/12;o;--o) p>>=1; PORT(4)=(u8)p; PORT(4)=p>>8; PORT(8)=1; }
void setup(void) { draw_init(); blank(); PORT(8)=0; PORT(7)=0x36; }
