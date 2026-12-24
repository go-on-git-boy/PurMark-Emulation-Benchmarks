/* draw16.c : lines, strips, pictures and letters for a screen with a word a point (AT(y): start of a line, STRIDE: words a line), 68000 */
#include "plat.h"
extern const u8 font8[];
pos gx0,gx1,gy,gy1; u8 gc,gstrip; u16* scr;
#define AT(y) (scr+MULU_(y,STRIDE))
static inline void fillw(u16* p,u16 c,s16 n) { u32 v=(u32)c<<16|c; u32* q; if (n<=0) return; if (n&1) *p++=c; q=(u32*)p; n>>=1; for (;n>=8;n-=8) { *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; } for (;n;--n) *q++=v; }
void row(void) { fillw(AT(gy),gc,PW); }
void span(void) { fillw(AT(gy)+gx0,gc,gx1-gx0+1); }
void strip_(void) { u16* p=AT(gy)+gstrip*(PW/NS); s16 n=gy1-gy; u32 v=(u32)gc<<16|gc; if (n>=0) do { u32* q=(u32*)p; *q++=v; *q=v; p+=STRIDE; } while (--n>=0); }
void line_(void) { s16 dx=gx1-gx0,dy=gy1-gy,sx=1,sy=STRIDE,e,n; u16* p=AT(gy)+gx0; u16 c=gc; if (dx<0) { dx=-dx; sx=-1; } if (dy<0) { dy=-dy; sy=-STRIDE; }
	if (dx>=dy) { e=dx>>1; for (n=dx;n>=0;--n) { *p=c; p+=sx; if ((e-=dy)<0) { e+=dx; p+=sy; } } } else { e=dy>>1; for (n=dy;n>=0;--n) { *p=c; p+=sy; if ((e-=dx)<0) { e+=dy; p+=sx; } } } }
void sprite(u8 n,s16 x,s16 y,u8 red) { s16 w=spr_w[n],h=spr_h[n],a=0,b=w,i; const u8* s=spr_data+spr_off[n]; if (x<0) a=-x; if (x+w>PW) b=PW-x; if (a>=b) return; if (y<0) { s+=w*-y; h+=y; y=0; } if (y+h>PH) h=PH-y; b-=a;
	for (;h>0;--h,++y,s+=w) { u16* p=AT(y)+x+a; const u8* q=s+a; for (i=b-1;i>=0;--i,++p) { u8 c=*q++; if (c!=0xF0) *p=c==0x22?red:c; } } }
static void sign(s16 x,s16 y,u8 c,char t) { const u8* f=font8+((t>95?t-32:t)-32)*8; s16 i,j; for (j=0;j<8;++j,++y) { u16* p=AT(y)+x; u8 b=*f++; for (i=0;i<8;++i,b<<=1) if (b&128) p[i]=c; } }
void letter(u8 x,u8 y,u8 c,char t) { sign(x*(PW/32),y*(((PH+HUDH)/16)>12?13:12)+3,c,t); }
void hudtext(const char* t) { s16 x=PW/32; for (;*t;++t,x+=8) sign(x,PH+(HUDH-8)/2,C_BAR,*t); }
u16 pixels(void) { u16 h=0,x,y; for (y=0;y<PH;++y) { u16* p=AT(y); for (x=0;x<PW;x+=2) h=(h<<1|h>>15)+(u8)p[x]; } return h; }
