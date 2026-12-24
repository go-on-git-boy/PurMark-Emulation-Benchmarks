/* plat.c : screen, time and sound of the Mattel Aquarius */
#include "plat.h"
#define VRAM ((u8*)0x3000)
#define COLOR ((u8*)0x3400)
u16 tick; u16 half; static u8 paper,scene_; void draw_init(void); void copy_out(void); void wait(void); void tone(void);
#ifdef TIMES
static const u8 WORK[5]={0,0,0,0,0};
#else
static const u8 WORK[5]={T_FLIGHT-2,T_RACE-2,T_CROWD-2,T_BATTLE-2,0};
#endif
/* rows of signs, colour of the points * 16 + colour of the paper: 0 black, 1 red, 2 green, 3 yellow, 4 blue, 6 light blue, 7 white. The first row has the name and the bar; its first sign is the border as well */
static const u8 BANDS[5][11]={ {1,0x70,10,0x74,14,0x20,0},{1,0x70,10,0x16,14,0x20,0},{1,0x70,14,0x74,8,0x30,2,0x20,0},{1,0x70,12,0x60,12,0x30,0},{5,0x34,20,0x74,0} };
u16 now(void) { wait(); return ++tick; }
void blank(void) { memset(VRAM,32,1000); }
void look(u8 k) { const u8* b=BANDS[k]; u8* d=COLOR; u16 n; paper=k==4; scene_=k; blank(); while (*b) { n=*b++*40; memset(d,*b++,n); d+=n; } }
void show(void) { u8 i; if (paper) return; for (i=6;i;--i) music(); copy_out(); if (half) tone(); tick+=WORK[scene_]; }	/* the loudspeaker needs the processor: a short note after every picture */
void type(u8 x,u8 y,const char* t) { u8* d=VRAM+(u16)y*40+x; while (*t) *d++=*t++; }
void bar_(u8 n) { u8* d=VRAM+20; u8 i; n=(u8)(n+3)>>2; for (i=0;i<16;++i) d[i]=i<n?0xFF:0xAC; }
static const u16 PERIOD[12]={1053,994,938,885,836,789,744,703,663,626,591,558};
void voice(u8 n,u8 note,u8 loud) { u16 p; u8 o; if (n) return; if (note==255||loud<8) { half=0; return; } p=PERIOD[note%12]; for (o=note/12;o;--o) p>>=1; half=p; }
void setup(void) { draw_init(); blank(); }
