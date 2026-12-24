/* plat.c : screen, time and sound of the PC-8001 */
#include "plat.h"
#define VRAM ((u8*)0xE800)
#define LINE 120
u16 tick; static u8 paper,scene_; __sfr __at 0x30 MODE; __sfr __at 0x40 OUT; __sfr __at 0x50 CVAL; __sfr __at 0x51 CREG; __sfr __at 0x64 DADR; __sfr __at 0x65 DCNT; __sfr __at 0x68 DMODE;
#ifdef TIMES
static const u8 WORK[5]={0,0,0,0,0};
#else
static const u8 WORK[5]={T_FLIGHT-2,T_RACE-2,T_CROWD-2,T_BATTLE-2,0};
#endif
/* rows of signs and their colour: 32 * (1 blue, 2 red, 3 violet, 4 green, 5 light blue, 6 yellow, 7 white), 8: it is a colour, 16: blocks */
#define C(n) ((n)*32+24)
static const u8 BANDS[4][11]={ {10,C(7),14,C(4),1,C(7)-16,0},{10,C(2),14,C(4),1,C(7)-16,0},{14,C(7),8,C(6),2,C(4),1,C(7)-16,0},{12,C(5),12,C(6),1,C(7)-16,0} };
void draw_init(void); void wait(void); void copy_out(void);
u16 now(void) { wait(); return ++tick; }
/* the picture chip gets 80 signs and 20 pairs of place and colour for every row, by DMA. 25 rows of 8 lines or 20 rows of 10 */
static void chip(u8 rows) { u16 n=(rows==25?25*LINE:20*LINE)-1; DMODE=0x80; CREG=0; CVAL=0xCE; CVAL=rows==25?0x98:0x93; CVAL=rows==25?0x67:0x69; CVAL=rows==25?0xDE:0xBE; CVAL=0x53; DADR=0; DADR=(u16)VRAM>>8; DCNT=(u8)n; DCNT=(n>>8)|0x80; CREG=0x43; CREG=0x80; DMODE=0xE4; CREG=0x20; MODE=rows==25?1:0; }
static void row_(u8* d,u8 c) { u8 i; memset(d,c&16?0:32,80); d+=80; *d++=0; *d++=c; for (i=19;i;--i) { *d++=80; *d++=c; } }
void blank(void) { }
void look(u8 k) { const u8* b; u8* d=VRAM; u8 n,i; paper=k==4; scene_=k; if (paper) { for (i=0;i<20;++i) { row_(d,i==2?C(6)-16:C(7)-16); d+=LINE; } chip(20); return; } b=BANDS[k]; while (*b) { for (n=*b++;n;--n) { row_(d,*b); d+=LINE; } ++b; } chip(25); }
void show(void) { if (paper) return; OUT=0x20; copy_out(); OUT=0; tick+=WORK[scene_]; }	/* the PC-8001 has only one tone: a short one for every picture */
void type(u8 x,u8 y,const char* t) { u8* d=VRAM+(u16)y*LINE+x*2; while (*t) { *d=*t++; d+=2; } }
void name_(const char* t) { u8* d=VRAM+24*LINE; while (*t) *d++=*t++; bar_(0); }
void bar_(u8 n) { u8* d=VRAM+24*LINE+40; u8 i; n>>=1; for (i=0;i<32;++i) d[i]=i<=n?'#':'-'; }
void voice(u8 n,u8 note,u8 loud) { n; note; loud; }
void drum(u8 a) { a; }
void setup(void) { draw_init(); OUT=0; }
