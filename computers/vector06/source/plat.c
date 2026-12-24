/* plat.c : screen, clock and sound of the Vector-06C */
#include "plat.h"
#include "letters.h"
extern u8 buf[]; extern u16 tick; extern u8 play,beat,note; void copy_out(void); void palette(void); void quiet(void);
extern u8 pal[16];
static u8* vp; static u8 i,j,k,c; extern u8 bv,bn; extern u8* bp; void band(void);
/* bands of lines from the top: where a band ends / 8, its number 0 to 7. Colours of the paper and of the points for each band: 2 bits blue, 3 green, 3 red */
#define C(r,g,b) ((b)<<6|(g)<<3|(r))
static const u8 BANDS[5][10]={ {4,0,8,1,13,2,20,3,28,4},{5,0,10,1,16,3,22,4,28,5},{6,0,12,1,18,2,26,3,28,4},{7,0,14,1,21,2,26,3,28,4},{2,0,30,1,30,1,30,1,30,1} };
static const u8 PAPER[5][6]={ {C(1,1,2),C(1,2,3),C(2,4,3),C(0,2,0),C(0,1,0),0}, {C(1,1,2),C(3,2,2),C(0,3,0),C(0,2,0),C(0,1,0),C(0,1,0)}, {C(0,0,1),C(1,0,2),C(2,1,2),C(1,1,1),C(1,1,0),0}, {C(1,1,1),C(2,1,1),C(2,2,1),C(1,1,0),C(0,1,0),0}, {C(1,2,2),C(0,0,1),0,0,0,0} };
static const u8 INK[5][6]={ {C(7,7,3),C(7,7,3),C(6,7,1),C(2,7,1),C(4,7,0),0}, {C(7,6,1),C(7,4,1),C(6,6,2),C(7,7,2),C(7,7,3),C(7,7,3)}, {C(7,5,1),C(7,3,2),C(7,5,1),C(7,7,3),C(3,7,1),0}, {C(4,4,3),C(6,5,2),C(7,6,2),C(6,5,1),C(4,3,1),0}, {C(7,7,1),C(7,7,3),0,0,0,0} };
u16 now(void) { static u16 a; do a=tick; while (a!=tick); return a; }
static void plane(u8 v) { u8 e,q; c=0; for (j=0;j<5;++j) { e=BANDS[k][j*2]; q=BANDS[k][j*2+1]&v?255:0; if (e>c) { bv=q; bn=e-c; bp=vp-((u16)c<<3)-1; band(); c=e; } } bv=0; bn=32-c; bp=vp-((u16)c<<3)-1; band(); }
void look(u8 a) { k=a; for (i=0;i<16;++i) pal[i]=0; palette(); bv=0; bn=32; bp=(u8*)0x80FF; band();
	vp=(u8*)0xA100; plane(4); vp=(u8*)0xC100; plane(2); vp=(u8*)0xE100; plane(1);
	for (i=0;i<6;++i) { pal[i]=PAPER[k][i]; pal[i+8]=INK[k][i]; } pal[7]=C(1,1,1); pal[15]=C(7,7,3); palette(); }
void show(void) { copy_out(); }
void type(u8 x,u8 y,const char* t) { u8* d; const u8* f; d=(u8*)0x8000+((u16)x<<8)+(255-(y==15?240:y<<4)-4); while (*t) { if (*t>32) { f=FONT+((u16)(*t-33)<<3); for (i=0;i<8;++i) *d--=*f++; d+=8; } d+=256; ++t; } }
void gauge(u8 a) { vp=(u8*)0x900A; for (i=0;i<=a;++i) { if (i>15) break; vp[0]=0x7E; vp[-1]=0x7E; vp[-2]=0x7E; vp[-3]=0x7E; vp[-4]=0x7E; vp+=256; } }
void song(u8 on) { beat=0; note=0; play=on; }
void hush(void) { play=0; quiet(); }
