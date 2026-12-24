/* plat.c : screen and clock of the Sinclair QL */
#include "plat.h"
#define SCREEN ((u8*)0x20000)
#define TOP 8
static u32 mem[(PH+HUDH)*WB/4]; volatile u16 tick;
/* lines, colour of the points, colour of the paper: 0 black, 1 red, 2 green, 3 white */
static const u8 BANDS[5][10]={ {93,3,0,131,2,0,16,3,0,0},{90,3,0,134,2,0,16,3,0,0},{136,3,0,88,3,1,16,3,0,0},{112,3,0,112,2,0,16,3,0,0},{23,1,0,217,3,0,0} };
static u8 now_;
/* a word of the screen is eight points: green, then red */
void show(void) { const u8* b=BANDS[now_]; const u32* s=mem; u8* d=SCREEN+TOP*128; s16 n,m; for (;*b;b+=3) { m=(b[1]^b[2])&3; for (n=b[0]*4;n;--n) {
	u32 v0=*s++,v1=*s++,v2=*s++,v3=*s++;
	if (m==3) __asm__("movep.l %1,0(%0); movep.l %1,1(%0); movep.l %2,8(%0); movep.l %2,9(%0); movep.l %3,16(%0); movep.l %3,17(%0); movep.l %4,24(%0); movep.l %4,25(%0)"::"a"(d),"d"(v0),"d"(v1),"d"(v2),"d"(v3):"memory");
	else if (m==2) __asm__("movep.l %1,0(%0); movep.l %2,8(%0); movep.l %3,16(%0); movep.l %4,24(%0)"::"a"(d),"d"(v0),"d"(v1),"d"(v2),"d"(v3):"memory");
	else __asm__("movep.l %1,1(%0); movep.l %2,9(%0); movep.l %3,17(%0); movep.l %4,25(%0)"::"a"(d),"d"(v0),"d"(v1),"d"(v2),"d"(v3):"memory");
	d+=32; } } }
void blank(void) { s16 i; u32* p=(u32*)SCREEN; for (i=0;i<8192;++i) *p++=0; for (i=0;i<(PH+HUDH)*WB/4;++i) mem[i]=0; }
void look(u8 k) { const u8* b=BANDS[k]; u16* d=(u16*)(SCREEN+TOP*128); s16 n; u16 v; blank(); now_=k; for (;*b;b+=3) { v=(b[2]&2?0xFF00:0)|(b[2]&1?0xFF:0); for (n=b[0]*64;n;--n) *d++=v; } }
void voice(u8 n,u8 note,u8 loud) { (void)n; (void)note; (void)loud; }
void drum(u8 a) { (void)a; }
void pc_main(void) { *(volatile u8*)0x18063=0; scr=(u8*)mem; draw_init(); blank(); main_(); }
