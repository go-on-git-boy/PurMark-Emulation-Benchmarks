/* plat.c : screen, clock and sound of the Videoton TVC */
#include "plat.h"
#define TAB ((u8*)0xE000)
volatile u16 tick; u8 lut[20];
void draw_init(void); void copy_out(void); void outp(u8 port,u8 v);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
/* a colour: 64 bright, 16 green, 4 red, 1 blue. Four for each scene */
enum { K=0,DB=1,DR=4,DG=16,DC=17,DY=20,GY=21,B=65,R=68,M=69,G=80,C=81,Y=84,W=85 };
static const u8 PAL[5][4]={ {K,DB,G,W}, {K,C,DG,W}, {K,C,G,Y}, {K,DB,GY,Y}, {DB,Y,W,K} };
/* parts of the way down: lines, paper, ink (four at the most) */
static const u8 BANDS[5][16]={ {64,1,3, 42,0,3, 54,0,2, 12,0,3, 0}, {40,1,0, 24,1,2, 96,0,2, 12,0,3, 0}, {64,1,0, 32,2,0, 64,0,3, 12,0,2, 0}, {52,0,1, 68,0,2, 40,0,3, 12,0,2, 0}, {20,0,1, 152,0,2, 0} };
static void palette(const u8* p) { u8 i; for (i=0;i<4;++i) outp(0x60+i,p?p[i]:0); }
void blank(void) { palette(0); memset((u8*)0x8000,0,16384); }
void look(u8 k) { const u8* p=BANDS[k]; u8 *l=lut,*t=TAB,n,i,h,paper,ink; 
	while ((n=*p)) { paper=p[1]; ink=p[2]; p+=3; *l++=n; *l++=(u16)t>>8; for (h=0;h<2;++h) for (i=0;;) { u8 a=h?i<<4:i&0xF0,b=~a&0xF0,v=0; if (ink&1) v=a; if (paper&1) v|=b; if (ink&2) v|=a>>4; if (paper&2) v|=b>>4; *t++=v; if (!++i) break; } } *l=0;
	{ u8 v=PAL[k][BANDS[k][1]]; memset(buf,0,5504); copy_out(); outp(0,(k==1||k==2)?0:v<<1); } palette(PAL[k]); }
void show(void) { copy_out(); }
extern const u16 PERIOD[52];
void voice(u8 n,u8 note,u8 loud) { u16 p; if (n) return; if (note==255||loud<9) { outp(5,0); outp(6,1); return; } if (note>51) note=51; p=PERIOD[note]; p=4096-(p+(p>>1)+(p>>2)); outp(4,p); outp(5,(u8)(p>>8)|0x10); outp(6,1|(loud-6)<<2); }
void setup(void) { draw_init(); outp(5,0); outp(6,1); blank(); }
