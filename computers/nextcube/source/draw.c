/* draw.c : lines, strips, pictures and letters for a memory with a byte a point, 512 a line, for the 68030 and 68040 */
#include "plat.h"
extern const u8 font8[];
pos gx0,gx1,gy,gy1; u8 gc,gstrip; u8* scr;
#define AT(y) (scr+((s32)(y)<<9))
static inline void bytes(u8* p,u8 c,s16 n) { u32 v=c|c<<8; v|=v<<16; while (n>0&&(unsigned long)p&3) { *p++=c; --n; } for (n-=16;n>=0;n-=16) { ((u32*)p)[0]=v; ((u32*)p)[1]=v; ((u32*)p)[2]=v; ((u32*)p)[3]=v; p+=16; } n+=16; for (;n>=4;n-=4) { *(u32*)p=v; p+=4; } for (;n>0;--n) *p++=c; }
void row(void) { bytes(AT(gy),gc,PW); }
void span(void) { bytes(AT(gy)+gx0,gc,gx1-gx0+1); }
/* a strip is four points */
void strip_(void) { u32* p=(u32*)(AT(gy)+gstrip*4); s16 n=gy1-gy+1; u32 v=gc|gc<<8; v|=v<<16; for (;n>0;--n) { *p=v; p+=PW/4; } }
void line_(void) { s16 dx=gx1-gx0,dy=gy1-gy,sx=1,sy=PW,e,n; u8* p=AT(gy)+gx0; if (dx<0) { dx=-dx; sx=-1; } if (dy<0) { dy=-dy; sy=-PW; }
	if (dx>=dy) { e=dx>>1; for (n=dx;n>=0;--n) { *p=gc; p+=sx; if ((e-=dy)<0) { e+=dx; p+=sy; } } } else { e=dy>>1; for (n=dy;n>=0;--n) { *p=gc; p+=sy; if ((e-=dx)<0) { e+=dy; p+=sx; } } } }
void sprite(u8 n,s16 x,s16 y,u8 red) { s16 w=spr_w[n],h=spr_h[n],a=0,b=w,i; const u8* s=spr_data+spr_off[n]; if (x<0) a=-x; if (x+w>PW) b=PW-x; if (a>=b) return; if (y<0) { s+=(s32)w*-y; h+=y; y=0; } if (h<=0) return; if (y+h>PH) h=PH-y; b-=a;
	for (;h>0;--h,++y,s+=w) { u8* p=AT(y)+x+a; const u8* q=s+a; for (i=b;i>0;--i,++p) { u8 c=*q++; if (c!=0xF0) *p=c==0x22?red:c; } } }
/* letters twice as large */
static void sign(s16 x,s16 y,u8 c,char t) { const u8* f=font8+((t>95?t-32:t)-32)*8; s16 i,j; for (j=0;j<8;++j,y+=2) { u8* p=AT(y)+x; u8 b=*f++; for (i=0;i<8;++i,b<<=1,p+=2) if (b&128) p[0]=p[1]=p[PW]=p[PW+1]=c; } }
void letter(u8 x,u8 y,u8 c,char t) { sign(x*(PW/32),y*24+4,c,t); }
void hudtext(const char* t) { s16 x=PW/32; for (;*t;++t,x+=PW/32) sign(x,PH+(HUDH-16)/2,C_BAR,*t); }
u16 pixels(void) { u16 h=0,x,y; for (y=0;y<PH;++y) { u8* p=AT(y); for (x=0;x<PW;x+=3) h=(h<<1|h>>15)+p[x]; } return h; }
void draw_init(void) {}
