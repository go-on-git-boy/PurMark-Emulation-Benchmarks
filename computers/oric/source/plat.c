/* plat.c : screen and sound of the Oric */
#include "plat.h"
#include <string.h>
#define HI ((u8*)0xA000)
#define VIA(n) (*(volatile u8*)(0x300+(n)))
extern const u8 font8[];
/* the colours of each scene: so many lines, colour of the points, colour of the paper (0 black, 1 red, 2 green, 3 yellow, 4 blue, 5 violet, 6 light blue, 7 white) */
static const u8 BANDS[4][15]={ {68,7,4,92,2,0,12,7,0,0}, {64,1,6,32,2,0,64,3,0,12,7,0,0}, {96,7,4,48,3,0,16,1,0,12,7,0,0}, {30,6,0,90,7,0,40,3,0,12,7,0,0} };
static u8 text_; void copy_out(void);
void show(void) { if (!text_) copy_out(); }
void blank(void) { memset(HI,0x40,8000); }
void paper(void) { u8 i; u8* p=HI; text_=1; blank(); for (i=0;i<200;++i) { p[0]=i<30?3:7; p[1]=20; p+=40; } }
void look(u8 k) { const u8* b; u8* p; u8 n; if (k>3) return; text_=0; blank(); p=HI+14*40; b=BANDS[k]; while (*b) { for (n=*b;n;--n) { p[0]=b[1]; p[1]=b[2]+16; p+=40; } b+=3; } }
/* letters straight to the screen: 6 points wide, a line every 10 points */
void type(u8 x,u8 y,const char* t) { u8* d; const u8* f; u8 i,c; while (*t) { c=*t++; if (c>='a') c-=32; f=font8+(u16)(u8)(c-32)*8; d=HI+(u16)y*400+x; for (i=0;i<8;++i) { *d=(*f++>>1)|0x40; d+=40; } ++x; } }
static void ay(u8 r,u8 v) { VIA(15)=r; VIA(12)=0xFF; VIA(12)=0xDD; VIA(15)=v; VIA(12)=0xFD; VIA(12)=0xDD; }
static const u16 PERIOD[52]={956,902,851,804,758,716,676,638,602,568,536,506,478,451,426,402,379,358,338,319,301,284,268,253,239,225,213,201,190,179,169,159,150,142,134,127,119,113,106,100,95,89,84,80,75,71,67,63,60,56,53,50};
void voice(u8 n,u8 note,u8 loud) { u16 p; if (note==255) { ay(8+n,0); return; } p=PERIOD[note>51?51:note]; ay(n*2,(u8)p); ay(n*2+1,p>>8); ay(8+n,loud); }
void drum(u8 a) { if (a) { ay(6,12); ay(7,0x5C); ay(10,14); } else ay(7,0x78); }
void setup(void) { u8 i; memset((u8*)0xBF40,0,192); *(u8*)0xBFDF=0x1E; blank(); VIA(3)=0xFF; for (i=0;i<14;++i) ay(i,0); ay(7,0x78); }	/* 1E: 200 lines of points, 50 pictures a second; the rows of letters below stay black */
