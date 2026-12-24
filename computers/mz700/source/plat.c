/* plat.c : screen, clock and sound of the Sharp MZ-700 */
#include "plat.h"
#define VRAM ((u8*)0xD000)
#define COLOR ((u8*)0xD800)
#define PORT(n) (*(volatile u8*)(0xE000+(n)))
volatile u16 tick; static u8 paper; void draw_init(void); void copy_out(void);
/* rows of signs, colour of the points * 16 + colour of the paper: 0 black, 1 blue, 2 red, 3 violet, 4 green, 5 light blue, 6 yellow, 7 white */
static const u8 BANDS[5][11]={ {10,0x71,14,0x40,1,0x70,0},{10,0x25,14,0x40,1,0x70,0},{14,0x71,8,0x60,2,0x40,1,0x70,0},{12,0x50,12,0x60,1,0x70,0},{5,0x61,20,0x71,0} };
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
void blank(void) { memset(VRAM,0,1000); }
void look(u8 k) { const u8* b=BANDS[k]; u8* d=COLOR; u16 n; paper=k==4; blank(); while (*b) { n=*b++*40; memset(d,*b++,n); d+=n; } }
void show(void) { if (!paper) copy_out(); }
/* the signs have an order of their own: letters from 1, digits from 32 */
static u8 sign(char c) { if (c>='a') return c-96; if (c>='A') return c-64; if (c>='0'&&c<='9') return c-16; switch (c) { case '.': return 0x2E; case ',': return 0x2F; case '/': return 0x2D; case '=': return 0x2B; case ':': return 0x4F; case '-': return 0x2A; } return 0; }
void type(u8 x,u8 y,const char* t) { u8* d=VRAM+(u16)y*40+x; while (*t) *d++=sign(*t++); }
void bar_(u8 n) { u8* d=VRAM+24*40+20; u8 i; n=(u8)(n+3)>>2; for (i=0;i<16;++i) d[i]=i<n?0x43:0xF4; }
static const u16 PERIOD[12]={13558,12797,12079,11401,10761,10157,9587,9049,8541,8062,7609,7182};
void voice(u8 n,u8 note,u8 loud) { u16 p; u8 o; if (n) return; if (note==255||loud<8) { PORT(8)=0; return; } p=PERIOD[note%12]; for (o=note/12;o;--o) p>>=1; PORT(4)=(u8)p; PORT(4)=p>>8; PORT(8)=1; }
void setup(void) { draw_init(); blank(); PORT(8)=0; PORT(7)=0x36; PORT(7)=0x74; PORT(5)=13; PORT(5)=0; PORT(7)=0xB0; PORT(6)=23; PORT(6)=0; PORT(3)=5; }	/* the second counter divides by 13, the third one interrupts after 24 of those: 50 times a second */
