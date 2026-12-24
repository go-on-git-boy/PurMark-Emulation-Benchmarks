/* hw.h : the console's own part: everything, the land behind too, is a list of pictures that the copying chip puts into the picture in memory. start.S has the beginning */
#define R8(a) (*(volatile u8*)(a))
#define R16(a) (*(volatile u16*)(a))
extern volatile u16 tick,shown_; extern volatile u8 ready; extern u8 lnk; extern u16 dispat; u8 every,song,bang,first_;
extern u8 pool[],font_ram[]; /* the pictures of the scene */
static u8 *things_at,*font_at=font_ram; static u8 sc,bk,pal_now;
static const u16 SCREEN[2]={0xC038,0xE018};
/* the chip multiplies too */
static inline u16 mul8(u8 a,u8 b) { R8(0xFC52)=a; R8(0xFC53)=0; R8(0xFC54)=b; R8(0xFC55)=0; while (R8(0xFC92)&0x80); return R16(0xFC60); }
#define mul8 mul8
static inline u16 mulh(u16 a,u8 b) { R8(0xFC52)=(u8)a; R8(0xFC53)=a>>8; R8(0xFC54)=b; R8(0xFC55)=0; while (R8(0xFC92)&0x80); return R16(0xFC61); }
#define mulh mulh
void cart_read(u8 block,void* to,u16 n);
#define load_(b,a,n,to) cart_read(64+((a)>>10),to,n)
#define load(...) load_(__VA_ARGS__)
/* ---- one picture for the chip */
typedef struct S { u8 c0,c1,coll; struct S* next; const u8* data; s16 x,y; u16 hs,vs; u8 pen[8]; } S;
#define LIT 0x90	/* points as they are, with a size and pens; the chip leaves out the last point of a line */
#define PACK 0x10
#define NOT_ 0x04
static S back[104],front[80]; static u8 nf,nl; static S *lp,*tail,*head; static u8 dark[LH]; static u8 lpen[2][8];
static const u8 solid[]={3,0x3C,0,0};
static const u8* pens_of[4]={pen0,pen1,pen2,pen3}; static const u16* lines_at[3]={lineat0,lineat1,lineat2};
static void pens(S* s,const u8* p) { u8 i; for (i=0;i<8;i++) s->pen[i]=p[i]; }
static S* set(S* s,u8 c0,u8 c1,const u8* d,s16 x,s16 y,u16 hs,u16 vs) { s->c0=c0; s->c1=c1; s->coll=0x20; s->next=s+1; s->data=d; s->x=x; s->y=y; s->hs=hs; s->vs=vs; return s; }
static S* rect(S* s,s16 x,u8 y,u8 w,u8 h,u8 pen) { set(s,1,PACK,solid,x,y,(u16)w<<5,(u16)h<<8); s->pen[0]=pen; return s; }
static void run(S* first) { R16(0xFC04)=0; R16(0xFC06)=0; R16(0xFC08)=SCREEN[bk]; R16(0xFC10)=(u16)first; R8(0xFC92)=0x20; R8(0xFD90)=0; R8(0xFC91)=1; do R8(0xFD91)=0; while (R8(0xFC92)&1); }
static void flip(void) { dispat=SCREEN[bk]; bk^=1; ready=1; }
/* ---- behind: areas that move as one, then line after line. Each twice, 256 points apart */
static void place(S* s,u8 x) { s->x=(s16)x-256; if (x) s->c1&=~NOT_; else s->c1|=NOT_; s++; s->x=x; if (x<W) s->c1&=~NOT_; else s->c1|=NOT_; }
static void fill_(u8 a,u8 x) { place(lp,x); lp+=2; nl=0; }
static void line_(u8 x,u8 b) { S* s=lp; place(s,x); if (dark[nl]!=b) { dark[nl]=b; pens(s,lpen[b]); pens(s+1,lpen[b]); } nl++; lp+=2; }
static void behind(u8 y) { u8 i; for (i=0;i<2;i++) { set(lp,0xC1,LIT,pool+lines_at[sc][y],0,y,256,256); pens(lp,lpen[0]); tail=lp++; } }
/* ---- in front: the first one is the nearest, so the list is tied together from its end */
static S* chain;
void obj_begin(void) { nf=0; lp=back; chain=0; }
static void obj(u8 id,s16 x,s16 y,u8 f) { const u8* t=things+id*7; S* s; if (nf>=80||y<=-32||y>=H-8) return; s=front+nf++; x+=t[4]; if (f) { x+=t[6]; s->c0=0xE4; } else s->c0=0xC4; s->x=x; s->y=y+t[5]; s->data=things_at+(t[0]|t[1]<<8); s->hs=s->vs=t[2]|t[3]<<8; s->next=chain; chain=s; }
/* ---- the line at the bottom */
static S stat_[16]; static u8 bar_n;
static const char* const NAMES[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static S* letter(S* s,u8 c,s16 x,u8 y,u8 pen,u16 size) { set(s,4,LIT,font_at+(c-32)*17,x,y,size,size); s->pen[0]=pen; return s; }
static void status(u8 n) { const char* t=NAMES[n]; S* s=stat_; u8 x=8; rect(s++,0,H-8,W,8,0); while (*t) { letter(s++,*t++,x,H-8,15,256); x+=8; } rect(s++,W-88,H-7,80,6,15); rect(s++,W-88,H-6,80,4,0); rect(s,W-88,H-6,1,4,15); s->next=0; bar_n=0; }
static void bar(void) { S* s=stat_; while (s->next) s=s->next; if (bar_n<80) bar_n+=2; s->hs=(u16)bar_n<<5; }
static void colours(const u8* p) { u8 i; for (i=0;i<32;i++) R8(0xFDA0+i)=p[i]; }
static u8 newpal[32]; static const u8 blackpal[32];
static void off(void) { while (ready); every=1; colours(blackpal); }
void scene_load(u8 n) { u16 k; u8 i; off(); sc=n; every=1; nl=0; lp=back; for (i=0;i<LH;i++) dark[i]=0; 
	for (i=0;i<8;i++) { lpen[0][i]=pens_of[n][i]; lpen[1][i]=pens_of[n][i+8]; }
#define SIZE_(b,a,n) n
#define SIZE(...) SIZE_(__VA_ARGS__)
#define SCENE(n) load(BG##n,pool); things_at=pool+SIZE(BG##n); load(FG##n,things_at); load(PAL##n,newpal);
	if (n==0) { SCENE(0) } else if (n==1) { SCENE(1) } else if (n==2) { SCENE(2) } else { SCENE(3) }
	if (n<2) { behind(0); for (i=LAND;i<H-8;i++) behind(i); } else if (n==2) { behind(0); behind(BAND1); behind(BAND2); for (i=BAND3;i<H-8;i++) behind(i); }
	else { rect(lp++,0,0,W,HORIZ,landpen[0]); rect(lp++,0,HORIZ,W,6,landpen[1]); rect(lp++,0,HORIZ+6,W,9,landpen[2]); rect(lp++,0,HORIZ+15,W,13,landpen[3]); rect(lp++,0,HORIZ+28,W,H-8-HORIZ-28,landpen[4]); for (i=0;i<NC;i++) { set(lp,0xC5,LIT,pool,(s16)i*4,0,512,256); dark[i]=0; pens(lp,wallpen); tail=lp++; } }
	for (i=0;i<80;i++) { set(front+i,0xC4,PACK,0,0,0,256,256); for (k=0;k<8;k++) front[i].pen[k]=(u8)(k*0x22+1); } }
void scene_on(void) { while (ready); colours(newpal); }
/* ---- walls: a column of a picture for each ray, as high as it has to be */
#define HHSS
#define TEXU
static u8 hh[NC],ss[NC],tu[NC];
#define draw_walls draw_walls
static void draw_walls(void);
#define WALLS static void draw_walls(void) { u8 i,h,k,b; u16 a; S* s=back+5; for (i=0;i<NC;i++,s++) { h=tall[zb[i]]; k=ss[i]>>4; b=k&1; a=((u16)(k>>1)*16+(tu[i]>>4))*193; s->data=pool+a; s->y=(s16)HORIZ-h; s->vs=(u16)h<<3; if (dark[i]!=b) { dark[i]=b; pens(s,b?wallpen+8:wallpen); } } }
/* ---- pages with letters */
void page(void) { off(); sc=9; nf=0; lp=back; rect(lp,0,0,W,H,0); tail=lp++; pal_now=0; }
#define LETTERS 104
static void flush(void) { tail->next=0; run(back); lp=back; }
static void put_(u8 c,s16 x,u8 y,u8 pen,u16 size) { if (c==' ') return; if (lp==back+LETTERS) flush(); letter(lp,c,x,y,pen,size); tail=lp++; }
static void text(u8 x,u8 y,const char* t) { s16 p=(s16)x*8+1; while (*t) { put_(*t++,p,y*10+2,1,256); p+=8; } }
static void large(u8 y,const char* t) { u8 n=0; s16 p; while (t[n]) n++; p=W/2-(n*15>>1)+1; while (*t) { put_(*t,p+1,y+2,3,512); put_(*t++,p,y+1,2,512); p+=15; } }
static const u8 pagepal[32]={1,15,12,7,0,0,0,0,0,0,0,0,0,0,0,15, 0x31,0xFF,0x4F,0x4F,0,0,0,0,0,0,0,0,0,0,0,0xFF};
void page_show(void) { flush(); flip(); while (ready); colours(pagepal); }
static void tone(u8 ch,u8 n,u8 v); static void noise(u8 v);
#include "cells.h"
void present(void) { while (ready); tail->next=chain?chain:stat_; if (nf) front[0].next=stat_; run(back); flip(); }
static void tone(u8 ch,u8 n,u8 v) { u16 a=0xFD20+ch*8,p=period[n]; if (!n) v=0; R8(a)=v<<1; R8(a+4)=(u8)p; R8(a+5)=p>>8; }
static void noise(u8 v) { R8(0xFD38)=v<<2; }
__attribute__((interrupt_norecurse)) void vblank_c(void) { music(); }
void game(void);
static void sound_on(void) { u8 i; u16 a=0xFD20; for (i=0;i<4;i++,a+=8) { R8(a)=0; R8(a+1)=i<3?1:0x39; R8(a+3)=0x55; R8(a+7)=0; R8(a+4)=60; R8(a+5)=i<3?0x18:0x19; } R8(0xFD50)=0; }
int main(void) { every=1; bk=0; R8(0xFC28)=0x7F; R8(0xFC29)=0; R8(0xFC2A)=0x7F; R8(0xFC2B)=0; R8(0xFC83)=0xF3; R8(0xFC90)=1; sound_on(); load(FONT,font_at); __asm__ volatile("cli"); game(); return 0; }
