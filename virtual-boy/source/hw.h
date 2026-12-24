/* hw.h : the console's own part. start.s has the beginning. The game is 256 points wide in the middle of 384; what repeats every 256 points goes on at the sides */
#define V16(a) (*(volatile u16*)(a))
#define CHR 0x78000
#define MAPS 0x20000	/* 0 and 1: the scene and its other colours; 2: the second maze; 3: the line at the bottom and the pages; 4: the sides */
#define PARAM 0x34000
#define WORLD 0x3D800
#define OBJ 0x3E000
#define REG(n) V16(0x5F800+(n))
#define SND(n) (*(volatile u8*)(0x01000000+(n)))
#define CX 64
extern const u8 datafile[];
volatile u16 tick,shown_; volatile u8 ready; u8 every,song,bang,first_; static u16 line[2][H+1]; static u16 *lp; static u8 bk,sc,nt; static u16 ns; static u16 oam[2][1024*4]; static u16 cnt[2]; static u8 mapof[2]; static u16 fgat; static s8 depth[H];
static void copy16(u32 to,const void* from,u32 n) { volatile u16* o=(volatile u16*)to; const u16* p=from; for (;n>1;n-=2) *o++=*p++; }
#define load_(b,a,n,to) copy16(to,datafile+(a),n)
#define load(...) load_(__VA_ARGS__)
/* a map of 32 squares a line goes twice into one of 64 */
static void lmap(u32 at,u32 n,u32 to) { const u16* p=(const u16*)(datafile+at); u32 i; for (i=0;i<n/2;i++) { u32 a=to+((i>>5)<<7)+((i&31)<<1); V16(a)=V16(a+64)=*p++; } }
#define lm_(b,a,n,to) lmap(a,n,to)
#define loadmap(...) lm_(__VA_ARGS__)
static void pal_(u32 at,u32 n,u32 to) { const u16* p=(const u16*)(datafile+at); for (;n;n-=2) { REG(to)=*p&0xFC; to+=2; p++; } }
#define pl_(b,a,n,to) pal_(a,n,to); if ((to)==0x60) REG(0x70)=*(const u16*)(datafile+(a))>>8
#define pal(...) pl_(__VA_ARGS__)
void put_ent(u8 x,u8 y,u16 e) { V16(MAPS+3*8192+((u32)y<<7)+(x<<1))=e; }
void put(u8 x,u8 y,u8 t) { put_ent(x,y,t); }
void obj_begin(void) { ns=0; lp=line[bk]; }
static void fill_(u8 a,u8 b,u8 x) { u16* p=line[bk]+a; do *p++=x; while (++a!=b); lp=p; }
static void one(s16 x,s16 y,u16 c,s16 d) { u16* o; if (ns>=1000) return; o=oam[bk]+ns*4; o[0]=x; o[1]=0xC000|(d&0x3FFF); o[2]=y; o[3]=c; ns++; }
static void cell(s16 x,s16 y,u8 t,u8 a,u8 f) { u16 c=(t+fgat)|a<<14|(f?0x2000:0); s16 d=depth[y<0?0:y>H-9?H-9:y]; x+=CX; one(x,y,c,d); if (sc==0||sc==2) { if (x<128) one(x+256,y,c,d); else if (x>=256) one(x-256,y,c,d); } }
static void show(void) { ready=1; while (ready); }
static void world(u8 n,u16 h,s16 gx,s16 gy,s16 mx,s16 my,u16 w,u16 hh,u16 par,s16 gp) { u32 a=WORLD+n*32; V16(a)=h; V16(a+2)=gx; V16(a+4)=gp; V16(a+6)=gy; V16(a+8)=mx; V16(a+10)=0; V16(a+12)=my; V16(a+14)=w-1; V16(a+16)=hh-1; V16(a+18)=par; V16(a+20)=0; }
static void off(void) { nt=0; REG(0x42)=0; every=1; obj_begin(); cnt[bk]=0; mapof[bk]=9; show(); world(31,0x40,0,0,0,0,1,1,0,0); }
void scene_load(u8 n) { u32 i; s16 y; off(); sc=n; for (i=MAPS;i<MAPS+5*8192;i+=2) V16(i)=0;
	for (y=0;y<H;y++) depth[y]=n==0?(y<LAND?-6:(y-LAND)/10-5):n==1?(y<LAND?-6:(y-LAND)/9-5):n==2?(y<BAND1?-6:y<BAND2?-3:y<BAND3?0:(y-BAND3)/8):0;
#define FGAT_(b,a,n) fgat=(n)/16
#define FGAT(...) FGAT_(__VA_ARGS__)
#define SCENE(n) FGAT(BG##n); load(BG##n,CHR); load(FG##n,CHR+fgat*16); pal(PALB##n,0x60); pal(PALF##n,0x68);
	if (n==0) { SCENE(0) loadmap(MAPA0,MAPS); loadmap(MAPA0,MAPS+8192); loadmap(MAPB0,MAPS+8192+LAND/8*128); } else if (n==1) { SCENE(1) loadmap(MAPA1,MAPS); loadmap(MAPA1,MAPS+8192); loadmap(MAPB1,MAPS+8192+LAND/8*128); for (y=0;y<H/8;y++) for (i=0;i<16;i++) { V16(MAPS+4*8192+y*128+i*2)=V16(MAPS+(y<LAND/8+4?y:LAND/8+4)*128); V16(MAPS+4*8192+y*128+(i+16)*2)=V16(MAPS+8192+(y<LAND/8+4?y:LAND/8+4)*128); } } else if (n==2) { SCENE(2) loadmap(MAPA2,MAPS); } else { SCENE(3) } }
void scene_on(void) { REG(0x42)=2; }
void page(void) { off(); sc=9; for (u32 i=MAPS+3*8192;i<MAPS+4*8192;i+=2) V16(i)=0; load(PAGE,CHR); REG(0x60)=0xE4; REG(0x70)=0; }
void page_show(void) { mapof[bk]=8; show(); scene_on(); }
static void wall_row(u8 r,const u8* t) { volatile u16* o=(volatile u16*)(MAPS+(nt?0:2*8192)+((u32)r<<7)); u8 i; for (i=0;i<NC;i++) *o++=walle[t[i]]; }
static void tone(u8 ch,u8 n,u8 v); static void noise(u8 v);
#include "cells.h"
void present(void) { cnt[bk]=ns; mapof[bk]=sc; if (sc==3) { nt^=1; mapof[bk]=nt?4:3; } show(); }
static void tone(u8 ch,u8 n,u8 v) { u32 a=0x400+ch*0x40; u16 p=period[n]; if (!n) v=0; SND(a+4)=v|v<<4; SND(a+8)=p; SND(a+12)=p>>8; }
static void noise(u8 v) { SND(0x544)=v>15?0xFF:v|v<<4; }
/* drawing has ended: the new picture's lists go into the picture chip's memory */
static void new_picture(void) { u8 m=mapof[bk]; u16 n=cnt[bk],y,w=31; u16* l=line[bk]; volatile u16* o=(volatile u16*)PARAM; static u8 fx;
	if (m<3) { for (y=0;y<H-8;y++) { s16 x=l[y],d=depth[y]; *o++=(u16)(x-d); *o++=(u16)(x+d); } 
		if (m==1) { for (y=0;y<H-8;y++) { u16 b=l[y]>>2&128; *o++=b; *o++=b; } world(w--,0xD000|4,0,LAND,0,LAND,CX,H-8-LAND,(PARAM-0x20000+(H-8+LAND)*4)>>1,0); world(w--,0xD000|4,CX+256,LAND,0,LAND,CX,H-8-LAND,(PARAM-0x20000+(H-8+LAND)*4)>>1,0); world(w--,0xD400,0,0,(s16)-CX,0,384,LAND,(PARAM-0x20000)>>1,0); world(w--,0xD400,CX,LAND,0,LAND,256,H-8-LAND,(PARAM-0x20000+LAND*4)>>1,0); }
		else world(w--,0xD400,0,0,(s16)-CX,0,384,H-8,(PARAM-0x20000)>>1,0); }
	else if (m<5) world(w--,0xC000|(m==4?0:2),CX,0,0,0,256,H-8,0,0);
	if (n) { copy16(OBJ+8,oam[bk],n*8); REG(0x4E)=n; REG(0x4C)=0; REG(0x4A)=0; REG(0x48)=0; world(w--,0xF000,0,0,0,0,384,224,0,0); }
	if (ba) { put_ent(ba,H/8-1,STAT[sc][bt]); ba=0; }
	if (m==8) world(w--,0xC003,CX,0,0,0,256,H,0,0); else if (m<5) world(w--,0xC003,CX,H-8,0,H-8,256,8,0,0);
	world(w,0x40,0,0,0,0,1,1,0,0); }
void vip(void) { u16 p=REG(0); REG(4)=p; if (p&8) { tick++; music(); if (!(REG(0x42)&2)&&ready) goto now_; }
	if (p&0x4000) { now_: if (ready&&(u8)(tick-shown_)>=every) { new_picture(); bk^=1; shown_=tick; ready=0; } } }
void game(void);
int main(void) { u32 i; *(volatile u8*)0x02000024=1; while (!(REG(0x20)&0x40)&&0); REG(0x42)=1; REG(2)=0; REG(4)=0xFFFF; REG(0x22)=0x0302; REG(0x24)=36; REG(0x26)=72; REG(0x28)=30; REG(0x2A)=0; REG(0x2E)=0; REG(0x70)=0;
	for (i=0;i<256;i++) V16(0x3DC00+i*2)=V16(0x3DE00+i*2)=i<20?0xFE:0xFE -(i-20)/2; /* how long each column shines */
	SND(0x580)=1; for (i=0;i<32;i++) { SND(i*4)=i<16?48:16; SND(0x80+i*4)=i<8?48:16; SND(0x100+i*4)=i<16?i*4:124-i*4; } 
	for (i=0;i<4;i++) { u32 a=0x400+i*0x40; SND(a+4)=0; SND(a+0x10)=0xF0; SND(a+0x14)=0; SND(a+0x18)=i; SND(a)=0x80; } SND(0x544)=0; SND(0x548)=0x80; SND(0x54C)=7; SND(0x550)=0xF0; SND(0x554)=0; SND(0x540)=0x80;
	REG(2)=0x4008; __asm__ volatile("ldsr r0,psw":::"memory"); __asm__ volatile("cli"); game(); return 0; }
