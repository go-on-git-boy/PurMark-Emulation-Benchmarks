/* plat.c : screen and clock of the Macintosh. The start ROM goes on counting its ticks, 60.15 a second, at 0x16A */
#include "plat.h"
#define L32(a) (*(volatile u32*)(a))
#define L16(a) (*(volatile s16*)(a))
static u32 mem[(PH+HUDH)*WB/4]; static u32* screen; static s16 wide;
u16 now(void) { return L32(0x16A); }
void show(void) { const u32* s=mem; u32* d=screen; s16 y,i; for (y=0;y<PH+HUDH;++y) { for (i=0;i<2;++i) { *d++=~*s++; *d++=~*s++; *d++=~*s++; *d++=~*s++; *d++=~*s++; *d++=~*s++; *d++=~*s++; *d++=~*s++; } d=(u32*)((u8*)d+wide-WB); } }
void blank(void) { s16 i; for (i=0;i<(PH+HUDH)*WB/4;++i) mem[i]=0; show(); }
void look(u8 k) { (void)k; }
void voice(u8 n,u8 note,u8 loud) { (void)n; (void)note; (void)loud; }
void drum(u8 a) { (void)a; }
void pc_main(void) { s16 h=L16(0x838)-L16(0x834),y,x; u8* p=(u8*)L32(0x824); wide=L16(0x106); if (h<342||h>2000) h=342; for (y=0;y<h;++y) for (x=0;x<wide;++x) p[y*(s32)wide+x]=0xFF; screen=(u32*)(p+(s32)((h-342)/2)*wide+((wide-WB)/2&~3)); scr=(u8*)mem; draw_init(); blank(); main_(); }
