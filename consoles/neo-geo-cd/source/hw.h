/* hw.h : the console's own part. start.S has the beginning and the interrupt of the lines.
   The picture behind is one row of 32 columns, 512 points wide: moving the first column moves all of them, so every second line can have a new place.
   Things and walls exist twice, one set is shown while the other one is made. The game counts 256 points across, the picture has 320 */
#define R8(a) (*(volatile u8*)(a))
#define R16(a) (*(volatile u16*)(a))
#define VADDR R16(0x3C0000)
#define VDATA R16(0x3C0002)
#define VSTEP R16(0x3C0004)
#define VMODE R16(0x3C0006)
#define VBOTH (*(volatile unsigned long*)0x3C0000)
#define vput(a,d) (VBOTH=(unsigned long)(u16)(a)<<16|(u16)(d)) /* place and value at once, so that the interrupt of the lines can't come between */
#define COLOUR(n) R16(0x400000+(n)*2)
#define SCB2 0x8000
#define SCB3 0x8200
#define SCB4 0x8400
#define WALL 1	/* the walls' sprites: 1 to 64 and 65 to 128 */
#define ROOMS 174 /* 33 + 2*174 = 381, all the chip has. With the maze's walls 126 */
#define ROOM room_
static u16 room_=126;
extern const u8 datafile[];
volatile u16 tick,shown_; volatile u8 ready; u8 every,song,bang,first_; static u8 bk,sc; 
typedef struct { u16 shrink[ROOMS],y[ROOMS],x[ROOMS]; } LIST; static LIST list[2]; static u16 room,from_[2],free_,old_; /* sprites are given out from the highest number down: the first one is in front */
static u16 wally[NC],wallz[NC];
u16 lines[2][H*2+8]; static u16* lp; static u16 firstx[2]; static u16 begin; u16* lineat; static u8 nfill; /* for each line: place, list of colours */
void put_ent(u8 x,u8 y,u16 e) { vput(0x7000+((u16)x+4)*32+y+2,e); }
void put(u8 x,u8 y,u8 t) { put_ent(x,y,t); }
void obj_begin(void) { free_=ROOM; lp=lines[bk]; nfill=0; }
#define WIDE(x) ((x)+((x)>>2))
#define SAME 1 /* no change here */
#define PLACE(x) ((u16)(x)<<7)
static void line_(s16 x,u8 b) { x=WIDE(x); lp[0]=PLACE(x); lp[1]=b?0x0F:0x1F; lp+=2; }
static void fill_(u8 a,u16 x) { u8 y; if (!nfill++) { firstx[bk]=PLACE(x); return; } y=(a==BAND1?BAND2-BAND1:BAND3-BAND2)/2; lp[0]=PLACE(x); lp[1]=0x1F; lp+=2; while (--y) { lp[0]=SAME; lp[1]=0x1F; lp+=2; } }
#define obj obj
static void obj(u8 id,s16 x,s16 y,u8 f) { const s16* t=things+id*8; s16 c=t[1],k,p=t[3]; u16 n,a,tile,at; LIST* l=&list[bk]; if (free_<c||y>=H-8) return; x+=t[6]; x=WIDE(x)-(p>>1); y+=t[7]-p; if (x<=-p||x>=320||y<=-p) return; free_-=c; n=free_; at=(room+(bk?ROOM:0)+n)<<6; tile=t[0]; a=t[5]; if (f) { a|=1; tile+=(c-1)*c; }
	l->x[n]=(u16)x<<7; l->y[n]=(u16)(496-y)<<7|t[4];
	for (k=0;k<c;k++) { l->shrink[n]=t[2]; if (k) l->y[n]=0x40; n++; vput(at,tile); vput(at+1,a); if (c>1) { vput(at+2,tile+1); vput(at+3,a); if (c>2) { vput(at+4,tile+2); vput(at+5,a); vput(at+6,0); } else { vput(at+4,0); vput(at+6,0); } } else { vput(at+2,0); vput(at+4,0); } at+=64; tile+=f?-c:c; } }
static void show(void) { ready=1; while (ready); }
static void stream(u16 at,const u16* p,u16 n) { volatile u16* o=(volatile u16*)0x3C0000; if (!n) return; o[2]=1; o[0]=at; o++; do *o=*p++; while (--n); }
static void same(u16 at,u16 v,u16 n) { VSTEP=1; VADDR=at; while (n--) VDATA=v; }
extern void raster(void),raster_floor(void); extern volatile unsigned long vec_line;
static void quiet(void) { begin=0; VMODE=0; R16(0x3C000C)=2; }
static u8 dark_; /* nothing but the colour behind */
static void off(void) { u16 i; while (ready); every=1; quiet(); dark_=1; same(0,0,0x7000); same(SCB2,0,0x600); same(0x7000,0,0x500); for (i=0;i<2;i++) { R8(i?0x3A000F:0x3A001F)=0; COLOUR(4095)=0; COLOUR(0)=0x8000; } R8(0x3A001F)=0; from_[0]=from_[1]=ROOM; obj_begin(); }
static void colours(u16 at,const u16* p,u16 n) { volatile u16* o=&COLOUR(at); while (n--) *o++=*p++; }
static u16 backc[2];
void scene_load(u8 n) { u16 i,k; static const u16* const A[3]={cola0,cola1,cola2}; static const u16* const B[3]={colb0,colb1,colb2}; static const u16 AT[3]={BACK0,BACK1,BACK2}; off(); sc=n; bk=0; room_=n==3?126:ROOMS; from_[0]=from_[1]=ROOM; obj_begin(); room=n==3?129:33;
	for (k=0;k<2;k++) { R8(k?0x3A000F:0x3A001F)=0; COLOUR(16+14)=0x8000; COLOUR(16+15)=0x7FFF;
#define THINGS_(n) colours(256,colt##n,sizeof colt##n/2)
		if (n==0) THINGS_(0); else if (n==1) THINGS_(1); else if (n==2) THINGS_(2); else THINGS_(3);
		if (n<3) { colours(8*16,k?B[n]:A[n],16); backc[k]=A[n][0]; } else { colours(32*16,wallcol,24*16); backc[k]=floorcol[0]; } }
	R8(0x3A001F)=0;
	if (n<3) { for (i=0;i<32;i++) { VSTEP=1; VADDR=(1+i)<<6; for (k=0;k<14;k++) { VDATA=AT[n]+k*32+i; VDATA=0x800; } } same(SCB2+1,0xFFF,32); same(SCB3+1,0x40,32); vput(SCB3+1,496<<7|14); }
	else for (i=0;i<2;i++) { same(SCB2+WALL+i*NC,0x4FF,NC); for (k=0;k<NC;k++) vput(SCB4+WALL+i*NC+k,(k*5)<<7); }
	for (i=0;i<40;i++) vput(0x7000+i*32+H/8+1,0x1201); /* black */
	begin=n==3?HORIZ:n==2?BAND1:LAND; }
void scene_on(void) { u8 k; __asm__ volatile("move.w #0x2700,%%sr":::"cc"); dark_=0; for (k=0;k<2;k++) { R8(k?0x3A000F:0x3A001F)=0; COLOUR(4095)=backc[k]; } R8(0x3A001F)=0; __asm__ volatile("move.w #0x2000,%%sr":::"cc"); }
/* ---- walls: a column of a picture for each ray, made as high as it has to be by the chip. From half the height on a picture with half the points */
#define HHSS
#define TEXU
static u8 hh[NC],ss[NC],tu[NC];
#define draw_walls draw_walls
static void draw_walls(void);
#define WALLS static void draw_walls(void) { u16 i,h,t,a,k,at=(WALL+(bk?NC:0))<<6; volatile u16* o=(volatile u16*)0x3C0002; VSTEP=1; for (i=0;i<NC;i++,at+=64) { k=zb[i]; h=(u16)tall[k]<<1; a=(32+(ss[i]>>5)*8+(ss[i]&16?4:0)+(k<40?0:k<80?1:k<140?2:3))<<8; t=WALLS_AT+(((ss[i]>>5)*32+(tu[i]>>3))*24); VADDR=at; wally[i]=(u16)(496-HORIZ+(h>>1))<<7|((h+15)>>4); \
	if (h>128) { wallz[i]=0x400|(h-1); k=4; do { *o=t++; *o=a; *o=t++; *o=a; *o=t++; *o=a; *o=t++; *o=a; } while (--k); } else { wallz[i]=0x400|(h*2-1); t+=16; k=2; do { *o=t++; *o=a; *o=t++; *o=a; *o=t++; *o=a; *o=t++; *o=a; } while (--k); *o=0; *o=a; *o=0; *o=a; } } }
/* ---- pages */
void page(void) { off(); sc=9; colours(0,(const u16*)(datafile+PALP_AT),4); backc[0]=backc[1]=*(const u16*)(datafile+PALP_AT); }
void page_show(void) { show(); scene_on(); }
static void tone(u8 ch,u8 n,u8 v) {} static void noise(u8 v) {}
#include "cells.h"
void present(void) { from_[bk]=free_; show(); bk^=1; }
/* drawing has ended: the new picture's lists go to the picture chip while no picture is sent */
static void new_picture(void) { u16 b=room+(bk?ROOM:0),o=room+(bk?0:ROOM),f=from_[bk],n=ROOM-f; LIST* l=&list[bk]; if (sc==9) return;
	stream(SCB3+b+f,l->y+f,n); stream(SCB2+b+f,l->shrink+f,n); stream(SCB4+b+f,l->x+f,n); if (from_[bk^1]<ROOM) same(SCB3+o+from_[bk^1],0,ROOM-from_[bk^1]);
	if (sc==3) { stream(SCB3+WALL+(bk?NC:0),wally,NC); stream(SCB2+WALL+(bk?NC:0),wallz,NC); same(SCB3+WALL+(bk?0:NC),0,NC); }
	if (ba) { put_ent(ba,H/8-1,STAT[sc][bt]); ba=0; } }
static u8 sh; /* the picture shown */
extern volatile u16 left_; /* how many interrupts of the lines are still to come */
void vblank_c(void) { u16 b=begin,l; R8(0x300001)=0; R16(0x3C000C)=4; tick++;
	/* the first interrupt of the lines comes three lines before the first line that needs it (the chip makes a line two lines ahead), the others by themselves */
	if (b) { unsigned long n=(unsigned long)(b+37)*384-226; R16(0x3C0008)=n>>16; R16(0x3C000A)=n; VMODE=0xD0; } else VMODE=0;
	R8(0x320000)=0x80|song<<4|bang; bang=0;
	if (ready&&(u8)(tick-shown_)>=every) { sh=bk; new_picture(); shown_=tick; ready=0; }
	if (!b) return;
	if (sc<3) { vput(SCB4+1,firstx[sh]); lineat=lines[sh]; R8(0x3A001F)=0; vec_line=(unsigned long)raster; l=2*384-1; left_=(H-8-b)/2; } else { COLOUR(4095)=dark_?0:floorcol[0]; lineat=(u16*)floorcol+1; vec_line=(unsigned long)raster_floor; l=8*384-1; left_=dark_?0:14; }
	while ((VMODE>>7)==0x1F0); R16(0x3C0008)=0; R16(0x3C000A)=l; }
void game(void);
int main(void) { every=1; VMODE=0; R16(0x3C000C)=7; R16(0xFF0004)=0x330; /* let the interrupts of the lines through as well */ vec_line=(unsigned long)raster; room=33; from_[0]=from_[1]=ROOM; __asm__ volatile("move.w #0x2000,%%sr":::"cc"); game(); return 0; }
