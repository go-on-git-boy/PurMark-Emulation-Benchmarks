/* draw8.c : lines, strips, pictures and letters for a memory with a byte a point (AT(y) is the start of a line, VP a pointer into it) */
#include "plat.h"
extern const u8 font8[];
pos gx0,gx1,gy,gy1; u8 gc,gstrip;
void row(void) { FILLB(AT(gy),gc,PW); }
void span(void) { FILLB(AT(gy)+gx0,gc,gx1-gx0+1); }
void strip_(void) { VP p=AT(gy)+gstrip*(PW/NS); s16 n=gy1-gy+1; u8 c=gc; if (PW/NS==2) { u16 w=c*257; for (;n>0;--n,p+=STRIDE) *(VP16)p=w; return; } for (;n>0;--n,p+=STRIDE) { u8 i; for (i=0;i<PW/NS;++i) p[i]=c; } }
void line_(void) { s16 dx=gx1-gx0,dy=gy1-gy,sx=1,sy=STRIDE,e,n; VP p=AT(gy)+gx0; if (dx<0) { dx=-dx; sx=-1; } if (dy<0) { dy=-dy; sy=-STRIDE; }
	if (dx>=dy) { e=dx>>1; for (n=dx;n>=0;--n) { *p=gc; p+=sx; if ((e-=dy)<0) { e+=dx; p+=sy; } } } else { e=dy>>1; for (n=dy;n>=0;--n) { *p=gc; p+=sy; if ((e-=dx)<0) { e+=dy; p+=sx; } } } }
/* pictures: pic is the points (0 where nothing is), keep is 255 where nothing is, redd is 255 where the red is that can be another colour. Four points at once */
typedef __seg_fs u32* VP32; extern u8 spr_data[]; typedef __seg_gs u8* KP; typedef __seg_gs u32* KP32; /* keep and redd lie in the segment gs */
#define REDD (KP)(u32)SPR_BYTES
void draw_init(void) { u16 i; KP keep=0,redd=REDD; for (i=0;i<SPR_BYTES;++i) { u8 c=spr_data[i]; keep[i]=c==0xF0?255:0; if (i<SPR_MEN) redd[i]=c==0x22?255:0; if (c==0xF0) spr_data[i]=0; } }
void sprite(u8 n,s16 x,s16 y,u8 red) { u16 w=spr_w[n],h=spr_h[n],a=0,b=w,i,o=spr_off[n]; VP p; if (x<0) a=-x; if (x+(s16)w>PW) b=PW-x; if ((s16)a>=(s16)b) return; if (y<0) { o+=w*-y; h+=y; y=0; } if ((s16)h<=0) return; if (y+(s16)h>PH) h=PH-y; o+=a; p=AT(y)+(u16)(x+a); b-=a;
	if (red==0x22||o>=SPR_MEN) for (;(s16)h>0;--h,o+=w,p+=STRIDE) { VP q=p; const u8 *v=spr_data+o; KP k=(KP)(u32)o; for (i=b>>2;i;--i,q+=4,k+=4,v+=4) { u32 m=*(KP32)k; if (m!=0xFFFFFFFFul) *(VP32)q=(*(VP32)q&m)|*(u32*)v; } for (i=b&3;i;--i,++q,++k,++v) *q=(*q&*k)|*v; }
	else { u32 d=(u32)(u8)(red^0x22)*0x01010101ul; for (;(s16)h>0;--h,o+=w,p+=STRIDE) { VP q=p; const u8 *v=spr_data+o; KP k=(KP)(u32)o,r=REDD+o; for (i=b>>2;i;--i,q+=4,k+=4,v+=4,r+=4) *(VP32)q=(*(VP32)q&*(KP32)k)|(*(u32*)v^(*(KP32)r&d)); for (i=b&3;i;--i,++q,++k,++v,++r) *q=(*q&*k)|(*v^(*r&(u8)d)); } } }
void sign(s16 x,s16 y,u8 c,char t) { const u8* f=font8+((t>95?t-32:t)-32)*8; u8 i,j; for (j=0;j<8;++j,++y) { VP p=AT(y)+x; u8 b=*f++; for (i=0;i<8;++i,b<<=1) if (b&128) p[i]=c; } }
void letter(u8 x,u8 y,u8 c,char t) { sign(x*(PW/32),y*12+3,c,t); }
void hudtext(const char* t) { u8 x=PW/32; for (;*t;++t,x+=9) sign(x,PH+(HUDH-8)/2,C_BAR,*t); }
u16 pixels(void) { u16 h=0,x,y; for (y=0;y<PH;++y) { VP p=AT(y); for (x=0;x<PW;x+=3) h=(h<<1|h>>15)+p[x]; } return h; }
