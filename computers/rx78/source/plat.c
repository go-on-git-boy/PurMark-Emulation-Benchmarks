/* plat.c : screen, clock and sound of the Bandai RX-78 */
#include "plat.h"
#define VRAM ((u8*)0xEC00)
#define REV ((u8*)0xE800)
volatile u16 tick; u8 lut[20]; __sfr __at(0xFF) PSG;
void draw_init(void); void copy_out(void); void outp(u8 port,u8 v);
/* not memset: that would read the screen's memory back */
static void fill(u8* p,u8 v,u16 n) { do *p++=v; while (--n); }
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
/* a colour: red 1 or 17, green 2 or 34, blue 4 or 68, dark or bright. The first three planes are inks, the others papers, and one colour behind it all */
enum { K=0,DB=4,DR=1,DG=2,DC=6,DY=3,GY=7,B=68,R=17,G=34,C=102,Y=51,W=119 };
static const u8 PAL[5][7]={ {W,Y,G,DB,K,K,K}, {K,DG,G,C,K,K,K}, {DG,Y,W,C,G,K,K}, {C,W,Y,K,K,K,K}, {Y,W,W,DB,K,K,K} };
/* parts of the way down: lines, ink 0 to 2, paper 3 to 5 or 6 for the colour behind */
static const u8 BANDS[5][19]={ {64,0,3, 16,1,6, 80,2,6, 12,0,6, 0}, {40,0,3, 24,1,3, 96,2,6, 12,2,6, 0}, {62,0,3, 34,0,4, 26,1,6, 50,2,6, 0}, {52,0,6, 68,1,6, 40,2,6, 12,1,6, 0}, {20,0,3, 152,1,3, 0} };
static void palette(const u8* p) { u8 i; for (i=0;i<6;++i) outp(0xF5+i,p?p[i]:0); outp(0xFC,p?p[6]:0); }
void blank(void) { palette(0); outp(0xF2,63); fill(VRAM,0,0x1400); }
void look(u8 k) { const u8* p=BANDS[k]; u8 *l=lut,*v=VRAM+0x2C0+6*24,n; while ((n=*p)) { *l++=n; *l++=1<<p[1]; if (p[2]<6) { outp(0xF2,1<<p[2]); fill(v,255,(u16)n*24); } v+=(u16)n*24; p+=3; } *l=0; palette(PAL[k]); }
void show(void) { copy_out(); }
extern const u16 PERIOD[52];
void voice(u8 n,u8 note,u8 loud) { u16 p; n<<=5; if (note==255) { PSG=0x9F|n; return; } if (note>51) note=51; p=PERIOD[note]; if (p>1023) p>>=1; PSG=0x80|n|(p&15); PSG=p>>4; PSG=0x90|n|(15-loud); }
void drum(u8 a) { if (a) { PSG=0xE5; PSG=0xF3; } else PSG=0xFF; }
void setup(void) { u8 i=0; do { u8 b,r=0; for (b=0;b<8;++b) if (i&(1<<b)) r|=128>>b; REV[i]=r; } while (++i); draw_init(); outp(0xFE,63); outp(0xFB,7); PSG=0x9F; PSG=0xBF; PSG=0xDF; PSG=0xFF; blank(); }
