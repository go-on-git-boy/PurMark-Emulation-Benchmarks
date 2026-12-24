/* plat.c : screen, clock and sound of the Sharp MZ-2500 */
#include "plat.h"
#define VRAM ((u8*)0x8000)
#define TOP 14
volatile u16 tick;
void draw_init(void); void copy_out(void); void outp(u8 port,u8 v); void colour(u8 n,u8 v); void bank(u8 v);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
/* bands from the top: lines, paper red, green * 16 + blue, ink the same. The points choose between number and number + 8 of the 16 colours */
static const u8 BANDS[5][32]={
{40,0x00,0x04,0x0F,0xFF,24,0x10,0x37,0x0F,0xFC,20,0x20,0x5A,0x0F,0xE2,38,0x00,0x20,0x07,0xF5,38,0x00,0x10,0x03,0xD2,12,0,0,0x0F,0xFD,0},
{40,0x02,0xAF,0x04,0x69,24,0x09,0xFF,0x03,0x75,24,0x00,0x20,0x02,0xD1,36,0x00,0x10,0x05,0xE2,36,0,0,0x08,0xF6,12,0,0,0x0F,0xFD,0},
{40,0x02,0xAF,0x03,0x35,34,0x09,0xFE,0x03,0x60,22,0x07,0xE4,0x00,0x40,48,0x01,0x02,0x0F,0xF5,16,0x00,0x10,0x0E,0x72,12,0,0,0x0F,0xFD,0},
{20,0x01,0x12,0x05,0x5B,30,0x01,0x01,0x08,0xBF,50,0x02,0x01,0x0E,0xD9,30,0x01,0x10,0x0F,0xC4,30,0x01,0x00,0x0C,0x82,12,0,0,0x0F,0xFD,0},
{20,0x00,0x07,0x0F,0xF2,12,0x00,0x03,0x0F,0xFF,140,0x00,0x03,0x0F,0xFE,0} };
static void cg(u8 r,u8 v) { outp(0xBC,r); outp(0xBD,v); }
static void paint(u8 plane,const u8* b,u8 bit) { u8* d=VRAM+TOP*40; u8 k=1,n; bank(plane); memset(VRAM,0,8000); while ((n=*b)) { while (n--) { memset(d+4,k&bit?255:0,32); d+=40; } ++k; b+=5; } }
static void dark(void) { u8 i; for (i=0;i<16;++i) { colour(i*2,0); colour(i*2+1,0); } }
void blank(void) { dark(); bank(0x26); memset(VRAM,0,8000); }
/* the picture changes only in the plane of the points, bank 26 */
void look(u8 k) { const u8* b=BANDS[k]; u8 i=1; dark(); paint(0x20,b,1); paint(0x22,b,2); paint(0x24,b,4); bank(0x26); while (*b) { colour(i*2,(u8)(b[1]<<4|b[2]&15)); colour(i*2+1,b[2]>>4); colour(i*2+16,(u8)(b[3]<<4|b[4]&15)); colour(i*2+17,b[4]>>4); ++i; b+=5; } }
void show(void) { copy_out(); }
static void ay(u8 r,u8 v) { outp(0xC8,r); outp(0xC9,v); }
static const u16 PERIOD[12]={478,451,426,402,379,358,338,319,301,284,268,253};
void voice(u8 n,u8 note,u8 loud) { u16 p; u8 o; if (note==255) { ay(8+n,0); return; } p=PERIOD[note%12]; for (o=note/12;o;--o) p>>=1; ay(n*2,(u8)p); ay(n*2+1,p>>8); ay(8+n,loud); }
void drum(u8 a) { if (a) { ay(6,4); ay(7,0x5C); ay(10,14); } else ay(7,0x78); }
void setup(void) { u8 i; draw_init(); for (i=0;i<14;++i) ay(i,0); ay(7,0x78); ay(14,4);	/* 4: 16 of 4096 colours */
	outp(0xE9,0x0F); outp(0xE8,0x1F); outp(0xF7,0);				/* 40 signs a line */
	for (i=0;i<16;++i) { outp(0xF4,0x80+i); outp(0xF5,0x10+i); }		/* the picture before the signs */
	cg(8,0); cg(9,0); cg(10,200); cg(11,0); cg(12,0); cg(13,80); cg(15,0); cg(16,0); cg(17,0); cg(18,0x3F); cg(19,0x1F); cg(24,0x0F); cg(14,0x14);
	dark(); outp(0xE3,0x82); outp(0xE2,0xF0); }
