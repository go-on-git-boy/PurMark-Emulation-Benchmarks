/* draw4.c : lines, strips, pictures and letters for a screen of four planes, 320 points wide, 160 bytes a line.
   PSTEP: bytes from a plane to the next, WSTEP: bytes from 16 points to the next 16 */
#include "plat.h"
extern const u8 font8[];
pos gx0,gx1,gy,gy1; u8 gc,gstrip; u16* scr; u16 PAT[2][256][4]; static u16 LINE[200];
#define P(k) (*(u16*)((u8*)p+(k)*PSTEP))
#define NEXT p=(u16*)((u8*)p+WSTEP)
#define AT(x,y) (u16*)((u8*)scr+LINE[y]+((u16)(x)>>4)*WSTEP)
#if defined(BLITTER)||defined(MOVED_MEN)
static void pictures(void);
#endif
void draw_init(void) { s16 i,j,k; for (i=0;i<256;++i) for (j=0;j<2;++j) for (k=0;k<4;++k) { u16 a=i>>(4+k)&1?0xAAAA:0,b=i>>k&1?0x5555:0; a|=b; PAT[j][i][k]=j?(u16)(a<<1|a>>15):a; } for (i=0;i<200;++i) LINE[i]=i*160;
#if defined(BLITTER)||defined(MOVED_MEN)
	pictures();
#endif
}
#define FOUR(v) v; v; v; v;
void row(void) { const u16* t=PAT[gy&1][gc]; u32* q=(u32*)((u8*)scr+LINE[gy]); s16 i;
#if PSTEP==2
	u32 a=*(u32*)t,b=*(u32*)(t+2); for (i=0;i<5;++i) { FOUR(*q++=a; *q++=b) }
#else
	s16 k; for (k=0;k<4;++k) { u32 a=*t++; a|=a<<16; FOUR(*q++=a) FOUR(*q++=a) *q++=a; *q++=a; } (void)i;
#endif
}
static void fillx(s16 x0,s16 x1,s16 y,u8 c) { const u16* t=PAT[y&1][c]; u16 a=t[0],b=t[1],d=t[2],e=t[3],m; u16* p=AT(x0,y); s16 n=(x1>>4)-(x0>>4);
#define PUT(v,k) { u16* q=&P(k); *q^=(*q^v)&m; }
#define ALL PUT(a,0) PUT(b,1) PUT(d,2) PUT(e,3)
	m=0xFFFFu>>(x0&15); if (!n) { m&=~(0x7FFFu>>(x1&15)); ALL return; } if (m!=0xFFFF) { ALL NEXT; --n; }
#if PSTEP==2
	{ u32 u=*(u32*)t,v=*(u32*)(t+2); u32* q=(u32*)p; for (;n>0;--n) { *q++=u; *q++=v; } p=(u16*)q; }
#else
	if (n>0) { s16 k; for (k=0;k<4;++k) { u16* q=&P(k); u16 v=t[k]; s16 j=n; if (j&1) *q++=v; j>>=1; if (j) { u32 w=(u32)v<<16|v; u32* z=(u32*)q; for (;j;--j) *z++=w; } } p+=n; }
#endif
	m=~(0x7FFFu>>(x1&15)); ALL }
void span(void) { fillx(gx0,gx1,gy,gc); }
void strip_(void) { s16 n=gy1-gy+1,x=gstrip*(320/NS); u8* p=(u8*)AT(x,gy)+((x&8)>>3); const u16* t=PAT[gy&1][gc]; const u16* o=PAT[~gy&1][gc]; u8 a=t[0],b=t[1],c=t[2],d=t[3],a2=o[0],b2=o[1],c2=o[2],d2=o[3];
#define L4(a,b,c,d) p[0]=a; p[PSTEP]=b; p[2*PSTEP]=c; p[3*PSTEP]=d; p+=160;
	for (;n>1;n-=2) { L4(a,b,c,d) L4(a2,b2,c2,d2) } if (n) { L4(a,b,c,d) } }
void line_(void) { s16 dx=gx1-gx0,dy=gy1-gy,sx=1,sy=160,e,n; u16 m=0x8000u>>(gx0&15); u16* p=AT(gx0,gy); u8 c=gc; s16 w=WSTEP; if (dx<0) { dx=-dx; sx=-1; w=-WSTEP; } if (dy<0) { dy=-dy; sy=-160; }
#define DOT { u16 i=~m; if (!c) { P(0)&=i; P(1)&=i; P(2)&=i; P(3)&=i; } else { if (c&1) P(0)|=m; else P(0)&=i; if (c&2) P(1)|=m; else P(1)&=i; if (c&4) P(2)|=m; else P(2)&=i; if (c&8) P(3)|=m; else P(3)&=i; } }
#define SIDE if (sx>0) { if (!(m>>=1)) { m=0x8000; p=(u16*)((u8*)p+w); } } else { if (!(m<<=1)) { m=1; p=(u16*)((u8*)p+w); } }
	if (dx>=dy) { e=dx>>1; for (n=dx;n>=0;--n) { DOT SIDE if ((e-=dy)<0) { e+=dx; p=(u16*)((u8*)p+sy); } } } else { e=dy>>1; for (n=dy;n>=0;--n) { DOT p=(u16*)((u8*)p+sy); if ((e-=dx)<0) { e+=dy; SIDE } } } }
#ifdef BLITTER
/* the blitter: each picture as mask, then four planes, then the planes again with the red parts set. One word more to the right for the shift */
static u16 store[BLITTER]; static u16* place[NSPR];
#define B16(a) (*(volatile u16*)(0xDFF000+(a)))
#define B32(a) (*(volatile u32*)(0xDFF000+(a)))
#define READY while (B16(2)&0x4000)
void blit_wait(void) { (void)B16(2); READY; }
static void pictures(void) { s16 n,k,i,w,m; u16* d=store; for (n=0;n<NSPR;++n) { const u16* s=spr_data+spr_off[n]; w=(spr_w[n]+15)>>4; m=w*spr_h[n]; place[n]=d; for (k=0;k<9;++k) for (i=0;i<m;++i) { const u16* q=s+i*5; u16 r=q[2]&~q[1]&~q[3]&~q[4]; *d++=k==0?~q[0]:k<5?(k==2?q[2]&~r:q[k]):(k==6?q[2]|r:q[k-4]|r); } } }
static u8 cut(u8 n,s16 x,s16 y,u8 red) { s16 w=(spr_w[n]+15)>>4,h=spr_h[n],k,m=w*h,c=x>>4,o=0; const u16* s=place[n]; u8* p; u16 sh=(x&15)<<12; if (x<0||c+w>=20) return 0; if (y<0) { o=w*-y; h+=y; y=0; } if (y+h>PH) h=PH-y; if (h<=0) return 1; p=(u8*)scr+LINE[y]+c*2; READY; B16(0x40)=0x0FCA|sh; B16(0x42)=sh; B16(0x44)=0xFFFF; B16(0x46)=0; B16(0x60)=B16(0x66)=160-w*2-2; B16(0x62)=B16(0x64)=-2;
	for (k=0;k<4;++k,p+=40) { READY; B32(0x50)=(u32)(s+o); B32(0x4C)=(u32)(s+o+m*(1+k+(red>>k&1?4:0))); B32(0x48)=(u32)p; B32(0x54)=(u32)p; B16(0x58)=h<<6|(w+1); } return 1; }
#endif
#ifdef MOVED_MEN
/* every picture once more for the places it can have in a word (the men 16, the others every second one): what stays, the red part, four planes */
static u16 store[MOVED_MEN]; static u16* place[NSPR][16]; void men_(const u16* s,u16* d,s16 rows,s16 words,s16 colour);
#define MANY(n) ((n)>=S_MAN&&(n)<S_MAN+8)
#define CELLS(n,x) ((spr_w[n]+(x)+15)>>4)
static void pictures(void) { s16 n,x,j,k,i; u16* d=store; for (n=0;n<NSPR;++n) for (x=0;x<16;x+=MANY(n)?1:2) { const u16* s=spr_data+spr_off[n]; s16 w=(spr_w[n]+15)>>4,c=CELLS(n,x); place[n][x]=d; for (i=0;i<spr_h[n];++i,s+=w*5) for (j=0;j<c;++j) { u16 v[5],r; for (k=0;k<5;++k) { const u16* q=s+j*5+k; u16 b=j?q[-5]:0,a=j<w?q[0]:0; if (!k) { b=j?~b:0; a=j<w?~a:0; } v[k]=((u32)b<<16|a)>>x; } r=v[2]&~v[1]&~v[3]&~v[4]; *d++=~v[0]; *d++=r; *d++=v[1]; *d++=v[2]&~r; *d++=v[3]; *d++=v[4]; } } }
static u8 cut(u8 n,s16 x,s16 y,u8 red) { s16 h=spr_h[n],w,i=x&15,o=0; if (!MANY(n)) i&=14; w=CELLS(n,i); x>>=4; if (x<0||x+w>20) return 0; if (y<0) { o=-y*w*6; h+=y; y=0; } if (y+h>PH) h=PH-y; if (h>0) men_(place[n][i]+o,(u16*)((u8*)scr+LINE[y]+x*8),h,w,red); return 1; }
#endif
/* pictures: words, the mask and the four planes. red: the colour that takes the place of red, 2 for none */
void sprite(u8 n,s16 x,s16 y,u8 red) {
#ifdef MOVED_MEN
	if (cut(n,x,y,red)) return;
#endif
#ifdef BLITTER
	if (cut(n,x,y,red)) return; READY;
#endif
	s16 w=(spr_w[n]+15)>>4,h=spr_h[n],sh=x&15,c=x>>4,i,j; const u16* s=spr_data+spr_off[n]; if (y<0) { s+=(s16)(w*5)*-y; h+=y; y=0; } if (y+h>PH) h=PH-y; if (h<=0||x>=320||x+(w<<4)<=0) return;
	for (j=0;j<w;++j) { s16 a=c+j; const u16* q=s+j*5; u16* p; if (a>=-1&&a<20) { p=(u16*)((u8*)scr+LINE[y]+a*WSTEP); for (i=h;i;--i,q+=w*5,p+=80) { u16 m=~q[0]; u16 v[4]; if (!m) continue; v[0]=q[1]; v[1]=q[2]; v[2]=q[3]; v[3]=q[4]; if (red!=2) { u16 r=v[1]&~v[0]&~v[2]&~v[3]; v[1]^=r; if (red&1) v[0]|=r; if (red&2) v[1]|=r; if (red&4) v[2]|=r; if (red&8) v[3]|=r; }
#define TWO(k) { u16* z=&P(k); if (a>=0) *z=(*z&~(m>>sh))|v[k]>>sh; }
#define TWO2(k) { u16* z=(u16*)((u8*)&P(k)+WSTEP); *z=(*z&~(u16)(m<<(16-sh)))|(u16)(v[k]<<(16-sh)); }
			TWO(0) TWO(1) TWO(2) TWO(3) if (sh&&a<19) { TWO2(0) TWO2(1) TWO2(2) TWO2(3) } } } } }
static void sign(s16 x,s16 y,u8 c,char t) { const u8* f=font8+((t>95?t-32:t)-32)*8; s16 i,j; for (j=0;j<8;++j) { u8 b=*f++; for (i=0;i<8;++i,b<<=1) if (b&128) fillx(x+i,x+i,y+j,c); } }
void letter(u8 x,u8 y,u8 c,char t) { sign(x*10,y*12+3,c,t); }
void hudtext(const char* t) { s16 x=10; for (;*t;++t,x+=9) sign(x,PH+(HUDH-8)/2,C_BAR,*t); }
u16 pixels(void) { u16 h=0,k,x,y; for (y=0;y<PH;++y) for (x=0;x<20;++x) { u16* p=AT(x<<4,y); for (k=0;k<4;++k) h=(h<<1|h>>15)+P(k); } return h; }
