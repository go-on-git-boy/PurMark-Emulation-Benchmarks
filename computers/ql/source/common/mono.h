/* mono.h : for black and white screens. A colour is one of 17 greys, 0 black to 16 white */
enum { C_BLACK=0,C_GRID=16,C_SHIP=0,C_RIDGE=0,C_BAR=16,C_HILL=7,C_HILL2=6,C_GRASS1=9,C_GRASS2=11,C_EDGE1=3,C_EDGE2=16,C_ROAD=5,C_MARK=16,C_AIR=14,C_TOP=16,C_BLOCK=5,C_CEIL=2,C_FLOOR=4,C_WALL1=12,C_WALL2=9,C_WALL3=14,C_WALL4=8,C_WALL5=6,C_WALL6=10,C_T0=16,C_T1=16,C_T2=16,C_T3=16,C_T4=16 };
#ifndef PAGEBAR
#define PAGEBAR (PH>200?18:8)
#endif
#ifdef GAME
static const u8 LANDC[8]={1,2,4,5,6,8,10,12};
static const u8 SHIPC[3][2]={{16,12},{4,8},{14,10}};
static void sky(u8 k) { s16 h=k==1?PH-RL:k==2?Y(97):k==3?0:Y(95),y; for (y=0;y<h;++y) { u8 i=9+(s16)(y*12/PH); gc=i>14?14:i; gy=y; row(); } }
static void page(void) { for (gy=0;gy<PH+HUDH;++gy) { gc=0; row(); }
#ifndef PAGES20
	gc=16; gx0=PW/32; gx1=PW-PW/32-1; for (gy=(PH+HUDH)/16+PAGEBAR;gy<(PH+HUDH)/16+PAGEBAR+(PH>200?2:1);++gy) span();
#endif
	}
#endif
#define SKY(k) sky(k)
#define PAGE() page()
