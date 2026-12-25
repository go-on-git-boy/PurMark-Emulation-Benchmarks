/* plat.c : screen, clock and sound of the Toshiba Pasopia. The picture memory has 16384 places of nine bits and is reached through ports only */
#include "plat.h"
__sfr __at 0x00 LO; __sfr __at 0x01 DATA; __sfr __at 0x03 WAY0; __sfr __at 0x08 MODE; __sfr __at 0x0A HI; __sfr __at 0x0B WAY1; __sfr __at 0x10 REG; __sfr __at 0x11 VAL;
__sfr __at 0x28 T0; __sfr __at 0x29 T1; __sfr __at 0x2A T2; __sfr __at 0x2B T3; __sfr __at 0x30 KEYS; __sfr __at 0x32 KEYMODE; __sfr __at 0x33 KEYMODE2; __sfr __at 0x3C MEMORY;
volatile u16 tick; extern u8 old[5504];
void draw_init(void); void copy_out(void); void empty(void);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
static void cell(u16 a,u8 v) { u8 h=a>>8|0x40; HI=h; DATA=v; LO=(u8)a; HI=h&0xBF; HI=h; }	/* bit 15 of the place: points, not a sign */
void blank(void) { empty(); memset(old,0,sizeof old); }
/* how many lines and their colour (1 blue, 2 red, 4 green). A sign of its own at the left edge gives the colour to the rest of the line */
static const u8 LOOK[5][9]={ {78,7,82,4,12,7,0,0,0}, {64,5,96,4,12,7,0,0,0}, {96,5,64,6,12,7,0,0,0}, {40,7,50,5,70,6,12,7,0}, {16,6,156,7,0,0,0,0,0} };
void look(u8 k) { const u8* p=LOOK[k]; u8 y=10,n; blank(); while ((n=*p++)) { while (n--) { cell((u16)(y&7)<<11|(u16)(y>>3)*40|3,0xF8|*p); ++y; } ++p; } }
void show(void) { copy_out(); }
static const u16 PERIOD[12]={1910,1803,1702,1606,1516,1431,1351,1275,1203,1136,1072,1012};
void voice(u8 n,u8 note,u8 loud) { u16 p; u8 o; if (n) return; if (note==255||loud<8) { T1=3; return; } p=PERIOD[note%12]; for (o=note/12;o;--o) p>>=1; if (p<256) { T1=0x07; T1=(u8)p; } else { T1=0x27; T1=(u8)(p>>4); } }	/* the second counter turns the loudspeaker over */
void drum(u8 a) { a; }
static const u8 CRTC[16]={56,40,46,0x34,31,6,24,28,0,7,0x20,0,0,0,0,0};
void setup(void) { u8 i; MEMORY=2; WAY0=0x89; WAY1=0x82; HI=0x40; MODE=0x80; for (i=0;i<16;++i) { REG=i; VAL=CRTC[i]; } KEYMODE=0xCF; KEYMODE=0; KEYMODE=7; KEYMODE2=7; KEYS=0x80;
	T1=3; T2=3; T3=3; T0=0x40; T0=0xA7; T0=156; blank(); draw_init(); }	/* 3993600 / 256 / 156 = 100 beats a second */
