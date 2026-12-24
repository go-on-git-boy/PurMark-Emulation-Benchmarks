/* plat.c : screen, clock and sound of the ZX Spectrum Next, pictures and letters */
#include "plat.h"
volatile u16 tick; pos gx0,gx1,gy,gy1; u8 gc,gstrip; static u8 back;
__sfr __banked __at 0x243B REGNO; __sfr __banked __at 0x253B REGVAL; __sfr __banked __at 0xFFFD AYREG; __sfr __banked __at 0xBFFD AYVAL;
static void reg(u8 r,u8 v) { REGNO=r; REGVAL=v; }
extern u8 base,sixty; extern const u8 font8[];
void blit(void); extern const u8* b_src; extern u8 b_x,b_y,b_w,b_h,b_skip,b_red;
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
/* the finished one is shown from the next picture on: banks 9 to 11 and 12 to 14 of 16 KB, pages of 8 KB from 18 and 24 */
void show(void) { u8 t; reg(0x12,back?12:9); t=(u8)tick; while (t==(u8)tick); back^=1; base=back?24:18; reg(0x69,0x80); }
void blank(void) { u8 i; for (i=0;i<2;++i) { gc=0; for (gy=0;gy<PH+HUDH;++gy) row(); show(); } }
void look(u8 k) { (void)k; }
void draw_init(void) {}
void sprite(u8 n,s16 x,s16 y,u8 red) { s16 a=0,b; u8 w=spr_w[n],h=spr_h[n]; const u8* s=spr_data+spr_off[n]; b=w; if (x<0) a=-x; if (x+w>PW) b=PW-x; if (a>=b) return; if (y<0) { if (-y>=h) return; s+=(u16)w*(u8)-y; h+=y; y=0; } if (y>=PH) return; if (y+h>PH) h=PH-y;
	b_src=s+a; b_x=x+a; b_y=y; b_w=b-a; b_h=h; b_skip=w-b_w; b_red=red; blit(); }
static void sign(u8 x,u8 y,u8 c,char t) { const u8* f=font8+(u16)(u8)((t>95?t-32:t)-32)*8; u8 i,j,b; for (j=0;j<8;++j,++y) { u8* p=at_(y)+x; b=*f++; for (i=0;i<8;++i,b<<=1) { if (b&128) *p=c; ++p; } } }
void letter(u8 x,u8 y,u8 c,char t) { sign(x*8,y*12+2,c,t); }
void hudtext(const char* t) { u8 x=8; for (;*t;++t,x+=9) sign(x,PH+(HUDH-8)/2,C_BAR,*t); }
u16 pixels(void) { u16 h=0; u8 y; u8 *p; u8 n; for (y=0;y<PH;++y) { p=at_(y); for (n=86;n;--n) { h=(h<<1|h>>15)+*p; p+=3; } } return h; }
static void ay(u8 r,u8 v) { AYREG=r; AYVAL=v; }
static const u16 PERIOD[52]={PERIODS};
void voice(u8 n,u8 note,u8 loud) { u16 p; if (note==255) { ay(8+n,0); return; } p=PERIOD[note>51?51:note]; ay(n*2,(u8)p); ay(n*2+1,p>>8); ay(8+n,loud); }
void drum(u8 a) { if (a) { ay(6,12); ay(7,0x1C); ay(10,14); } else ay(7,0x38); }
static const u8 RGB[16][3]={{0,0,0},{255,255,255},{210,40,40},{250,220,60},{60,90,220},{240,150,40},{20,120,40},{80,190,70},{110,110,120},{180,180,190},{130,80,40},{150,200,250},{100,150,235},{60,90,190},{170,70,190},{60,200,220}};
/* the 256 colours are all pairs of sixteen, mixed: red, green, blue with 3 bits each */
void setup(void) { u8 i=0,k,v[3]; reg(8,0x58); reg(0x2C,128); reg(0x2D,128); reg(0x2E,128); /* one sound chip; the four sample outputs at rest in the middle */
	for (k=0;k<14;++k) ay(k,0); ay(7,0x38);
	reg(0x14,0xE3); reg(0x4A,0); reg(0x15,0); reg(0x70,0); reg(0x16,0); reg(0x17,0); reg(0x71,0); reg(0x43,0x10); reg(0x40,0);
	do { for (k=0;k<3;++k) { v[k]=((u16)RGB[i>>4][k]+RGB[i&15][k])>>6; } reg(0x44,v[0]<<5|v[1]<<2|v[2]>>1); reg(0x44,v[2]&1); } while (++i);
	reg(0x1C,1); reg(0x18,0); reg(0x18,255); reg(0x18,0); reg(0x18,191); reg(0x68,0x80); REGNO=5; sixty=REGVAL&4; reg(0x12,9); back=1; base=24; }
