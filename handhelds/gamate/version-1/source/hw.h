/* hw.h : the console's own part. The picture is put together eight lines and one plane at a time in 160 bytes and written into the picture memory. 1 KB of memory is all there is */
#define R8(a) (*(volatile u8*)(a))
#define V 136
#define OY 3
extern volatile u16 tick; extern volatile u8 ready; static u16 shown_; u8 every,song,bang,first_; static u8 sc,ln;
extern const u8 squares[]; /* a quarter of the square of 0 to 511, low bytes and high bytes */
u16 mul8a(u8 a,u8 b);
#define mul8 mul8a
#define bank(n) (R8(0xC000)=(n))
#define FAR __attribute__((section(".far"),noinline))
#define FAR_ON bank(1)
/* places that share their memory: the lines of FLIGHT, RACE and CROWD, BATTLE's things and rays */
static union { struct { u8 r[LH],x[LH/2],b[LH/2],s[V/8]; } l; struct { s16 y[MAX],d[MAX]; u8 h[NC],s[NC],z[NC],t[NC]; } t; } both;
static union { struct { u8 x[MAX],y[MAX]; } a; s16 b[MAX]; } place __attribute__((section(".zp.bss")));
#define xx place.a.x
#define yy place.a.y
#define bx place.b
#define by both.t.y
#define dl both.t.d
#define dz_ key_
#define rx_ both.l.r
#define hh both.t.h
#define ss both.t.s
#define zb both.t.z
#define tu both.t.t
#define HHSS
#define TEXU
/* start.S */
extern u8 buf[160]; extern u8 *row_from; extern u8 pl,st_y; void copy_row(u8 x); void copy_two(u8 x); void things(void); void out(void); void fill8(u8 col,u8 a,u8 b);
extern u8 nf,fi[],fb[],fx[],fy[];
static u16 tick_(void) { u16 a; do a=tick; while (a!=tick); return a; }
static void fill_(u8 a,u8 b,u8 x) { for (a>>=3,b>>=3;a<b;a++) both.l.s[a]=x&127; }
static void line_(u8 x,u8 b) { both.l.x[ln]=x; both.l.b[ln]=b; ln++; }
void obj_begin(void) { nf=0; ln=0; }
/* ---- in front: kept in a list, the last one is drawn first */
static void obj(u8 id,s16 x,s16 y,u8 f) { u8 k; if (nf>=MAX+6) return; id=f?im_m[id]:im_n[id]; k=im_y[id]; if (y<=-32||y>=V||x<=-32||x>=W) return;
	/* all things stand on the lower edge of a box of whole squares; the empty lines above were left out */
	y+=(s8)im_b[id]; x--; if (y+k<=0||y>=V) return; fi[nf]=id; fx[nf]=(u8)((x+64)>>3)-8; fb[nf]=16+(sc<<2)+(((u8)x>>1)&3); fy[nf++]=(u8)(y+32); }
/* ---- behind, one row of squares and one plane */
static const u16 shift_at[8]={0,52,104,156,208,260,312,364};
static const u16 line_at[33]={0,416,832,1248,1664,2080,2496,2912,3328,3744,4160,4576,4992,5408,5824,6240,6656,7072,7488,7904,8320,8736,9152,9568,9984,10400,10816,11232,11648,12064,12480,12896};
static void back(u8 s) { u8 r,x,l,first=(sc<2?LAND:BAND3)>>3; u16 a; if (s<first) { bank(10+(sc<<1)+pl); x=both.l.s[s]; a=0xA000+(u16)s*(144*8)+(x>>3)+(u8)(((x>>1)&3)*36); for (r=0;r<8;r++) { row_from=(u8*)a; copy_row(r); a+=144; } }
	else { l=(s-first)<<2; for (r=0;r<8;r+=2,l++) { x=both.l.x[l]; if (sc<2) { bank(2+(sc<<2)+(both.l.b[l]<<1)+pl); a=0xA000; } else { bank(12+pl); a=0xA000+WATER; } row_from=(u8*)(a+line_at[l]+shift_at[x&7]+(x>>3)); copy_two(r); } } }
/* ---- walls: 40 upright strips, two in a byte; light above, stones with dark joints, the floor in dots */
static const u8 shade[2][2][9]={{{0xAA,0xFF,0x44,0x55,0x00,0xAA,0xAA,0xBB,0xFF},{0x55,0xFF,0x11,0xAA,0x00,0xAA,0x55,0xEE,0xFF}},{{0x55,0xFF,0x11,0xAA,0x00,0xAA,0x55,0xEE,0xFF},{0xAA,0xFF,0x44,0x55,0x00,0xAA,0xAA,0xBB,0xFF}}}; /* wall kinds, 8: a joint. For each plane even and odd lines */
static u8 half_top,half_low; /* how far this strip's first line is from the middle */
/* the left or the right half of eight points: what is not wall there, and the dark edge */
static void edges(u8* q,u8 h,u8 m) { u8 r,k,n=~m; if (st_y<HORIZ) { k=half_top-h; if ((s8)k>0||h==0) { if (k>8) k=8; for (r=0;r<k;r++) q[r]&=n; } if (k<8) q[k]|=m; }
	if (st_y+7>=HORIZ) { k=h-half_low; if ((s8)k<0) k=0; if (k<8&&k) q[(u8)(k-1)]|=m; for (r=k;r<8;r++) q[r]=(q[r]&n)|(m&(pl?((r&1)?0x22:0x88):0xFF)); } }
static void walls(u8 s) { u8 i,c,k,a,b,ha,hb,far,joint; const u8 *e=shade[pl][0],*o=shade[pl][1]; u8* q=buf; (void)s;
	half_top=HORIZ-st_y; half_low=st_y-HORIZ; if (st_y+7<HORIZ) { k=half_top-8; far=half_top; } else if (st_y>=HORIZ) { k=half_low; far=k+8; } else { k=0; far=4; } /* the lines are k to far-1 from the middle */
	joint=255; for (i=0;i<8;i++) { a=st_y+i; a=a<HORIZ?HORIZ-1-a:a-HORIZ; if (((a+4)&15)==0) joint=i; }
	for (c=i=0;c<20;c++,i+=2,q+=8) { ha=hh[i]; hb=hh[(u8)(i+1)]; if (k>=ha&&k>=hb) { if (st_y<HORIZ) fill8(c,0,0); else if (pl) fill8(c,0x88,0x22); else fill8(c,0xFF,0xFF); continue; }
		a=ss[i]; b=ss[(u8)(i+1)]; fill8(c,(e[a]&0xF0)|(e[b]&0x0F),(o[a]&0xF0)|(o[b]&0x0F)); if (joint!=255) q[joint]=0xFF; if (ha<=far) edges(q,ha,0xF0); if (hb<=far) edges(q,hb,0x0F); } }
#define draw_walls draw_walls
#define WALLS static void draw_walls(void) { u8 i,j,s,last=9,ls=99; for (i=0;i<NC;i++) { hh[i]=tall[zb[i]]>>1; s=ss[i]>>4; j=tu[i]>>6; ss[i]=s==ls&&j!=last?8:s; last=j; ls=s; } }
void present(void) { u8 s; if (every>1) while ((u8)((u8)tick-(u8)shown_)<every); shown_=tick_(); for (s=0;s<V/8;s++) { st_y=s<<3; for (pl=0;pl<2;pl++) { if (sc==3) walls(s); else back(s); things(); out(); } } FAR_ON; }
/* ---- letters, written into the picture memory at once */
static u8 bar_n; static const char* const NAMES[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static FAR void solid(u8 c,u8 y,u8 n,u8 p0,u8 p1) { u8 k,i; for (k=0;k<2;k++) { R8(0x5004)=c|(k?128:0); R8(0x5005)=y+OY; for (i=0;i<n;i++) R8(0x5007)=k?p1:p0; } }
static FAR void letter(u8 x,u8 y,char c,u8 inv) { const u8* f=FONT+(u8)(c-32)*8u; u8 k,i; for (k=0;k<2;k++) { R8(0x5004)=x|(k?128:0); R8(0x5005)=y+OY; for (i=0;i<8;i++) R8(0x5007)=inv?(u8)~f[i]:f[i]; } }
static FAR void status(u8 n) { const char* t=NAMES[n]; u8 i,x; for (i=0;i<20;i++) solid(i,V,8,0xFF,0xFF); x=1; while (*t) letter(x++,V,*t++,1); for (x=9;x<19;x++) { solid(x,V+1,1,0,0); solid(x,V+6,1,0,0); } bar_n=0; }
static FAR void bar(void) { u8 v; if (bar_n>=80) return; bar_n+=2; v=(u8)(0xFF>>(((bar_n-1)&7)+1)); solid(9+((bar_n-1)>>3),V+2,4,v,v); }
static FAR void clear(u8 v) { u16 a; u8 k; for (k=0;k<2;k++) { R8(0x5001)=0; R8(0x5004)=k?128:0; R8(0x5005)=0; for (a=0;a<256*32;a++) R8(0x5007)=v; } R8(0x5001)=0x40; }
void scene_load(u8 n) { sc=n; FAR_ON; clear(0xFF); }
void scene_on(void) {}
void page(void) { every=1; sc=9; FAR_ON; clear(0); }
void page_show(void) {}
static FAR void text(u8 x,u8 y,const char* t) { while (*t) letter(x++,y*12+14,*t++,0); }
/* twice as large; the letters are 14 points apart */
static FAR void large(u8 y,const char* t) { u8 n=0,i,k,b,x,c,s; u8 w[3]; const u8* f; while (t[n]) n++; x=W/2-n*7; for (;*t;t++,x+=14) { f=FONT+(u8)(*t-32)*8u; for (i=0;i<16;i++) { b=f[i>>1]; w[0]=w[1]=w[2]=0; for (k=0;k<16;k++) if (b&(0x80>>(k>>1))) { s=(x&7)+k; w[s>>3]|=0x80>>(s&7); } for (c=0;c<3;c++) for (k=i>8?1:0;k<2;k++) { if (!w[c]) continue; R8(0x5004)=((x>>3)+c)|(k?128:0); R8(0x5005)=y+2+i+OY; b=R8(0x5006); R8(0x5004)=((x>>3)+c)|(k?128:0); R8(0x5005)=y+2+i+OY; R8(0x5007)=b|w[c]; b=f[i>>1]; } } } }
static void tone(u8 ch,u8 n,u8 v); static void noise(u8 v);
#include "cells.h"
#define AY(r,v) (R8(0x4000+(r))=(v))
static void tone(u8 ch,u8 n,u8 v) { u16 p=period[n]; if (n&&v) { AY(ch<<1,(u8)p); AY((ch<<1)+1,p>>8); AY(8+ch,v); } else AY(8+ch,0); }
/* the chip has three voices: the noise goes to the third one together with the bass */
static void noise(u8 v) { AY(6,12); if (v) { AY(7,0x18); if (v>12||!song) AY(10,v>15?15:v); } else AY(7,0x38); }
__attribute__((interrupt_norecurse)) void vblank_c(void) { music(); }
void game(void);
int main(void) { every=1; R8(0x5001)=0x40; R8(0x5002)=0; R8(0x5003)=0; game(); return 0; }
