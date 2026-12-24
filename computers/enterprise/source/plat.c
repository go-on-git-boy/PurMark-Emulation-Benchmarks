/* plat.c : screen, clock and sound of the Enterprise */
#include "plat.h"
#define LPT ((u8*)0xB000)
volatile u16 tick;
void draw_init(void); void copy_out(void); void outp(u8 port,u8 v);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
/* a colour: red, green and blue in three, three and two bits, spread out as the picture chip wants it */
#define RGB(r,g,b) ((r)>>2&1|((g)>>2&1)<<1|((b)>>1&1)<<2|((r)>>1&1)<<3|((g)>>1&1)<<4|((b)&1)<<5|((r)&1)<<6|((g)&1)<<7)
/* parts of the way down: lines, paper, ink */
static const u8 BANDS[5][25]={
{40,RGB(0,0,2),RGB(7,7,3),24,RGB(1,1,3),RGB(7,7,2),12,0,RGB(7,6,0),30,0,RGB(3,7,1),54,0,RGB(0,5,0),12,0,RGB(7,7,3),0},
{40,RGB(1,5,3),RGB(1,2,2),24,RGB(4,7,3),RGB(1,3,1),24,0,RGB(0,5,0),36,0,RGB(1,6,0),36,0,RGB(3,7,1),12,0,RGB(7,7,3),0},
{40,RGB(1,5,3),RGB(1,1,1),34,RGB(4,7,3),RGB(1,2,0),22,RGB(3,7,1),RGB(0,2,0),48,0,RGB(7,7,1),16,0,RGB(7,3,0),12,0,RGB(7,7,3),0},
{20,0,RGB(2,2,3),24,0,RGB(3,5,3),56,0,RGB(6,6,3),30,0,RGB(7,6,1),30,0,RGB(6,4,0),12,0,RGB(7,7,3),0},
{20,RGB(0,0,2),RGB(7,7,0),12,RGB(0,0,1),RGB(7,7,3),140,RGB(0,0,1),RGB(7,7,3),0} };
/* the list of the picture chip: 16 bytes for each part. How many lines, kind, edges left and right, address */
static u8* part(u8* l,u8 n,u8 kind,u8 left,u8 right,u16 at,u8 paper,u8 ink) { u8 i; for (i=0;i<16;++i) l[i]=0; l[0]=-n; l[1]=kind; l[2]=left; l[3]=right; l[4]=at; l[5]=at>>8; l[8]=paper; l[9]=ink; return l+16; }
static void list(const u8* p,u8 dark) { u8* l=LPT; u16 at=0x8000; u8 n; l=part(l,40,0x02,63,0,0,0,0); while ((n=*p)) { l=part(l,n,0x0E,15,47,at,dark?0:p[1],dark?0:p[2]); at+=(u16)n*32; p+=3; }
	l=part(l,53,0x02,63,0,0,0,0); l=part(l,3,0x00,63,0,0,0,0); l=part(l,4,0x80,6,63,0,0,0); l=part(l,1,0x00,63,32,0,0,0); part(l,39,0x03,63,0,0,0,0); }
void blank(void) { memset((u8*)0x8000,0,5504); list(BANDS[4],1); }
void look(u8 k) { list(BANDS[k],0); }
void show(void) { copy_out(); }
extern const u16 PERIOD[52];
void voice(u8 n,u8 note,u8 loud) { u16 p; if (note==255) { outp(0xA8+n,0); outp(0xAC+n,0); return; } if (note>51) note=51; p=PERIOD[note]; p+=(p>>3)-1; outp(0xA0+n*2,p); outp(0xA1+n*2,p>>8); outp(0xA8+n,loud*3); outp(0xAC+n,loud*3); }
void drum(u8 a) { a=a?40:0; outp(0xAB,a); outp(0xAF,a); }
void setup(void) { u8 i; draw_init(); for (i=0xA0;i<0xB0;++i) outp(i,0); outp(0xB5,0); blank(); outp(0x81,0); outp(0x80,0); outp(0x82,0x00); outp(0x83,0x0B|0xC0); outp(0x83,0xCB); }
