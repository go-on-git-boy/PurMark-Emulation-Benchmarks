/* plat.c : screen, time and sound of the PMD 85 */
#include "plat.h"
#include "letters.h"
#define LINE(y) ((u8*)0xC000+((u16)(y)<<6))
extern u16 tick,half; extern u8 dim[56]; void copy_out(void); void clear_screen(void); void wait(void); void tone(void);
static u8 i,j,play,beat,scene_; static u8* d;
#ifdef TIMES
static const u8 WORK[5]={0,0,0,0,0};
#else
static const u8 WORK[5]={T_FLIGHT-2,T_RACE-2,T_CROWD-2,T_BATTLE-2,0};
#endif
/* lines of blocks with half brightness, from - to, twice in every scene */
static const u8 DIM[4][4]={ {0,0,30,56},{0,12,26,56},{0,35,50,56},{0,14,38,56} };
static const u16 NOTE[8]={81,68,54,46,61,51,41,34};	/* half waves in steps of 24 clocks */
u16 now(void) { wait(); return ++tick; }
void look(u8 k) { scene_=k; clear_screen(); for (i=0;i<56;++i) dim[i]=k<4&&(i>=DIM[k][0]&&i<DIM[k][1]||i>=DIM[k][2]&&i<DIM[k][3])?128:0;
	if (k<4) for (d=(u8*)0xC006,i=0;i<224;++i) { d[0]=8; d[35]=4; d+=64; } }
void show(void) { copy_out(); if (play) { half=NOTE[(beat>>2^beat<<1)&7]; ++beat; tone(); } tick+=WORK[scene_]; }	/* the loudspeaker needs the processor: a short note after every picture */
void type(u8 x,u8 y,const char* t) { u8* p; const u8* f; p=LINE((y<<4)+(y==15?0:4))+8+x; while (*t) { if (*t>32) { f=FONT+((u16)(*t-33)<<3); d=p; for (i=0;i<8;++i) { *d=*f++; d+=64; } } ++p; ++t; } }
void gauge(u8 a) { d=LINE(242)+24; for (j=0;j<=a;++j) { if (j>15) break; d[0]=31; d[64]=31; d[128]=31; d[192]=31; d[256]=31; ++d; } }
void song(u8 on) { beat=0; play=on; }
void hush(void) { play=0; }
