/* plat.c : screen, clock and sound of the Sony SMC-777 */
#include "plat.h"
extern u8 old[5504],bands[256],which[172];
void draw_init(void); void copy_out(void); void outp(u8 port,u8 v); void out16(u16 port,u8 v); void wipe(void);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
/* the sixteen colours that the computer has by itself */
enum { BLACK,BLUE,GREEN,CYAN,RED,VIOLET,YELLOW,WHITE,DGREEN,SEA,ORANGE,AMBER,NAVY,SKY_,PINK,GREY };
/* parts of the way down: lines, colour of the paper, of the points */
static const u8 BANDS[5][22]={
{40,NAVY,WHITE,24,SKY_,WHITE,12,BLACK,AMBER,84,BLACK,GREEN,12,BLACK,WHITE,0},
{40,SKY_,NAVY,24,CYAN,DGREEN,40,BLACK,GREEN,56,BLACK,YELLOW,12,BLACK,WHITE,0},
{40,SKY_,NAVY,34,CYAN,DGREEN,22,GREEN,DGREEN,48,BLACK,YELLOW,16,BLACK,ORANGE,12,BLACK,WHITE,0},
{20,BLACK,NAVY,24,BLACK,SKY_,56,BLACK,WHITE,30,BLACK,AMBER,30,BLACK,ORANGE,12,BLACK,WHITE,0},
{20,NAVY,YELLOW,152,BLACK,WHITE,0} };
static void crt(u8 r,u8 v) { outp(0x18,r); outp(0x19,v); }
void blank(void) { }
void look(u8 k) { const u8* p=BANDS[k]; u8 b=0,y=0,n,i,v[4],c,d;
	while ((n=*p)) { c=p[1]; d=p[2]; for (i=0;i<16;++i) { v[0]=i&8?d:c; v[1]=i&4?d:c; v[2]=i&2?d:c; v[3]=i&1?d:c; bands[b++]=v[0]<<4|v[1]; bands[b++]=v[2]<<4|v[3]; } while (n--) which[y++]=b-32; p+=3; }
	memset(old,0,sizeof old); wipe(); }
void show(void) { copy_out(); }
/* the sound chip SN76489, 4 MHz */
extern const u16 PERIOD[52];
void voice(u8 n,u8 note,u8 loud) { u16 p; if (note==255) { outp(0x53,0x9F|n<<5); return; } if (note>51) note=51; p=PERIOD[note]; p+=p>>3; if (p>1023) p>>=1; outp(0x53,0x80|n<<5|p&15); outp(0x53,p>>4); outp(0x53,0x90|n<<5|15-loud); }
void drum(u8 a) { if (a) { outp(0x53,0xE5); outp(0x53,0xF3); } else outp(0x53,0xFF); }
void setup(void) { u16 i; u8 k; static const u8 CRT[16]={127,80,100,8,31,6,25,28,0,7,0x20,0,0,0,0,0};
	for (k=0;k<4;++k) outp(0x53,0x9F|k<<5); outp(0x20,0); outp(0x51,6); outp(0x51,7); outp(0x23,0);
	for (k=0;k<16;++k) crt(k,CRT[k]);
	for (i=0;i<2048;++i) { out16((i<<8)|(i>>8),32); out16((i<<8)|(i>>8)|8,0); } for (k=0;k<8;++k) out16((u16)k<<8|0x11,0); 	/* no letters: sign 32 is empty */
	i=0; do out16(i<<8|(i>>8)|0x80,0); while (++i<0x8000);
	draw_init(); outp(0x21,1); }
