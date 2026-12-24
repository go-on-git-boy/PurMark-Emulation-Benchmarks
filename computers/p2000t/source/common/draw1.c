/* draw1.c : lines, strips, pictures and letters for a bit a point, put together in memory (scr, WB bytes a line, a set bit is light), 68000 */
#include "plat.h"
extern const u8 font8[];
pos gx0,gx1,gy,gy1; u8 gc,gstrip; u8* scr; static u16 LINE[PH+HUDH]; static u8 PAT[17][4];
#define AT(y) (scr+LINE[y])
void draw_init(void) { static const u8 B[4][4]={{0,8,2,10},{12,4,14,6},{3,11,1,9},{15,7,13,5}}; s16 i,j,k; for (i=0;i<17;++i) for (j=0;j<4;++j) { u8 v=0; for (k=0;k<8;++k) if (B[j][k&3]<i) v|=128>>k; PAT[i][j]=v; } for (i=0;i<PH+HUDH;++i) LINE[i]=i*WB; }
static inline void bytes(u8* p,u8 c,s16 n) { u32 v; if (n<=0) return; if ((u32)p&1) { *p++=c; if (!--n) return; } v=c|c<<8; v|=v<<16; for (;n>=16;n-=16) { *(u32*)p=v; *(u32*)(p+4)=v; *(u32*)(p+8)=v; *(u32*)(p+12)=v; p+=16; } for (;n>=4;n-=4) { *(u32*)p=v; p+=4; } for (;n>0;--n) *p++=c; }
void row(void) { bytes(AT(gy),PAT[gc][gy&3],WB); }
static void fillx(s16 x0,s16 x1,s16 y,u8 c) { u8 v=PAT[c][y&3],a=0xFFu>>(x0&7),b=~(0x7Fu>>(x1&7)); u8* p=AT(y)+(x0>>3); s16 n=(x1>>3)-(x0>>3); if (!n) { a&=b; *p^=(*p^v)&a; return; } *p^=(*p^v)&a; bytes(p+1,v,n-1); p+=n; *p^=(*p^v)&b; }
void span(void) { fillx(gx0,gx1,gy,gc); }
/* a strip is WB*8/NS points: 8 or 4 */
void strip_(void) { const u8* t=PAT[gc]; s16 n=gy1-gy; u8 y=gy; if (n<0) return;
#if WB*8/NS==8
	{ u8* p=AT(gy)+gstrip; do { *p=t[y&3]; ++y; p+=WB; } while (--n>=0); }
#else
	{ u8* p=AT(gy)+(gstrip>>1); u8 m=gstrip&1?0x0F:0xF0; do { *p^=(*p^t[y&3])&m; ++y; p+=WB; } while (--n>=0); }
#endif
}
void line_(void) { s16 dx=gx1-gx0,dy=gy1-gy,sx=1,sy=WB,e,n; u8 m=128u>>(gx0&7),c=gc; u8* p=AT(gy)+(gx0>>3); if (dx<0) { dx=-dx; sx=-1; } if (dy<0) { dy=-dy; sy=-WB; }
#define DOT if (c) *p|=m; else *p&=~m;
#define SIDE if (sx>0) { if (!(m>>=1)) { m=128; ++p; } } else { if (!(m<<=1)) { m=1; --p; } }
	if (dx>=dy) { e=dx>>1; for (n=dx;n>=0;--n) { DOT SIDE if ((e-=dy)<0) { e+=dx; p+=sy; } } } else { e=dy>>1; for (n=dy;n>=0;--n) { DOT p+=sy; if ((e-=dx)<0) { e+=dy; SIDE } } } }
/* whole areas: el[] and er[] hold the ends of each line, either way round */
void spans(s16 a,s16 b,u8 c) { extern s16 el[],er[]; const u8* t=PAT[c]; const s16 *l=el+a,*r=er+a; u8* q=AT(a); for (;a<=b;++a,q+=WB) { s16 x=*l++,z=*r++,n; u8 v,m,k; u8* p; if (x>z) { n=x; x=z; z=n; } if (x<0) x=0; if (z>PW-1) z=PW-1; if (x>z) continue; v=t[a&3]; m=0xFFu>>(x&7); k=~(0x7Fu>>(z&7)); x>>=3; z>>=3; p=q+x; n=z-x; if (!n) { m&=k; *p^=(*p^v)&m; continue; } *p^=(*p^v)&m; bytes(p+1,v,n-1); p+=n; *p^=(*p^v)&k; } }
/* pictures: bytes, mask (set: keep) and picture in turn, taken two pairs at a time */
void sprite(u8 n,s16 x,s16 y) { s16 w=(spr_w[n]+7)>>3,h=spr_h[n],sh=16-(x&15),c=x>>4<<1,i,j; const u8* s=spr_data+spr_off[n]; if (y<0) { s+=(s16)(w*2)*-y; h+=y; y=0; } if (y+h>PH) h=PH-y; if (h<=0) return;
	for (j=0;j<w;j+=2) { s16 a=c+j; const u8* q=s+j*2; u8* p=AT(y)+a; u8 l=a>=0&&a<WB,r=a>=-2&&a<WB-2&&sh<16,one=j==w-1; if (l||r) for (i=h;i;--i,q+=w*2,p+=WB) { u32 m,v; u16 t;
		__asm__("movep.w 0(%1),%0":"=d"(t):"a"(q)); if (one) t|=255; if (t==0xFFFF) continue; m=(u32)(u16)~t<<sh; __asm__("movep.w 1(%1),%0":"=d"(t):"a"(q)); if (one) t&=0xFF00; v=(u32)t<<sh;
		if (l&&r) { u32* z=(u32*)p; *z=(*z&~m)|v; } else if (l) *(u16*)p=(*(u16*)p&~(m>>16))|v>>16; else ((u16*)p)[1]=(((u16*)p)[1]&~(u16)m)|(u16)v; } } }
static void sign(s16 x,s16 y,u8 c,char t) { const u8* f=font8+((t>95?t-32:t)-32)*8; s16 i,j; for (j=0;j<8;++j) { u8 b=*f++; for (i=0;i<8;++i,b<<=1) if (b&128) { 
#if PW>=400
	fillx(x+i*2,x+i*2+1,y+j*2,c); fillx(x+i*2,x+i*2+1,y+j*2+1,c);
#else
	fillx(x+i,x+i,y+j,c);
#endif
	} } }
#if PW<200
#define CW 8
#else
#define CW (PW/32)
#endif
void letter(u8 x,u8 y,u8 c,char t) { sign(x*CW,y*((PH+HUDH)/16)+1,c,t); }
void hudtext(const char* t) { s16 x=PW/32; for (;*t;++t,x+=CW) sign(x,PH+(HUDH-(PW>=400?16:8))/2,C_BAR,*t); }
u16 pixels(void) { u16 h=0,x,y; for (y=0;y<PH;++y) { u8* p=AT(y); for (x=0;x<WB;++x) h=(h<<1|h>>15)+p[x]; } return h; }
