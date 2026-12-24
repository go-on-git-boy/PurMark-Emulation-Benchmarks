/* main.c : Sega CD Benchmark, the console's own side: it brings the lands and things into the shared memory, shows the pictures that the CD unit makes, moves the small lights, counts the time. The game itself plays on the CD unit's processor (sub.c) */
#ifndef PART
#define PART -1
#endif
#define VERSION 1
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32; typedef long s32;
extern const u8 DATA_[],SUB_[],SUB_end[],Z80_[],Z80_end[]; void fast(void* to,const void* from,int blocks_of_32);
#define DATA DATA_
#include "build/gen.h"
static const u32 EXPECT=0x7B750D5B;
#define PICTURES 150
#define TICKS 4 /* pictures of the television for every new one: 15 a second */
#define SLOT 630
#define SETUP 30
#define VDP (*(volatile u16*)0xC00004)
#define VDPL (*(volatile u32*)0xC00004)
#define PORT (*(volatile u16*)0xC00000)
#define LINE (*(volatile u8*)0xC00008)
#define CD8(a) (*(volatile u8*)(0xA12000+(a)))
#define CD16(a) (*(volatile u16*)(0xA12000+(a)))
#define SHARED 0x600000
#define IMAGE (SHARED+0x30000)
#define PLANE_A 0xC000
#define PLANE_B 0xE000
#define SPRITES 0xFC00
#define SHIFT 0xDC00
#define PIC_BYTES 23040
#define HUD 1456
#define BAR (HUD+16)
#define LIGHT (HUD+24)
#define BACK_A 1872 /* 112 cells, the rest from 2000 on */
volatile u16 tick,cd_on;
void* memset(void* d,int c,unsigned long n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,unsigned long n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }
static void reg(int r,int v) { VDP=0x8000|r<<8|v; }
static volatile u32 go_; /* the last word of an order to copy has to come from the RAM */
#define TO_TILES 0x40000080
#define TO_COLOURS 0xC0000080
static void copy(u32 kind,u16 to,u32 a,u16 n) { while (n) { u32 room=0x20000-(a&0x1FFFF); u16 k=n>room?room:n; u32 w=k>>1,q=a>>1; VDPL=0x93009400|(w&255)<<16|w>>8; VDPL=0x95009600|(q&255)<<16|(q>>8&255); VDP=0x9700|(q>>16&127); go_=kind|(u32)(to&0x3FFF)<<16|to>>14; VDP=go_>>16; VDP=go_; a+=k; to+=k; n-=k; } }
static void at_(u16 to) { VDPL=0x40000000|(u32)(to&0x3FFF)<<16|to>>14; }
/* out of the shared memory every word comes one step late: so begin one further on, and write the first word by hand */
static void from_shared(u16 to,u32 a,u16 n) { copy(TO_TILES,to,a+2,n); at_(to); PORT=*(volatile u16*)a; }
static void wipe(u16 to,u16 n) { at_(to); for (n>>=2;n;--n) *(volatile u32*)0xC00000=0; }
static void frame(void) { u16 t=tick; while (tick==t); } static void until(u16 t) { while ((s16)(tick-t)<0); }
static u32 rs; static u16 rnd(void) { rs=rs*1103515245u+12345u; return rs>>16&0x7FFF; } static u16 below(u16 n) { return rnd()%n; }
/* ---- sound */
static void z80(u16 at,u8 v) { *(volatile u16*)0xA11100=0x100; while (*(volatile u16*)0xA11100&0x100); *(volatile u8*)(0xA00000+at)=v; *(volatile u16*)0xA11100=0; }
static void sound_on(void) { *(volatile u16*)0xA11100=0x100; *(volatile u16*)0xA11200=0x100; while (*(volatile u16*)0xA11100&0x100); volatile u8* o=(u8*)0xA00000; for (const u8* p=Z80_;p<Z80_end;) *o++=*p++; o=(u8*)0xA01F00; *o++=0; *o=0; *(volatile u16*)0xA11200=0; for (int i=0;i<200;++i) __asm__ volatile("nop"); *(volatile u16*)0xA11100=0; *(volatile u16*)0xA11200=0x100; }
static void song(u8 n) { frame(); z80(0x1F00,n); if (cd_on) CD16(0x12)=n; }
/* ---- the CD unit */
static int cd_there(void) { u32 v=*(volatile u32*)0x400100; return v==0x53454741||v==0x45534147; } /* "SEGA": the unit's own memory answers; PicoDrive without system files has it with every two letters turned round */
static void cd_bus(void) { do CD8(1)=CD8(1)&1|2; while (!(CD8(1)&2)); }
static void cd_start(void) { CD16(2)=0xFF00; CD8(1)=3; CD8(1)=2; CD8(1)=0; for (volatile u16 i=0;i<2000;++i); cd_bus(); CD16(2)=0; fast((void*)0x420000,SUB_,(SUB_end-SUB_)>>5); CD16(2)=0x40; fast((void*)0x420000,SOUNDS,SOUNDS_n>>5); CD16(2)=0; CD16(0x10)=0; CD16(0x12)=0; do CD8(1)=1; while (!(CD8(1)&1)); while (CD16(0x20)!=0x1234); cd_on=1; }
#define MINE (CD8(3)&1) /* the shared memory is on this side */
static void give(void) { do CD8(3)=2; while (!(CD8(3)&2)); }
/* ---- letters */
static u16 colour; static void row_of(u16 x,u16 y,const char* t,u16 first) { VDPL=0x40000003|(u32)(PLANE_A+y*256+x*2&0x3FFF)<<16; while (*t) PORT=(first+*t++-32)|colour<<13; }
static void text(u16 x,u16 y,const char* t) { u16 k=y*3>>1; if (y&1) { row_of(x,k,t,224); row_of(x,k+1,t,288); } else row_of(x,k,t,32); } /* a line of text is 12 points high */
static char* num(char* e,u32 v,int point) { *--e=0; int k=0; do { *--e='0'+v%10; v/=10; if (++k==point) *--e='.'; } while (v||k<=point); return e; }
static void right(u16 x,u16 y,u32 v,int point) { char b[12],*p=num(b+12,v,point); text(x-(b+11-p),y,p); }
static void large_(u16 x,u16 y,u16 from,u16 n) { for (;n;--n,++from,x+=2) for (u16 k=0;k<2;++k) { VDPL=0x40000003|(u32)(PLANE_A+(y+k)*256+x*2&0x3FFF)<<16; u16 t=96+from*4+k*2|colour<<13; PORT=t; PORT=t+1; } }
static void dark(void) { reg(1,0x34); }
static void page(void) { frame(); dark(); wipe(PLANE_A,0x4000-4); wipe(0,32); copy(TO_TILES,32*32,(u32)LETTERS,LETTERS_n); copy(TO_TILES,96*32,(u32)LARGE,LARGE_n); copy(TO_TILES,224*32,(u32)HALVES,HALVES_n); copy(TO_COLOURS,0,(u32)PALPAGE,128); }
static void page_on(void) { frame(); reg(1,0x74); }
/* ---- small lights and the line below */
typedef struct { u16 y; u8 size,next; u16 what,x; } Thing; static Thing thing_[64]; static u8 bars[256];
typedef struct { s16 x,y,vx,vy; u16 k; } Light; static Light li[48]; static u16 sc,shown,time_;
static void light(Light* l) { l->k=rnd()&7; switch (sc) { case 0: l->x=below(320)<<4; l->y=(48+below(140))<<4; l->vx=-(s16)(16+below(40)); l->vy=8+below(24); break; case 1: l->x=below(320)<<4; l->y=(80+below(100))<<4; l->vx=(l->x-2560)>>5; l->vy=(l->y-(82<<4))>>5; break; case 2: l->x=below(320)<<4; l->y=(18+below(170))<<4; l->vx=(s16)below(24)-12; l->vy=10+below(24); break; default: l->x=below(320)<<4; l->y=(50+below(136))<<4; l->vx=(s16)below(32)-16; l->vy=-(s16)(6+below(22)); } }
static void lights(void) { Thing* t=thing_+4; for (Light* l=li;l<li+48;++l,++t) { l->x+=l->vx; l->y+=l->vy; if (sc==1) l->vx+=l->vx>>4,l->vy+=l->vy>>4; s16 x=l->x>>4,y=l->y>>4; if (x<-8||x>320||y<17||y>183) { light(l); if (sc==0) { if (l->y&16) l->x=319<<4; else l->y=18<<4; } else if (sc==2) l->y=18<<4; else if (sc==3) l->y=182<<4; x=l->x>>4; y=l->y>>4; } t->y=y+128; t->x=x+128; t->what=0xC000|LIGHT+l->k; t->size=0; } }
static void bar(u16 step) { u16 n=2+step*60/PICTURES; u8* p=bars; for (u16 t=0;t<8;++t) for (u16 y=0;y<8;++y) for (u16 x=0;x<8;x+=2) { u8 v=0; for (u16 k=0;k<2;++k) { u16 X=t*8+x+k; v=v<<4|(y==0||y==7||X==0||X==63?9:X<n?10:11); } *p++=v; } }
static void hud(void) { static const u16 T[4][4]={{193,0x0D00,HUD,12},{193,0x0D00,HUD+8,44},{197,0x0C00,BAR,244},{197,0x0C00,BAR+4,276}}; for (u16 i=0;i<52;++i) { if (i<4) { thing_[i].y=T[i][0]+128; thing_[i].size=T[i][1]>>8; thing_[i].what=0xE000|T[i][2]; thing_[i].x=T[i][3]+128; } thing_[i].next=i==51?0:i+1; } }
/* ---- one picture of the television: from line 208 to line 16 the screen is dark, that is when the picture chip takes new pictures quickly */
static u16 shift_[2]; static u8 half_; static u16 page_; static u32 total,check;
static void picture(u16 want) { /* want: take a new picture if there is one */ lights(); while ((u8)(LINE-208)>=14); reg(1,0x34); copy(TO_TILES,SPRITES,(u32)thing_,52*8);
	if (half_) { from_shared(page_*23040+512+11520,IMAGE+11520,11520); half_=0; give(); shift_[0]=page_?-512:0; page_^=1; ++shown; time_=tick; copy(TO_TILES,SHIFT,(u32)shift_,4); copy(TO_TILES,BAR*32,(u32)bars,256); }
	else if (want&&MINE) { from_shared(page_*23040+512,IMAGE,11520); half_=1; }
	for (;;) { u8 l=LINE; if (l>=16&&l<200) break; } reg(1,0x74); }
static u16 fps[4],low[4];
static void scene(u16 n) { u16 start=tick; frame(); dark(); sc=n; rs=n*331+7; wipe(PLANE_A,0x4000-4); wipe(0,512); static const u32 S[4][7]={
#define LINE_(k) {(u32)LAND##k##_S,LAND##k##_S_n,(u32)LAND##k##_M,(u32)SHEET##k,(u32)BACK##k##_T,BACK##k##_T_n,(u32)BACK##k##_M}
	LINE_(0),LINE_(1),LINE_(2),LINE_(3)}; static const u8* const P[4]={PAL0,PAL1,PAL2,PAL3}; const u32* s=S[n]; copy(TO_COLOURS,0,(u32)P[n],128);
	while (!MINE); fast((void*)SHARED,(void*)s[0],s[1]>>5); fast((void*)(SHARED+0x20000),(void*)s[2],1024); fast((void*)(SHARED+0x18000),(void*)s[3],1024); { volatile u16* o=(u16*)(SHARED+0x28000); for (u16 i=0;i<256;++i) *o++=0x300+i; }
	CD16(0x10)=(tick&0x7F)<<8|0x80|(n==0||PART>=0?0x40:0)|n; give();
	{ u16 k=s[5]; if (k>3584) { copy(TO_TILES,BACK_A*32,s[4],3584); copy(TO_TILES,2000*32,s[4]+3584,k-3584); } else copy(TO_TILES,BACK_A*32,s[4],k); const u16* m=(const u16*)s[6]; for (u16 y=2;y<10;++y) { at_(PLANE_B+y*256); const u16* r=m+(y<4?0:y-4)*32; for (u16 x=0;x<128;++x) { u16 v=r[x&31]; PORT=0x2000|(v<112?BACK_A+v:2000-112+v); } } }
	for (u16 p=0;p<2;++p) for (u16 y=0;y<18;++y) { at_(PLANE_A+(y+6)*256+p*128); for (u16 x=0;x<40;++x) PORT=0x8000|16+p*720+x*18+y; /* in front of plane B, whose lower rows hold pictures instead of a map */ }
	copy(TO_TILES,HUD*32,(u32)NAMES+n*512,512); copy(TO_TILES,LIGHT*32,(u32)LIGHTS,256); hud(); for (u16 i=0;i<48;++i) light(&li[i]); shift_[0]=shift_[1]=0; copy(TO_TILES,SHIFT,(u32)shift_,4); half_=0; page_=0; bar(0);
	while (!MINE); from_shared(512,IMAGE,PIC_BYTES); copy(TO_TILES,BAR*32,(u32)bars,256); lights(); copy(TO_TILES,SPRITES,(u32)thing_,52*8); page_=1; give();
	if (PART<0) until(start+SETUP); else frame(); u16 from=tick,last=from,worst=999,then_=0; shown=0; time_=from; u16 begin=tick;
	while (shown<PICTURES) { u16 k=shown; if (!half_&&k) bar(k); picture((s16)(tick-begin-(u16)(k*TICKS+TICKS-2))>=0); if (!half_&&shown!=k) { if (n==0||n==1) shift_[1]-=n==0?1:0; if (shown%15==0) { u16 t=time_-last,f=900u/t; if (f<worst) worst=f; last=time_; } } }
	u16 t=time_-from; fps[n]=(PICTURES*600u+(t>>1))/t; low[n]=worst; until(from+PICTURES*TICKS+1); dark(); while (!MINE);
#ifdef DUMP
	fast((void*)0xFF4000,(void*)IMAGE,720);
#endif
	check=(u32)CD16(0x22)<<16|CD16(0x24); if (PART<0) { until(start+SLOT); total+=(u16)(tick-start); } }
static void title(void) { colour=1; large_(13,2,0,7); large_(11,5,7,9); colour=0; text(5,6,"FOUR SCENES OF 10 SECONDS."); text(5,7,"IT PLAYS BY ITSELF, NOTHING TO"); text(5,8,"PRESS."); colour=2; text(5,10,"TAKE THE TIME WITH A WATCH FROM"); text(5,11,"THE FIRST SCENE TO THE RESULTS."); colour=3; text(5,16,"VERSION"); right(14,16,VERSION,0); }
#define SECOND 599 /* pictures in ten seconds: the console makes 59.92 a second */
static void result(void) { page(); colour=1; text(3,1,"SEGA CD BENCHMARK"); colour=3; text(3,3,"SCENE        CONSOLE FPS   LOWEST"); colour=0; for (u16 i=0;i<4;++i) { static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"}; text(3,4+i,NAME[i]); right(27,4+i,fps[i],1); right(36,4+i,low[i],0); }
	text(3,9,"AT FULL SPEED:"); colour=1; right(22,9,total*100/SECOND,1); colour=0; text(23,9,"SECONDS."); text(3,10,"YOUR SPEED IN PER CENT ="); colour=1; { char b[12]; char* p=num(b+12,total*1000/SECOND,0); text(3,11,p); text(3+(b+11-p)+1,11,"/ SECONDS BY WATCH"); }
	colour=0; text(3,13,"FULL IS 15 CONSOLE FPS EVERYWHERE.");
	colour=3; text(3,15,"SAME RUN CHECK"); { char h[9]; for (int i=0;i<8;++i) { int q=check>>(28-i*4)&15; h[i]=q<10?'0'+q:'A'+q-10; } h[8]=0; colour=0; text(18,15,h); } colour=check==EXPECT?3:1; text(3,16,check==EXPECT?"AS IT SHOULD BE":"NOT AS IT SHOULD BE"); 
#ifdef TIME
	colour=2; for (int i=0;i<4;++i) right(9+i*8,0,CD16(0x28+i*2)*3072UL/100,0);
#endif
	colour=2; text(3,17,"FINISHED. THIS PAGE STAYS."); page_on(); }
int main(void) { static const u8 R[19]={4,0x34,0x30,0,7,0x7E,0,0,0,0,255,0,0x81,0x37,0,2,3,0,0}; for (int i=0;i<19;++i) reg(i,R[i]); wipe(0,65532); VDPL=0xC0000000; for (int i=0;i<64;++i) PORT=0; sound_on(); __asm__ volatile("move.w #0x2000,%sr");
	if (!cd_there()) { page(); colour=1; text(3,4,"SEGA CD BENCHMARK"); colour=0; text(3,7,"NO SEGA CD UNIT IS HERE."); text(3,9,"START THE FILE THAT ENDS IN .CUE"); text(3,10,"AND KEEP ITS THREE FILES TOGETHER."); page_on(); for (;;) frame(); }
	if (PART>=0) { cd_start(); song(2); total=0; scene(PART); result(); for (;;) frame(); }
	page(); title(); page_on(); cd_start(); until(240);
	song(2); check=total=0; for (u16 k=0;k<4;++k) scene(k); song(0); result(); for (;;) frame(); }
