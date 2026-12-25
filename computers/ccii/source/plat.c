/* plat.c : screen and clock of the Compucolor II, which has no sound */
#include "plat.h"
extern u16 tick; extern u8 fore[32],back[32]; void copy_out(void);
#define SCREEN ((u8*)0x6000)	/* two bytes a place: the letter, then its colour in bits 0 to 2 and the colour of the ground in bits 3 to 5 */
static u8 i,j,k_;
/* lines of blocks, colour of the points, colour behind them: 0 black, 1 red, 2 green, 3 yellow, 4 blue, 5 violet, 6 light blue, 7 white */
static const u8 LOOK[4][13]={ {11,7,4,21,2,0,0},{10,6,4,22,2,0,0},{8,6,4,10,2,4,14,3,0,0},{10,5,0,12,7,0,10,1,0,0} };
u16 now(void) { poll(); return tick; }
void look(u8 k) { static const u8* p; static u8* q; k_=k; j=0;
	if (k<4) { p=LOOK[k]; while (*p) { for (i=*p;i;--i) { fore[j]=p[1]<<3; back[j]=p[2]<<3; ++j; } p+=3; } }
	else for (;j<32;++j) back[j]=0;
	back[31]=k<4?7:0; q=SCREEN;
	for (j=0;j<32;++j) { for (i=0;i<64;++i) { *q++=32; *q++=back[j]; } poll(); } }
void show(void) { copy_out(); }
void type(u8 x,u8 y,const char* t) { static u8* d; static u8 c; if (k_<4) { d=SCREEN+31*128+6; while (*t) { *d=*t++; d+=2; } return; }
	d=SCREEN+((u16)y<<8)+24+x+x; c=y<2?3:7; while (*t) { d[0]=d[128]=*t++|0x80; d[1]=d[129]=c; d+=2; poll(); } }	/* the pages in letters twice as high */
void gauge(u8 a) { if (a<16) SCREEN[31*128+77+(a<<1)]=fore[30]; }
void song(u8 on) { on; }
void hush(void) { }
