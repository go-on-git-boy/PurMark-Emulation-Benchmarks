/* draw16.c : lines, strips, pictures and letters for a screen with a word a point (AT(y): start of a line, STRIDE: words a line), 68000 */
#include "plat.h"
extern const u8 font8[];
pos gx0,gx1,gy,gy1; u8 gc,gstrip; u16* scr;
#define AT(y) (scr+MULU_(y,STRIDE))
static inline void fillw(u16* p,u16 c,s16 n) { u32 v=(u32)c<<16|c; u32* q; if (n<=0) return; if (n&1) *p++=c; q=(u32*)p; n>>=1; for (;n>=8;n-=8) { *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; } for (;n;--n) *q++=v; }
void row(void) { fillw(AT(gy),gc,PW); }
void span(void) { fillw(AT(gy)+gx0,gc,gx1-gx0+1); }
/* whole areas: el[] and er[] hold the ends of each line, either way round */
static inline void run(u16* p,u32 v,s16 n) { u32* q; s16 k; if (n&1) *p++=v; q=(u32*)p; n>>=1; for (k=n>>4;k;--k) { *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; *q++=v; } for (n=(n&15)-1;n>=0;--n) *q++=v; }
void spans(s16 a,s16 b,u8 c) { extern s16 el[],er[]; const s16 *l=el+a,*r=er+a; u32 v=(u32)c<<16|c; u16* q=AT(a); for (;a<=b;++a,q+=STRIDE) { s16 x=*l++,z=*r++,n; if (x>z) { n=x; x=z; z=n; } if (x<0) x=0; if (z>PW-1) z=PW-1; n=z-x; if (n>=0) run(q+x,v,n+1); } }
void rows(s16 a,s16 b,u8 c) { u16* q=AT(a); u32 v=(u32)c<<16|c; for (;a<=b;++a,q+=STRIDE) { u16* e=q+PW; __asm__ volatile("move.l %1,%%d2; move.l %1,%%d3; move.l %1,%%d4; move.l %1,%%d5; move.l %1,%%a2; move.l %1,%%a3; move.l %1,%%a4; moveq #15,%%d6; 1: movem.l %%d2-%%d5/%%a2-%%a4/%1,-(%0); dbra %%d6,1b":"+a"(e):"d"(v):"d2","d3","d4","d5","d6","a2","a3","a4","memory","cc"); } }
void strip_(void) { u16* p=AT(gy)+gstrip*(PW/NS); s16 n=gy1-gy; u32 v=(u32)gc<<16|gc; if (n>=0) do { u32* q=(u32*)p; *q++=v; *q=v; p+=STRIDE; } while (--n>=0); }
void line_(void) { s16 dx=gx1-gx0,dy=gy1-gy,sx=1,sy=STRIDE,e,n; u16* p=AT(gy)+gx0; u16 c=gc; if (dx<0) { dx=-dx; sx=-1; } if (dy<0) { dy=-dy; sy=-STRIDE; }
	if (dx>=dy) { e=dx>>1; for (n=dx;n>=0;--n) { *p=c; p+=sx; if ((e-=dy)<0) { e+=dx; p+=sy; } } } else { e=dy>>1; for (n=dy;n>=0;--n) { *p=c; p+=sy; if ((e-=dx)<0) { e+=dy; p+=sx; } } } }
/* the pictures as small programs that only store their points: two at once, one, on to the next line */
static u16 store[CODE]; static u16* place[NSPR];
void draw_init(void) { u16* d=store; s16 n,x,y,w; for (n=S_MAN+8;n<NSPR;++n) { const u8* s=spr_data+spr_off[n]; w=spr_w[n]; place[n]=d; for (y=0;y<spr_h[n];++y,s+=w) { for (x=0;x<w;++x) { if (s[x]==0xF0) continue; if (x+1<w&&s[x+1]!=0xF0) { *d++=0x217C; *d++=s[x]; *d++=s[x+1]; *d++=x*2; ++x; } else { *d++=0x317C; *d++=s[x]; *d++=x*2; } } *d++=0x41E8; *d++=STRIDE*2; } *d++=0x4E75; } }
void sprite(u8 n,s16 x,s16 y,u8 red) { s16 w=spr_w[n],h=spr_h[n],a=0,b=w,i; const u8* s=spr_data+spr_off[n]; if (x<0) a=-x; if (x+w>PW) b=PW-x; if (a>=b) return; if (n>=S_MAN+8&&b-a==w&&y>=0&&y+h<=PH) { u16* p=AT(y)+x; register u16* f __asm__("a1")=place[n]; __asm__ volatile("move.l %0,%%a0; jsr (%1)"::"g"(p),"a"(f):"a0","memory","cc"); return; } if (y<0) { s+=w*-y; h+=y; y=0; } if (y+h>PH) h=PH-y; b-=a;
	for (;h>0;--h,++y,s+=w) { u16* p=AT(y)+x+a; const u8* q=s+a; for (i=b-1;i>=0;--i,++p) { u8 c=*q++; if (c!=0xF0) *p=c==0x22?red:c; } } }
static void sign(s16 x,s16 y,u8 c,char t) { const u8* f=font8+((t>95?t-32:t)-32)*8; s16 i,j; for (j=0;j<8;++j,++y) { u16* p=AT(y)+x; u8 b=*f++; for (i=0;i<8;++i,b<<=1) if (b&128) p[i]=c; } }
void letter(u8 x,u8 y,u8 c,char t) { sign(x*(PW/32),y*(((PH+HUDH)/16)>12?13:12)+3,c,t); }
void hudtext(const char* t) { s16 x=PW/32; for (;*t;++t,x+=8) sign(x,PH+(HUDH-8)/2,C_BAR,*t); }
u16 pixels(void) { u16 h=0,x,y; for (y=0;y<PH;++y) { u16* p=AT(y); for (x=0;x<PW;x+=2) h=(h<<1|h>>15)+(u8)p[x]; } return h; }
