/* plat.c : screen, clock and sound of the Interact and the Hector 1 */
#include "plat.h"
#include "letters.h"
extern u16 tick,half; extern u8 two,masks[36]; void copy_out(void); void tone(void);
#define A (*(u8*)0x1000)	/* colour 0, colour 2 */
#define B (*(u8*)0x1800)	/* colour 1, colour 3; bit 7 is the loudspeaker */
#define SCREEN ((u8*)0x4000)
static u8 i,j,play,beat;
static const u16 NOTE[8]={98,82,65,55,73,61,49,41};	/* half waves in steps of 24 clocks */
/* the colours 1, 2, 3 (1 red, 2 green, 3 yellow, 4 blue, 5 violet, 6 light blue, 7 white; 0 is black), then how many lines of blocks and which points of a pair: 55 colour 1, AA colour 2, FF colour 3 */
static const u8 LOOK[5][9]={ {6,2,7,12,0x55,24,0xAA,0,0},{6,3,2,12,0x55,24,0xFF,0,0},{6,3,1,8,0x55,22,0xAA,6,0xFF},{6,3,7,12,0x55,8,0xFF,16,0xAA},{6,3,7,36,0xFF,0,0,0,0} };
/* the lines of the pages: fifteen of them have to go into 76 points */
static const u8 DOWN[16]={0,6,8,14,20,26,32,38,38,44,50,56,58,64,70,71};
u16 now(void) { poll(); return tick; }
void look(u8 k) { static const u8* p; static u8* q; static u16 n; q=SCREEN; for (n=0;n<78*32;++n) { *q++=0; if (!((u8)n&15)) poll(); } p=LOOK[k]; A=p[1]<<3; two=p[0]|p[2]<<3; B=two; j=0; for (i=3;i<9;i+=2) { n=p[i]; while (n) { masks[j]=p[i+1]; ++j; --n; } } }
void show(void) { copy_out(); if (play) { half=NOTE[(beat>>2^beat<<1)&7]; ++beat; tone(); } }	/* the loudspeaker needs the processor: a short note after every picture */
void type(u8 x,u8 y,const char* t) { static u8* d; static const u8* f; if (x) --x; d=SCREEN+((u16)DOWN[y]<<5)+x; while (*t) { if (*t>32) { f=FONT+(u16)(*t-33)*5; for (i=0;i<5;++i) { *d=*f++; d+=32; } d-=160; poll(); } ++d; ++t; } }
void gauge(u8 a) { static u8* d; d=SCREEN+72*32+12; for (j=0;j<=a;++j) { if (j>15) break; d[0]=0xFF; d[32]=0xFF; d[64]=0xFF; ++d; } }
void song(u8 on) { beat=0; play=on; }
void hush(void) { play=0; }
