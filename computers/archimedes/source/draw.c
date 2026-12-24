/* draw.c : lines, strips, pictures and letters, a byte a point. cm[] turns two of the sixteen colours into the computer's nearest one */
#include "plat.h"
extern const u8 font8[];
pos gx0,gx1,gy,gy1; u8 gc,gstrip; u8* scr;
void draw_init(void) { }
static void fill_(u8* p,u32 c,s32 n) { while (((u32)(long)p&3)&&n>0) { *p++=c; --n; } c*=0x01010101; { u32* q=(u32*)p; for (;n>=32;n-=32,q+=8) { q[0]=c; q[1]=c; q[2]=c; q[3]=c; q[4]=c; q[5]=c; q[6]=c; q[7]=c; } for (;n>=4;n-=4) *q++=c; p=(u8*)q; } while (n-->0) *p++=c; }
void row(void) { fill_(AT(gy),cm[gc],PW); }
void span(void) { fill_(AT(gy)+gx0,cm[gc],gx1-gx0+1); }
void strip_(void) { u8* p=AT(gy)+gstrip*2; s32 n=gy1-gy+1; u32 c=cm[gc]; for (;n>0;--n,p+=STRIDE) { p[0]=c; p[1]=c; } }
void line_(void) { s32 dx=gx1-gx0,dy=gy1-gy,sx=1,sy=STRIDE,e,n; u32 c=cm[gc]; u8* p=AT(gy)+gx0; if (dx<0) { dx=-dx; sx=-1; } if (dy<0) { dy=-dy; sy=-STRIDE; }
	if (dx>=dy) { e=dx>>1; for (n=dx;n>=0;--n) { *p=c; p+=sx; if ((e-=dy)<0) { e+=dx; p+=sy; } } } else { e=dy>>1; for (n=dy;n>=0;--n) { *p=c; p+=sy; if ((e-=dx)<0) { e+=dy; p+=sx; } } } }
void sprite(u8 n,s16 x,s16 y_,u8 red) { s32 w=spr_w[n],h=spr_h[n],a=0,b=w,y=y_; const u8* s=spr_data+spr_off[n]; u32 r=cm[red]; const u8* m=cm; if (x<0) a=-x; if (x+w>PW) b=PW-x; if (a>=b) return; if (y<0) { s+=w*-y; h+=y; y=0; } if (y+h>PH) h=PH-y;
	for (;h>0;--h,++y,s+=w) { u8* p=AT(y)+x+a; const u8 *q=s+a,*z=s+b; do { u32 c=*q++; if (c!=0xF0) *p=c==0x22?r:m[c]; ++p; } while (q<z); } }
static void sign(s32 x,s32 y,u8 c,char t) { const u8* f=font8+((t>95?t-32:t)-32)*8; s32 i,j; u32 k=cm[c]; for (j=0;j<8;++j,++y) { u8* p=AT(y)+x; u32 b=*f++; for (i=0;i<8;++i,b<<=1) if (b&128) p[i]=k; } }
void letter(u8 x,u8 y,u8 c,char t) { sign(x*(PW/32),y*15+3,c,t); }
void hudtext(const char* t) { s32 x=PW/32; for (;*t;++t,x+=9) sign(x,PH+(HUDH-8)/2,C_BAR,*t); }
u16 pixels(void) { u16 h=0; s32 x,y; for (y=0;y<PH;++y) { u8* p=AT(y); for (x=0;x<PW;x+=3) h=(h<<1|h>>15)+p[x]; } return h; }
