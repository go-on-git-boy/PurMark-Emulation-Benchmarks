/* plat.c : screen, clock and sound of the MSX turbo R. The drawing itself is in start.s */
#include "plat.h"
#include "rgb.h"
volatile u16 tick; volatile u8 shown; pos gx0,gx1,gy,gy1; u8 gc,gstrip,back;
__sfr __at 0x98 VRAM; __sfr __at 0x99 VREG; __sfr __at 0xA0 AYREG; __sfr __at 0xA1 AYVAL; 
extern const u8 font8[]; extern u8 col8[256]; extern u8 cb[11]; void send(void); void ready(void); void wipe(void);
#define DI __asm__("di")
#define EI __asm__("ei")
#define YO 10			/* first line of the 212 */
static void reg(u8 r,u8 v) { DI; VREG=v; VREG=r|0x80; EI; }
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
/* what differs from the hidden picture goes to it (send_line in start.s), then it is shown from the next beam on */
void compare(void);
void show(void) { u8 t; compare(); ready(); shown=back?0x3F:0x1F; t=(u8)tick; while (t==(u8)tick); back^=1; }
void blank(void) { gc=0; for (gy=0;gy<PH+HUDH;++gy) row(); show(); }
void look(u8 k) { (void)k; }
void draw_init(void) {}
void blit(void); extern const u8* b_src; extern u8 b_x,b_y,b_w,b_h,b_skip,b_red;
void sprite(u8 n,s16 x,s16 y,u8 red) { s16 a=0,b; u8 w=spr_w[n],h=spr_h[n]; const u8* s=(const u8*)spr_off[n]; b=w; if (x<0) a=-x; if (x+w>PW) b=PW-x; if (a>=b) return; if (y<0) { if (-y>=h) return; s+=(u16)w*(u8)-y; h+=y; y=0; } if (y>=PH) return; if (y+h>PH) h=PH-y;
	b_src=s+a; b_x=x+a; b_y=y; b_w=b-a; b_h=h; b_skip=w-b_w; b_red=red; blit(); }
static void sign(u8 x,u8 y,u8 c,char t) { const u8* f=font8+(u16)(u8)((t>95?t-32:t)-32)*8; u8 i,j,b; for (j=0;j<8;++j,++y) { u8* p=at_(y)+x; b=*f++; for (i=0;i<8;++i,b<<=1) { if (b&128) *p=c; ++p; } } }
void letter(u8 x,u8 y,u8 c,char t) { sign(x*8,y*12+2,c,t); }
void hudtext(const char* t) { u8 x=8; for (;*t;++t,x+=9) sign(x,PH+(HUDH-8)/2,C_BAR,*t); }
u16 pixels(void) { u16 h=0; u8 y,v,n,t; ready(); back^=1; for (y=YO;y<PH+YO;++y) { reg(14,back<<2|y>>6); DI; VREG=0; VREG=y&63; EI; for (n=86;n;--n) { v=VRAM; h=(h<<1|h>>15)+v; if (n>1) { t=VRAM; t=VRAM; } } } (void)t; back^=1; return h; }
static void ay(u8 r,u8 v) { AYREG=r; AYVAL=v; }
static const u16 PERIOD[52]={PERIODS};
void voice(u8 n,u8 note,u8 loud) { u16 p; if (note==255) { ay(8+n,0); return; } p=PERIOD[note>51?51:note]; ay(n*2,(u8)p); ay(n*2+1,p>>8); ay(8+n,loud); }
void drum(u8 a) { if (a) { ay(6,12); ay(7,0x9C); ay(10,14); } else ay(7,0xB8); }
void setup(void) { u8 i=0; static const u8 R[]={0,0x0E, 1,0x20, 7,0, 8,0x0A, 9,0x80, 15,2, 16,0, 18,0, 19,0, 23,0, 25,0, 26,0, 27,0, 45,0}; for (i=0;i<14;++i) ay(i,0); ay(7,0xB8);
	for (i=0;i<sizeof R;i+=2) reg(R[i],R[i+1]); i=0; do col8[i]=mix(i); while (++i);
	shown=0x1F; back=0; cb[0]=cb[1]=cb[2]=cb[3]=cb[4]=cb[6]=cb[8]=cb[9]=0; cb[5]=1; cb[7]=2; cb[10]=0xC0; send(); ready(); cb[5]=0; cb[6]=1; cb[7]=0; back=1; wipe(); reg(2,0x1F); reg(1,0x60); }
