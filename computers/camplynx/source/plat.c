/* plat.c : screen, time and sound of the Camputers Lynx 96K */
#include "plat.h"
u16 tick,half; static u8 scene_; u8 mode[3][172]; void draw_init(void); void planes(void); void wait(void); void tone(void); void dark(void);
#ifdef TIMES
static const u8 WORK[5]={0,0,0,0,0};
#else
static const u8 WORK[5]={T_FLIGHT-2,T_RACE-2,T_CROWD-2,T_BATTLE-2,0};
#endif
/* number of lines, colour of the points, colour of the paper: 1 red, 2 green, 4 blue */
static const u8 BANDS[5][13]={ {72,7,4,88,2,0,12,7,0,0},{64,4,6,96,2,0,12,7,0,0},{96,7,4,64,3,0,12,7,0,0},{80,6,0,80,3,0,12,7,0,0},{24,3,4,148,7,4,0} };
u16 now(void) { wait(); return ++tick; }
void blank(void) { dark(); }
/* for each plane (blue, red, green) and line: 0 stays as it is, 1 the picture, 2 the picture turned round, 3 filled once and then 0 */
void look(u8 k) { const u8* b=BANDS[k]; u8 y=0,n,p,m,v; scene_=k; dark(); while ((n=*b++)) { for (p=0;p<3;++p) { m=p==0?4:p==1?1:2; v=b[0]&m?(b[1]&m?3:1):(b[1]&m?2:0); memset(mode[p]+y,v,n); } y+=n; b+=2; } }
void show(void) { u8 i; planes(); if (scene_==4) return; for (i=8;i;--i) music(); if (half) tone(); tick+=WORK[scene_]; }	/* the loudspeaker needs the processor: a short note after every picture */
static const u16 PERIOD[12]={1177,1111,1049,990,934,882,832,786,741,700,660,623};
void voice(u8 n,u8 note,u8 loud) { u16 p; u8 o; if (n) return; if (note==255||loud<8) { half=0; return; } p=PERIOD[note%12]; for (o=note/12;o;--o) p>>=1; half=p; }
void setup(void) { draw_init(); }
