/* plat.c : screen, clock and sound of the Tiki 100 */
#include "plat.h"
extern u8 old[5504],bands[256],which[172];
void draw_init(void); void copy_out(void); void outp(u8 port,u8 v); void wipe(void); void find(void);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
/* a colour: red, green and blue in three, three and two bits, as the picture chip wants it */
#define RGB(r,g,b) ((r)<<5|(g)<<2|(b))
/* parts of the way down: lines, paper, ink */
static const u8 BANDS[5][25]={
{40,RGB(0,0,2),RGB(7,7,3),24,RGB(1,1,3),RGB(7,7,2),12,0,RGB(7,6,0),30,0,RGB(3,7,1),54,0,RGB(0,5,0),12,0,RGB(7,7,3),0},
{40,RGB(1,5,3),RGB(1,2,2),24,RGB(4,7,3),RGB(1,3,1),24,0,RGB(0,5,0),36,0,RGB(1,6,0),36,0,RGB(3,7,1),12,0,RGB(7,7,3),0},
{40,RGB(1,5,3),RGB(1,1,1),34,RGB(4,7,3),RGB(1,2,0),22,RGB(3,7,1),RGB(0,2,0),48,0,RGB(7,7,1),16,0,RGB(7,3,0),12,0,RGB(7,7,3),0},
{20,0,RGB(2,2,3),24,0,RGB(3,5,3),56,0,RGB(6,6,3),30,0,RGB(7,6,1),30,0,RGB(6,4,0),12,0,RGB(7,7,3),0},
{20,RGB(0,0,2),RGB(7,7,0),12,RGB(0,0,1),RGB(7,7,3),140,RGB(0,0,1),RGB(7,7,3),0} };
#define MODE 0x30	/* 256 points of sixteen colours */
static void colour(u8 n,u8 v) { volatile u8 w; outp(0x14,~v); outp(0x0C,0x80|MODE|n); for (w=0;w<30;++w) ; outp(0x0C,MODE|n); }	/* the chip takes it at the end of a line */
void blank(void) { u8 i; for (i=0;i<16;++i) colour(i,0); }
void look(u8 k) { const u8* p=BANDS[k]; u8 c=1,b=0,y=0,n,i,v[4]; blank();
	while ((n=*p)) { for (i=0;i<16;++i) { v[0]=i&8?c+1:c; v[1]=i&4?c+1:c; v[2]=i&2?c+1:c; v[3]=i&1?c+1:c; bands[b++]=v[1]<<4|v[0]; bands[b++]=v[3]<<4|v[2]; } while (n--) which[y++]=b-32; p+=3; c+=2; }
	memset(old,0,sizeof old); wipe(); p=BANDS[k]; c=1; while (*p) { colour(c,p[1]); colour(c+1,p[2]); p+=3; c+=2; } }
void show(void) { copy_out(); }
extern const u16 PERIOD[52];
static void ay(u8 r,u8 v) { outp(0x16,r); outp(0x17,v); }
void voice(u8 n,u8 note,u8 loud) { if (note==255) { ay(8+n,0); return; } if (note>51) note=51; { u16 p=PERIOD[note]; p+=p>>3; ay(n*2,p); ay(n*2+1,p>>8); ay(7,0x78); ay(8+n,loud); } }	/* 2 MHz */
void drum(u8 a) { if (a) { ay(6,12); ay(7,0x5C); ay(10,14); } else ay(7,0x78); }
void setup(void) { u8 i; find(); for (i=0;i<14;++i) ay(i,0); ay(7,0x78); ay(14,0); draw_init(); blank(); }	/* the sound chip's port moves the picture up and down */
