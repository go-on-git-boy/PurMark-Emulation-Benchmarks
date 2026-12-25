/* hw.h : the XaviXPORT's own part. Two layers of squares and 256 things. Behind every line of the picture says for itself where it begins and which colours it has: a raster interrupt a line (start.S).
   BATTLE: two layers of squares 8 by 16, the second one half a square further right: 64 slices of wall; the lines change the colour behind them. */
#define P8(a) (*(volatile u8*)(a))
#define MAXS 254
#define ZP __attribute__((section(".zp.bss")))
#define HIDDEN 0x80
extern volatile u16 tick; extern u8 line_,irq_a[],irq_b[],irq_c[];
volatile u16 shown_; volatile u8 ready_; u8 every,song,bang,first_; static u8 sc,bf,ns,nold,flat_,pb_;
#define SPR ((u8*)0x0800) /* eight lists of 256: kind, size, y, x, x's high bit, address */
#define MAPS 0x10 /* pages: squares of the scene; BATTLE has two sets of 12 */
#define STLO ((u8*)0x2800)
#define STHI ((u8*)0x2900)
#define XL ((u8*)0x2A00) /* where lines begin, their colours; two sets */
#define SREG ((volatile u8*)0x2E00)
#define AT_(b,o,n) ((o)+0x10000ul)
#define LEN_(b,o,n) (n)
#define ADDR(...) AT_(__VA_ARGS__)
#define LEN(...) LEN_(__VA_ARGS__)
u8 *lp,*lq;
static void dma_(u32 from,u16 to,u16 n) { P8(0x7981)=(u8)from; P8(0x7982)=(u8)(from>>8); P8(0x7983)=(u8)(from>>16)|0x80; P8(0x7984)=(u8)to; P8(0x7985)=to>>8; P8(0x7986)=(u8)n; P8(0x7987)=n>>8; P8(0x7980)=1; while (P8(0x7980)&1); }
/* lists of 16 colours; the first colour of each can be nothing */
static void pal_(u32 from,u8 n,u8 to,u8 holes) { u16 a=0x6800+((u16)to<<4); for (;n;n--) { dma_(from,a,16); if (holes) P8(a)=0x1F; from+=16; dma_(from,a+256,16); from+=16; a+=16; } }
static void base_(u32 a) { P8(0x6A00)=(u8)(a>>8); P8(0x6A01)=(u8)(a>>16)|0x80; }
static void map_(u32 from,u8 page,u16 n) { u8 *a=(u8*)((u16)page<<8),*b=a+1024,*e=(u8*)0x2A00; while (n) { u16 k=n>256?256:n; u8 i=0,j=0; dma_(from,(u16)e,k); do { a[j]=e[i]; b[j]=e[i+1]; i+=2; j++; } while (i!=(u8)k); from+=k; n-=k; a+=128; b+=128; } }
/* ---- behind */
static void obj_begin(void) { ns=0; }
static void fill_(u8 a,u8 b,u8 x) { u8 *p=XL+((u16)bf<<9)+16+a,*q=p+256,n=b-a; do { *p++=x; *q++=1; } while (--n); lp=p; lq=q; }
/* ---- in front */
#define S0 SPR
static void cell(s16 x,s16 y,u8 t,u8 a,u8 f) { u8 i=ns,h; u16 d; if (i>=MAXS) return; ns=i+1; x-=120; if (x<0) { if (x<-128) { S0[1024+i]=0; h=0; x|=0x80; } else h=1; } else h=x>127; S0[i]=(u8)((a+pb_)<<4)|6|h; S0[1024+i]=h; S0[256+i]=0x8C|f; S0[512+i]=104-(u8)y; S0[768+i]=(u8)x; d=(u16)t<<7; S0[1280+i]=(u8)d; S0[1536+i]=(d>>8)+flat_; }
#define CELL_FAST { u8 i=ns,k=(u8)((a+pb_)<<4)|6,s=0x8C|flip; u8 yb=104-(u8)y,xb=(u8)x-120; if ((u8)(MAXS-i)<n) return; ns=i+n; do { u8 v=xb+(flip?(u8)(w-p[0]):p[0]),h,t=p[2]; h=v>>7; S0[i]=k|h; S0[1024+i]=h; S0[256+i]=s; S0[512+i]=yb-p[1]; S0[768+i]=v; S0[1280+i]=t<<7; S0[1536+i]=(t>>1)+flat_; i++; p+=3; } while (--n); }
static void put_ent(u8 x,u8 y,u16 e) { (void)y; STLO[x]=(u8)e; STHI[x]=e>>8; }
/* ---- walls */
#define TEXU
static u8 tu[NC],lv[NC];
#define FINE lv[i]=wallh[d>4095?1023:d>>2];
static u8 hh[NC],ss[NC];
#define HHSS
#define draw_walls draw_walls
#define NC2 (NC/2)
#define WALLS static void half_(u8 i,u8* m) { u8 x; for (x=0;x<NC2;x++,i+=2,m++) { u8 l=lv[i],n=wallrows[l],s=ss[i]>>4,d=zb[i]>>6,r,a=7-(n>>1); u16 k=wallat[l]+(u16)((u8)(s>>1)*32+(tu[i]>>3))*n; u8 *p=m; if (d>2) d=2; if (s&1) d++; d=(u8)(((s>>1)*4+d+1)<<4)|1; \
	for (r=0;r<7;r++) { if (r>=a) { p[0]=(u8)k; p[512]=k>>8; k++; } else p[0]=p[512]=0; p[1024]=d; p+=32; } n=7-a; for (r=0;r<7;r++) { if (r<n) { p[0]=(u8)k; p[512]=k>>8; k++; } else p[0]=p[512]=0; p[1024]=d; p+=32; } } } \
	static void draw_walls(void) { u8* m=(u8*)((MAPS+(bf?12:0))<<8); half_(0,m); half_(1,m+1536); }
/* ---- pages with letters */
void put(u8 x,u8 y,u8 t) { ((u8*)(MAPS<<8))[((u16)y<<5)+x]=t; }
/* ---- a scene */
static u8 fx_; static u8 regs[2][16]; /* what the two layers are to be */
static void show_(void) { ready_=1; while (ready_); bf^=1; }
static void layers(u8 b,u8 on) { u8* r=regs[b]; u8 p=MAPS; if (on==2) { if (b) p+=12; r[0]=p; r[1]=p+2; r[2]=p+4; r[3]=0x26; r[4]=0; r[5]=244; r[6]=1; r[7]=0x89; r[8]=p+6; r[9]=p+8; r[10]=p+10; r[11]=0x26; r[12]=4; r[13]=244; r[14]=1; r[15]=0x89; }
	else { r[0]=p; r[1]=p+4; r[2]=0; r[3]=6; r[4]=0; r[5]=240; r[6]=1; r[7]=on?0x81:0; r[8]=p+8; r[9]=p+12; r[10]=0; r[11]=6; r[12]=0; r[13]=240; r[14]=0xFF; r[15]=on==1?0x81:0; } }
static void rest_(void) { u8 i=ns; while (i<nold) S0[512+i++]=HIDDEN; nold=ns; }
static void lines0(void) { u8 i=0; do { XL[i]=XL[512+i]=0; XL[256+i]=XL[768+i]=1; } while (++i); }
static void off(void) { obj_begin(); rest_(); every=1; layers(0,0); layers(1,0); sc=9; show_(); P8(0x6800)=0; P8(0x6900)=0; { u8* p=(u8*)(MAPS<<8); u16 n=0x1800; while (n--) *p++=0; } }
static void scene_load(u8 n) { u8 i,on=1; off(); fx_=0; pb_=2;
#define SCENE(n) base_(ADDR(TILES##n)); map_(ADDR(MAPA##n),MAPS,LEN(MAPA##n)); map_(ADDR(MAPX##n),MAPS+8,LEN(MAPX##n)); pal_(ADDR(PALB##n),NPB##n,0,0); pal_(ADDR(PALX##n),1,15,1); pal_(ADDR(PALF##n),NPF##n,2,1); { u32 a=ADDR(THINGS##n); flat_=(u8)(a>>8); i=(u8)(a>>16)|0x80; }
	if (n==0) { SCENE(0) } else if (n==1) { SCENE(1) } else if (n==2) { SCENE(2) } else { on=2; pb_=13; base_(ADDR(SLICES_)); pal_(ADDR(PALB3),1,0,0); pal_(ADDR(PALW),12,1,1); pal_(ADDR(PALF3),NPF3,13,1); { u32 a=ADDR(THINGS3); flat_=(u8)(a>>8); i=(u8)(a>>16)|0x80; } }
	{ u8 k=0; do S0[1792+k]=i; while (++k); } lines0(); layers(0,on); layers(1,on); sc=n; irq_c[1]=232; }
static void page(void) { off(); base_(ADDR(PAGE)); pal_(ADDR(PALP),1,0,0); lines0(); layers(0,3); layers(1,3); irq_c[1]=240; }
static void scene_on(void) {}
static void page_show(void) { show_(); }
#define mul8 mul8_
static inline u16 mul8_(u8 a,u8 b) { P8(0x7FF3)=a; P8(0x7FF4)=b; __asm__ volatile("nop\nnop"); u8 l=P8(0x7FF5); return l|(u16)P8(0x7FF6)<<8; }
#define muls muls
static s16 muls(s8 a,s8 b) { P8(0x7FF2)=3; P8(0x7FF3)=a; P8(0x7FF4)=b; __asm__ volatile("nop\nnop"); u8 l=P8(0x7FF5),h=P8(0x7FF6); P8(0x7FF2)=0; return (s16)(l|(u16)h<<8); }
/* ---- sound: a tone starts and dies away by itself; several voices together make it loud enough */
static u8 vo[2],hit_;
static void start_(u32 a,u16 rate,u8 v,u8 n,u8 vol) { for (;n;n--,v++) { u8 i=v<<4,m=1<<(v&7),k=v>>3; vo[k]&=~m; P8(0x75F0+k)=vo[k]; SREG[i]=(u8)rate|3; SREG[(u8)(i+1)]=rate>>8; SREG[(u8)(i+2)]=SREG[(u8)(i+4)]=(u8)a; SREG[(u8)(i+3)]=SREG[(u8)(i+5)]=(u8)(a>>8); SREG[(u8)(i+6)]=(u8)(a>>16)|0x80; SREG[(u8)(i+8)]=vol; vo[k]|=m; P8(0x75F0+k)=vo[k]; } }
static void tone(u8 c,u8 n,u8 v) { if (!v) { if (vo[0]|vo[1]) { vo[0]=vo[1]=0; P8(0x75F0)=0; P8(0x75F1)=0; } return; } if (v<12||!n) return; { u16 p=period[n]<<2; if (c==0) start_(ADDR(LEAD),p,0,3,14); else if (c==1) start_(ADDR(SECOND),p,3,2,12); else start_(ADDR(BASS),p<<1,5,4,15); } }
static void noise(u8 v) { if (v>hit_) { if (v>9) start_(ADDR(BOOM),1400<<2,9,4,15); else if (v>7) start_(ADDR(DRUM),1600<<2,9,3,15); else start_(ADDR(TICK),1600<<2,9,2,11); } hit_=v; }
#include "cells.h"
static void present(void) { if (sc<3) { fx_++; regs[bf][12]=sc==1?(u8)(fx_*3):sc==2?(u8)(fx_<<1):fx_; } rest_(); show_(); }
/* ---- 60 times a second, when the picture is finished */
static u8 bs_;
__attribute__((used,interrupt_norecurse)) void nmi_c(void) { u8 i; const u8* r; P8(0x6FF8)=0xF0; tick++;
	if (ready_&&(u16)(tick-shown_)>=every) { bs_=bf; P8(0x6FE1)=0; P8(0x6FE2)=0x08; P8(0x6FE5)=0; P8(0x6FE6)=0; P8(0x6FE0)=0x40; if (ba) { u16 e=STAT[sc][bt]; put_ent(ba,0,e); ba=0; } shown_=tick; ready_=0; }
	r=regs[bs_]; for (i=0;i<8;i++) { P8(0x6FC8+i)=r[i]; P8(0x6FD0+i)=r[i+8]; }
	if (sc==3) { irq_a[1]=(u8)(u16)room_a; irq_a[2]=(u16)room_a>>8; irq_a[4]=0; irq_a[5]=0x68; irq_b[1]=(u8)(u16)room_b; irq_b[2]=(u16)room_b>>8; irq_b[4]=0; irq_b[5]=0x69; }
	else { i=bs_<<1; irq_a[1]=0; irq_a[2]=0x2A+i; irq_a[4]=0xCC; irq_a[5]=0x6F; irq_b[1]=0; irq_b[2]=0x2B+i; irq_b[4]=0xCE; irq_b[5]=0x6F; }
	line_=16; P8(0x6FFA)=128; P8(0x6FFB)=15; music(); }
void game(void);
int main(void) { u16 i; P8(0x6FF8)=0; P8(0x7810)=1; P8(0x7FF9)=0; for (i=0;i<2048;i++) S0[i]=0; i=0; do { S0[512+i]=HIDDEN; P8(0x6400+i)=0; P8(0x6200+i)=HIDDEN; P8(0x6800+i)=0x1F; P8(0x6900+i)=0; } while (++i<256); for (i=0;i<16;i++) P8(0x6FC8+i)=0; P8(0x6FD8)=4; P8(0x6FEA)=0; P8(0x7FF2)=0; P8(0x75F6)=255; P8(0x75F7)=0x2E; P8(0x75F0)=0; P8(0x75F1)=0; every=1; layers(0,0); layers(1,0); lines0(); irq_c[1]=240; P8(0x6FFA)=128; P8(0x6FFB)=15; P8(0x6FF8)=0xF0; __asm__ volatile("cli"); game(); return 0; }
