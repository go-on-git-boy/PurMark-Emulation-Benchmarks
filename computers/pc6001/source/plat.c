/* plat.c : screen, clock and sound of the PC-6001 */
#include "plat.h"
#include "quad.h"
#define VRAM ((u8*)0x8000)
#define PIC (VRAM+0x200)
volatile u16 tick; static u8 paper; __sfr __at 0xA0 REG; __sfr __at 0xA1 VAL; __sfr __at 0xB0 LATCH;
/* colours: 0 green, 1 yellow, 2 blue, 3 red */
static const u8 BANDS[4][10]={ {34,1,2,46,0,2,0},{32,3,2,48,0,1,0},{48,1,2,32,3,2,0},{40,1,2,40,3,2,0} };

void draw_init(void);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
void blank(void) { memset(PIC,paper?0:0xAA,6144); }
void look(u8 k) { paper=k==4; if (!paper) colours(BANDS[k]); blank(); memset(VRAM,paper?0x9E:0x8C,512); }
void show(void) { if (!paper) copy_out(); }
void type(u8 x,u8 y,const char* t) { u8 *d=PIC+(u16)y*384+64+x,*e; const u8* f; u8 i,c; while (*t) { c=*t++; if (c>='a') c-=32; f=font8+(u16)(u8)(c-32)*8; e=d++; for (i=0;i<8;++i) { *e=*f++; e+=32; } } }
void name_(const char* t) { u8 *d=PIC+180*32,*e; const u8* f; u8 i; while (*t) { f=font8+(u16)(u8)(*t++-32)*8; e=d; d+=2; for (i=0;i<8;++i) { e[0]=wide(*f>>4,1)^0xAA; e[1]=wide(*f&15,1)^0xAA; ++f; e+=32; } } bar_(0); }
void bar_(u8 n) { u8* d=PIC+183*32+17; u8 i; n>>=2; for (i=0;i<14;++i) d[i]=d[i+32]=i<=n?0x55:0x99; }
static void ay(u8 r,u8 v) { REG=r; VAL=v; }
static const u16 PERIOD[12]={1910,1803,1702,1607,1517,1432,1351,1276,1204,1136,1073,1012};
void voice(u8 n,u8 note,u8 loud) { u16 p; u8 o; if (note==255) { ay(8+n,0); return; } p=PERIOD[note%12]; for (o=note/12;o;--o) p>>=1; ay(n*2,(u8)p); ay(n*2+1,p>>8); ay(8+n,loud); }
void drum(u8 a) { if (a) { ay(6,12); ay(7,0x5C); ay(10,14); } else ay(7,0x78); }
void setup(void) { u8 i; draw_init(); for (i=0;i<14;++i) ay(i,0); ay(7,0x78); paper=1; blank(); LATCH=4; }	/* 4: the screen at 8000, the clock runs */
