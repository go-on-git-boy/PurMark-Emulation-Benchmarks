/* plat.c : screen, clock and sound of the Research Machines 380Z with the high resolution board: 320 by 192 points in four colours */
#include "plat.h"
#define IO(n) (*(volatile u8*)(0xFB00+(n)))	/* 0, 1: the board; FC to FF: the computer */
volatile u16 tick; extern u16 half; extern u8 old[5504],which[256],wide[512];
void draw_init(void); void copy_out(void); void tone(void); void wipe(u8* p,u8 pages);
u16 now(void) { poll(); return tick; }
/* a colour as the board wants it: green, red, green, blue, red, green, blue, red, the heavy bits first */
#define RGB(r,g,b) (((g)&4)<<5|((r)&4)<<4|((g)&2)<<4|((b)&2)<<3|((r)&2)<<2|((g)&1)<<2|((b)&1)<<1|((r)&1))
static void colour(u8 n,u8 v) { n<<=4; IO(1)=n|(v&15); IO(0)=2; IO(0)=3; IO(1)=n|(v>>4); IO(0)=1; IO(0)=3; }
/* the three colours of the scene, then how many lines and which colour */
static const u8 LOOK[5][12]={ {RGB(7,7,3),RGB(1,7,0),0, 90,1,82,2,12,1,0}, {RGB(2,6,3),RGB(1,6,0),RGB(7,7,2), 74,1,96,2,12,3,0}, {RGB(3,6,3),RGB(7,6,0),RGB(7,7,3), 106,1,64,2,12,3,0}, {RGB(7,7,3),RGB(3,5,3),RGB(7,5,0), 50,1,50,2,70,3,12,1,0}, {RGB(7,7,0),RGB(7,7,3),0, 30,1,156,2,0} };
static void empty(void) { u8 i; for (i=0;i<12;++i) { IO(1)=i; wipe((u8*)0xF000,5); } }
void blank(void) { empty(); wipe(old,22); }
void look(u8 k) { const u8* p=LOOK[k]; u8 y=0,n; IO(0)=3; for (n=0;n<3;++n) colour(n+1,p[n]); IO(0)=7; p+=3; while ((n=*p)) { while (n--) which[y++]=p[1]*0x55; p+=2; } }
static u16 note_;
void show(void) { copy_out(); half=note_; tone(); }	/* the loudspeaker needs the processor: a short piece of the tune after every picture */
static const u16 PERIOD[12]={885,835,788,744,702,663,626,591,557,526,497,469};
void voice(u8 n,u8 note,u8 loud) { u16 p; u8 o; if (n) return; if (note==255||loud<8) { note_=0; return; } p=PERIOD[note%12]; for (o=note/12;o;--o) p>>=1; note_=p; }
void setup(void) { u8 i=0,k,a,b; draw_init(); do { a=b=0; for (k=0;k<4;++k) { if (i&(u8)(128>>k)) a|=(u8)(3<<k*2); if (i&(u8)(8>>k)) b|=(u8)(3<<k*2); } wide[i]=a; wide[256+i]=b; } while (++i);
	IO(0xFC)=0x83; IO(0xFD)=0x80; IO(0)=3; colour(0,0); IO(0)=7; blank(); }	/* memory everywhere, no single steps, 40 letters a line; no letters over the picture */
