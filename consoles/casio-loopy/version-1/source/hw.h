/* hw.h : the console's own part. The picture behind is made in one of two memories of 256 by 256 bytes and shown when it is ready */
#define R16(a) (*(volatile u16*)(a))
#define VIDEO 0x04050000
#define PAGE_(n) ((u32*)(0x04000000+(n)*0x10000))
#define CELLS 0x04041000
#define V 216
extern const u8 datafile[]; volatile u16 tick,shown_; volatile u8 ready; u8 every,song,bang,first_; static u8 bk,sc; static u16 pics_; static u16 list_[2][256]; static u16* sp_; static u32* out_; static u16 front_x,front_y; static u16 sx_[2],sy_[2];
/* ---- behind: 64 words a line, out of a line kept in four places */
static inline void words(u32* o,const u32* p) { u8 n=8; do { u32 a=p[0],b=p[1],c=p[2],d=p[3]; o[0]=a; o[1]=b; o[2]=c; o[3]=d; a=p[4]; b=p[5]; c=p[6]; d=p[7]; o[4]=a; o[5]=b; o[6]=c; o[7]=d; p+=8; o+=8; } while (--n); }
static u16 ln; static const u32 BACK_[3]={BACK0,BACK1,BACK2};
static void row_(u16 y,u8 x) { words(out_,(const u32*)(datafile+BACK_[sc]+(u32)y*2048+((u32)(x&3)<<9)+(x&~3))); out_+=64; }
static void fill_(u8 a,u8 b,u8 x) { out_=PAGE_(bk)+(u32)a*64; ln=b; for (;a<b;a++) row_(a,x); }
static void line_(u8 x,u8 b) { row_(b?ln+LH:ln,x); ln++; }
/* ---- in front: 128 things, the first one of the list is the foremost */
void obj_begin(void) { sp_=list_[bk]; }
#define obj obj
static void obj(u8 id,s16 x,s16 y,u8 f) { u16 a; if (sp_>=list_[bk]+256) return; if (f) x+=ob_w[id]; y-=ob_y[id]; if (x<=-32||x>=W||y<=-32||y>=V) return; a=ob_s[id]|(x&511)|(f?0x4000:0); if (y<0) a|=0x200; *sp_++=(u16)ob_c[id]<<8|(y&255); *sp_++=a; }
static void copy16(u32 to,u32 from,u32 n) { volatile u16* o=(volatile u16*)to; const u16* p=(const u16*)(datafile+from); n>>=1; do *o++=*p++; while (--n); }
#define copy_(to,d) copy_2(to,d)
#define copy_2(to,bank,at,n) copy16(to,at,n)
void put_ent(u8 x,u8 y,u16 e) { R16(0x04040000+((u32)y*32+x)*2)=e; }
#define put(x,y,t) put_ent(x,y,(u16)(t)+1024|0x1000)
static void colours(u16 at,const u16* p,u16 n) { while (n--) { R16(0x04051000+at*2)=*p++; at++; } }
static void off(void) { u16 i; while (ready); every=1; R16(0x0405B002)=0x2200; for (i=0;i<1024;i++) R16(0x04040000+i*2)=1024|0x1000; sp_=list_[bk]; }
static void tone(u8 c,u8 n,u8 v) {} static void noise(u8 v) {} /* no emulator plays this console's sound chip */
#define OWN_CELLS
#include "cells.h"
#define OWNSTAT
static u8 bar_n;
/* the line at the bottom stands in both pictures: 1 is black, 120 white */
static void square_(u8 x,const u8* nib) { u8 y,k,j; for (y=0;y<8;y++) for (k=0;k<2;k++) { u32 v=0; for (j=0;j<4;j++) { u8 q=nib[y*4+k*2+(j>>1)]; v=v<<8|((j&1?q&15:q>>4)?120:1); } PAGE_(0)[(u32)(V+y)*64+x*2+k]=v; PAGE_(1)[(u32)(V+y)*64+x*2+k]=v; } }
static void part(u8 n) { u8 b[32],y,k; for (y=0;y<8;y++) for (k=0;k<4;k++) b[y*4+k]=y==1||y==6?0x11:y>1&&y<6?(k*2<n?0x10:0)|(k*2+1<n?1:0):0; square_(20+(bar_n>>4),b); }
static void status(u8 n) { static const char* const T[4]={"FLIGHT","RACE","CROWD","BATTLE"}; const char* t=T[n]; u8 x=2; static const u32 at[]={PAGE}; while (*t) square_(x++,datafile+at[1]+(u32)((u8)*t++-32)*32); for (bar_n=0;bar_n<160;bar_n+=16) part(0); bar_n=0; }
static void bar(void) { u8 v; if (bar_n>=160) return; bar_n+=3; v=((bar_n&15)>>1)+1; part(v); bar_n++; }
static const u16* const PB[4]={palb0,palb1,palb2,palb3}; static const u16* const PT[4]={palt0,palt1,palt2,palt3};
void scene_load(u8 n) { u32 i; u8 x,y; off(); sc=n; pics_=0; for (i=0;i<0x8000;i++) PAGE_(0)[i]=0x01010101; colours(0,PB[n],112); colours(128,PT[n],64);
	if (n==0) { copy16(CELLS,THINGS0,8192); copy_(CELLS+0x2000,BGX0); copy_(0x04040000,MAPX0); copy_(0x04051000+192*2,PALX0); }
	else if (n==1) { copy16(CELLS,THINGS1,8192); copy_(CELLS+0x2000,BGX1); copy_(0x04040000,MAPX1); copy_(0x04051000+192*2,PALX1); }
	else if (n==2) { copy16(CELLS,THINGS2,8192); copy_(CELLS+0x2000,BGX2); copy_(0x04040000,MAPX2); copy_(0x04051000+192*2,PALX2); }
	else { copy16(CELLS,THINGS3,8192); copy_(CELLS+0x2000,BGX3); copy_(0x04040000,MAPX3); copy_(0x04051000+192*2,PALX3); }
	for (y=V/8;y<32;y++) for (x=0;x<32;x++) put_ent(x,y,1024|0x1000);
	R16(0x04051000+120*2)=0x7FFF; }
void scene_on(void) { while (ready); R16(0x0405B002)=0x2245; }
void page(void) { u16 i; off(); sc=9; for (i=0;i<0x4000;i++) PAGE_(0)[i]=0x01010101; }
void page_show(void) { R16(0x0405A002)=0; R16(0x0405A004)=0; R16(0x04059008)=0; R16(0x04051002)=0x866; R16(0x0405B002)=0x2205; }
/* ---- walls: 64 upright strips of four points out of a picture of stones; ceiling and floor are lines */
#define HHSS
#define TEXU
static u8 hh[NC],ss[NC],tu[NC];
/* one upright strip of n lines: 64.16 numbers for the place in the picture */
#define ONE "mov %2,r0\n shlr16 r0\n and #63,r0\n shll2 r0\n mov.l @(r0,%3),%1\n add %4,%2\n mov.l %1,@%0\n add %5,%0\n "
static inline u32* strip(u32* o,const u32* p,u32 t,u32 st,u16 n) { u32 a; u16 k=n>>3; n&=7;
	if (k) do { __asm__ volatile(ONE ONE ONE ONE ONE ONE ONE ONE:"+r"(o),"=&r"(a),"+r"(t):"r"(p),"r"(st),"r"(256):"r0","t","memory"); } while (--k);
	if (n) do { __asm__ volatile(ONE:"+r"(o),"=&r"(a),"+r"(t):"r"(p),"r"(st),"r"(256):"r0","t","memory"); } while (--n); return o; }
/* near walls: two lines at once */
#define TWO "mov %2,r0\n shlr16 r0\n and #63,r0\n shll2 r0\n mov.l @(r0,%3),%1\n add %4,%2\n mov.l %1,@%0\n add %5,%0\n mov.l %1,@%0\n add %5,%0\n "
static inline void strip2(u32* o,const u32* p,u32 t,u32 st,u16 n) { u32 a; u16 k=n>>3; n=(n&7)>>1; st<<=1; if (k) do { __asm__ volatile(TWO TWO TWO TWO:"+r"(o),"=&r"(a),"+r"(t):"r"(p),"r"(st),"r"(256):"r0","t","memory"); } while (--k); while (n--) __asm__ volatile(TWO:"+r"(o),"=&r"(a),"+r"(t):"r"(p),"r"(st),"r"(256):"r0","t","memory"); }
/* ceiling and floor: whole lines of one word */
static void room_lines(void) { const u32* p=(const u32*)(datafile+ROOM); u32* o=PAGE_(bk); u8 n=V; do { u32 v=*p++; u8 k=4; do { o[0]=v; o[1]=v; o[2]=v; o[3]=v; o[4]=v; o[5]=v; o[6]=v; o[7]=v; o[8]=v; o[9]=v; o[10]=v; o[11]=v; o[12]=v; o[13]=v; o[14]=v; o[15]=v; o+=16; } while (--k); } while (--n); }
#define draw_walls draw_walls
#define WALLS static void draw_walls(void) { u8 i; room_lines(); for (i=0;i<NC;i++) { u32* o=PAGE_(bk)+i; u16 h=tall[zb[i]],top,n; u8 s=ss[i]>>4,d=zb[i]>>5,k=h>=170?0:h>=75?1:2; const u32* p; u32 t,st; \
	if (h<4) h=4; if (d>3) d=3; if (s&1) d++; p=(const u32*)(datafile+WALLTEX)+((u32)((s>>1)*5+d)*3+k)*4096+((tu[i]>>2)<<6); st=(64ul<<16)/h; t=st>>1; top=h>=V?0:(V-h)>>1; n=h>=V?V:h; if (h>V) t+=st*((h-V)>>1); \
	o+=top*64; if (h>=150) strip2(o,p,t,st,n); else strip(o,p,t,st,n);  } }
void present(void) { while (sp_<list_[bk]+256) { *sp_++=0; *sp_++=0; } front_x=sc==0?pics_>>1:sc==1?pics_>>2:0; pics_++; ready=1; while (ready); bk^=1; }
/* 60 times a second */
void __attribute__((interrupt_handler)) vblank(void) { u16 i; tick++; if (ready&&(u16)(tick-shown_)>=every) { volatile u32* o=(volatile u32*)VIDEO; const u32* p=(const u32*)list_[bk]; for (i=16;i;i--) { o[0]=p[0]; o[1]=p[1]; o[2]=p[2]; o[3]=p[3]; o[4]=p[4]; o[5]=p[5]; o[6]=p[6]; o[7]=p[7]; o+=8; p+=8; } R16(0x04059008)=bk?0x100:0; R16(0x0405A002)=front_x; shown_=tick; ready=0; } }
void game(void);
int main(void) { R16(0x04058000)=0; R16(0x04059030)=0; R16(0x04059020)=0xFF; R16(0x04059028)=0xFF; R16(0x0405A000)=6; R16(0x0405A020)=0; R16(0x0405A00A)=0xE0DC; R16(0x0405A010)=0; R16(0x0405A012)=0xBA98; R16(0x0405B000)=0; R16(0x0405B004)=0x47; R16(0x0405B006)=0; R16(0x0405B008)=0;
	copy_(CELLS+1024*32,PAGE); copy_(0x04051000+13*32,PALP); every=1; R16(0x0405C000)=4; game(); return 0; }
