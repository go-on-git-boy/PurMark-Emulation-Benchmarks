/* draw8.c : lines, strips, pictures and letters for a memory with a byte a point (AT(y) is the start of a line, VP a pointer into it) */
#include "plat.h"
extern const u8 font8[];
pos gx0,gx1,gy,gy1; u8 gc,gstrip;
void row(void) { FILLB(AT(gy),gc,PW); }
void span(void) { FILLB(AT(gy)+gx0,gc,gx1-gx0+1); }
void strip_(void) { VP p=AT(gy)+gstrip*(PW/NS); s16 n=gy1-gy+1; u8 c=gc; if (PW/NS==2) { u16 w=c*257; for (;n>0;--n,p+=STRIDE) *(VP16)p=w; return; } for (;n>0;--n,p+=STRIDE) { u8 i; for (i=0;i<PW/NS;++i) p[i]=c; } }
void line_(void) { s16 dx=gx1-gx0,dy=gy1-gy,sx=1,sy=STRIDE,e,n; VP p=AT(gy)+gx0; if (dx<0) { dx=-dx; sx=-1; } if (dy<0) { dy=-dy; sy=-STRIDE; }
	if (dx>=dy) { e=dx>>1; for (n=dx;n>=0;--n) { *p=gc; p+=sx; if ((e-=dy)<0) { e+=dx; p+=sy; } } } else { e=dy>>1; for (n=dy;n>=0;--n) { *p=gc; p+=sy; if ((e-=dx)<0) { e+=dy; p+=sx; } } } }
void sprite(u8 n,s16 x,s16 y,u8 red) { u16 w=spr_w[n],h=spr_h[n],a=0,b=w,i; const u8* s=spr_data+spr_off[n]; if (x<0) a=-x; if (x+(s16)w>PW) b=PW-x; if ((s16)a>=(s16)b) return; if (y<0) { s+=w*-y; h+=y; y=0; } if ((s16)h<=0) return; if (y+(s16)h>PH) h=PH-y;
	for (;(s16)h>0;--h,++y,s+=w) { VP p=AT(y)+x; for (i=a;i<b;++i) { u8 c=s[i]; if (c!=0xF0) p[i]=c==0x22?red:c; } } }
void sign(s16 x,s16 y,u8 c,char t) { const u8* f=font8+((t>95?t-32:t)-32)*8; u8 i,j; for (j=0;j<8;++j,++y) { VP p=AT(y)+x; u8 b=*f++; for (i=0;i<8;++i,b<<=1) if (b&128) p[i]=c; } }
void letter(u8 x,u8 y,u8 c,char t) { sign(x*(PW/32),y*12+3,c,t); }
void hudtext(const char* t) { u8 x=PW/32; for (;*t;++t,x+=9) sign(x,PH+(HUDH-8)/2,C_BAR,*t); }
u16 pixels(void) { u16 h=0,x,y; for (y=0;y<PH;++y) { VP p=AT(y); for (x=0;x<PW;x+=3) h=(h<<1|h>>15)+p[x]; } return h; }
