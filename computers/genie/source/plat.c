/* plat.c : screen, time and sound of the Colour Genie */
#include "plat.h"
#include "quad.h"
#define LETTERS ((u8*)0x4400)
#define PIC ((u8*)0x4800)
#define COLOR ((u8*)0xF000)
u16 tick; static u8 paper,scene_; __sfr __at 0xF8 REG; __sfr __at 0xF9 VAL; __sfr __at 0xFA CREG; __sfr __at 0xFB CVAL; __sfr __at 0xFF MODE;
#ifdef TIMES
static const u8 WORK[5]={0,0,0,0,0};
#else
static const u8 WORK[5]={T_FLIGHT-2,T_RACE-2,T_CROWD-2,T_BATTLE-2,0};
#endif
/* colours: 0 black, 1 blue, 2 orange, 3 green */
static const u8 BANDS[4][10]={ {38,2,1,50,3,0,0},{35,2,1,53,3,0,0},{52,2,1,36,3,0,0},{44,2,0,44,3,0,0} };
/* the picture chip: 71 signs in a line, 40 of them seen; 32 rows of 8 lines for letters, 96 rows of 2 lines for the picture */
static const u8 CRT[2][16]={ {70,40,52,0x35,127,31,96,115,0,1,0x20,0,0x08,0,0,0},{70,40,52,0x35,38,0,32,35,0,7,0x20,0,0x04,0,0,0} };
void draw_init(void); void wait(void);
u16 now(void) { wait(); return ++tick; }
void blank(void) { if (paper) memset(LETTERS,32,1280); else memset(PIC,0,4000); }
void look(u8 k) { u8 i; const u8* p; paper=k==4; scene_=k; if (!paper) colours(BANDS[k]); blank(); p=CRT[paper]; for (i=0;i<16;++i) { CREG=i; CVAL=*p++; } MODE=paper?0:0x20; }
void show(void) { u8 i; if (paper) return; for (i=6;i;--i) music(); copy_out(); music(); tick+=WORK[scene_]; }	/* a note for every step */
void type(u8 x,u8 y,const char* t) { u8* d=LETTERS+(u16)y*40+x; while (*t) *d++=*t++; }
void name_(const char* t) { u8 *d=PIC+88*40,*e; const u8* f; u8 i; while (*t) { f=font8+(u16)(u8)(*t++-32)*8+1; e=d; d+=2; for (i=0;i<7;++i) { e[0]=wide(*f>>4,2); e[1]=wide(*f&15,2); ++f; e+=40; } } bar_(0); }
void bar_(u8 n) { u8* d=PIC+91*40+22; u8 i; n>>=2; for (i=0;i<16;++i) d[i]=i<=n?0xAA:0x44; }
static void ay(u8 r,u8 v) { REG=r; VAL=v; }
static const u16 PERIOD[12]={2118,2000,1887,1782,1682,1587,1498,1414,1335,1260,1189,1122};
void voice(u8 n,u8 note,u8 loud) { u16 p; u8 o; if (note==255) { ay(8+n,0); return; } p=PERIOD[note%12]; for (o=note/12;o;--o) p>>=1; ay(n*2,(u8)p); ay(n*2+1,p>>8); ay(8+n,loud); }
void drum(u8 a) { if (a) { ay(6,12); ay(7,0x5C); ay(10,14); } else ay(7,0x78); }
void setup(void) { u8 i; draw_init(); for (i=0;i<14;++i) ay(i,0); ay(7,0x78); memset(COLOR,3,1024); }
