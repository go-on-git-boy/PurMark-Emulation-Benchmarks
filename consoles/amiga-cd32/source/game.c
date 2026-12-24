/* Amiga CD32 Benchmark: four scenes that always play the same, for the Amiga CD32 with 2 MB (and the Amiga 1200). It uses the hardware only, never the system's ROM */
#ifndef PART
#define PART -1
#endif
#define VERSION 1
#define EXPECT 0x695BDDA0u
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned int u32; typedef int s32;
#include "assets.h"
#include "disc.h"
#include "cd.h"
static const u16 STEPS[4]={62,125,166,71}; static const u8 TICKS[4]={8,4,3,7},GROUP[4]={12,12,17,7}; /* pictures of the TV (50 a second) that each step may take; the slowest second, for the first scene two seconds, is on the last page too */
#define SLOT 550
#define SETUP 50
#define W(o) (*(volatile u16*)(0xDFF000+(o)))
#define L(o) (*(volatile u32*)(0xDFF000+(o)))
u8 misc[1024] __attribute__((aligned(1024),section(".first")));
static inline void copy(void* d,const void* s,u32 n) { u32 *a=d; const u32* b=s; while (n--) *a++=*b++; }
static inline void fill(void* d,u32 v,u32 n) { u32* a=d; for (;n>=4;n-=4) { *a++=v; *a++=v; *a++=v; *a++=v; } while (n--) *a++=v; }
#define sn(a) ((s32)SINE[(a)&1023])
#define cs(a) ((s32)SINE[((a)+256)&1023])
static u32 rs; static u32 rnd(void) { rs=rs*1664525+1013904223; return rs>>16&0x7FFF; }
static volatile u32 tick; static u32 now(void) { return tick; }
static u32 akiko;

/* ---- picture: two buffers of 512 by 240 with 8 planes, line by line; 320 of it are seen, from 128 on. In the crowd two layers of 4 planes */
#define PLANE 64
#define LINE 512
static u8 screens[2][LINE*241] __attribute__((aligned(8))); static u32 back; /* the buffer that isn't shown */
#define BACK screens[back]
static u16 copper[96],*cop_planes,*cop_sprites,*cop_scroll; static volatile u32 flip_wanted; static u32 plane_at[8],sprite_at[8],scroll_to; static u32 layers_two;
static void cop_ptr(u16* c,u32 v) { c[1]=v>>16; c[3]=v; }
/* the picture's list for the copper. It waits for line 16 first: until then the interrupt may change it */
static void copper_make(u32 two) { u16* c=copper; u32 i; layers_two=two;
#define MOVE(r,v) (*c++=(r),*c++=(v))
	*c++=0x1001; *c++=0xFFFE; MOVE(0x1FC,two?0xD:0xF); MOVE(0x100,two?0x0611:0x0211); cop_scroll=c; MOVE(0x102,0); MOVE(0x104,0x24); MOVE(0x106,two?0x1000:0); MOVE(0x10C,0x00FF); MOVE(0x8E,0x3481); MOVE(0x90,0x24C1); MOVE(0x92,two?0x28:0x38); MOVE(0x94,two?0xC8:0xB8); MOVE(0x108,two?256-44:LINE-40); MOVE(0x10A,two?448-44:LINE-40);
	cop_planes=c; for (i=0;i<8;++i) { MOVE(0xE0+i*4,0); MOVE(0xE2+i*4,0); } cop_sprites=c; for (i=0;i<8;++i) { MOVE(0x120+i*4,0); MOVE(0x122+i*4,0); } *c++=0xFFFF; *c++=0xFFFE; L(0x80)=(u32)copper; }
static void patch(void) { u32 i; for (i=0;i<8;++i) { cop_ptr(cop_planes+i*4,plane_at[i]); cop_ptr(cop_sprites+i*4,sprite_at[i]); } cop_scroll[1]=scroll_to; }
static void show_buffer(u32 b) { u32 i; for (i=0;i<8;++i) plane_at[i]=(u32)screens[b]+16+i*PLANE; }
static void colours(const u8* p) { u32 i; for (i=0;i<256;++i,p+=3) { W(0x106)=(i>>5)<<13; W(0x180+(i&31)*2)=(p[0]>>4)<<8|(p[1]&0xF0)|p[2]>>4; W(0x106)=(i>>5)<<13|0x200; W(0x180+(i&31)*2)=(p[0]&15)<<8|(p[1]&15)<<4|(p[2]&15); } W(0x106)=0; }

/* ---- blitter */
static inline void blit_wait(void) { (void)*(volatile u8*)0xDFF002; while (W(2)&0x4000); }
static s32 clip_top,clip_low;
/* a thing of w words and h lines at x,y through its shape */
static void blit(s32 x,s32 y,u32 w,s32 h,const u8* d,const u8* m,u32 n) { u32 to,row=w*2*n,line=PLANE*n; if (x<=-(s32)(w<<4)||x>=320) return; if (y<clip_top) { s32 k=clip_top-y; d+=k*row; m+=k*row; h-=k; y=clip_top; } if (y+h>clip_low) h=clip_low-y; if (h<=0) return; x+=128; to=(u32)BACK+y*line+(x>>4<<1);
	blit_wait(); W(0x40)=(x&15)<<12|0x0FCA; W(0x42)=(x&15)<<12; L(0x44)=0xFFFF0000; W(0x64)=W(0x62)=-2; W(0x60)=W(0x66)=PLANE-2-w*2; L(0x50)=(u32)m; L(0x4C)=(u32)d; L(0x48)=to; L(0x54)=to; W(0x58)=(h*n)<<6|(w+1); }
/* lines of a wide picture from its point x on, as far as the screen is wide */
static void strip(const u8* from,u32 x,u32 row,u32 y,u32 lines) { u32 to=(u32)BACK+y*LINE+14+(x&15?0:2); blit_wait(); W(0x40)=(-x&15)<<12|0x09F0; W(0x42)=0; L(0x44)=0xFFFFFFFF; W(0x64)=row-44; W(0x66)=PLANE-44; L(0x50)=(u32)from+(x>>4<<1); L(0x54)=to; W(0x58)=((lines*8)&1023)<<6|22; }
static void wipe(u32 lines) { blit_wait(); W(0x40)=0x0100; W(0x42)=0; W(0x66)=PLANE-44; L(0x54)=(u32)BACK+14; W(0x58)=((lines*4)&1023)<<6|22; }
static const u8 LARGE[8]={80,60,45,34,25,19,14,10};
static u32 size_of(u32 h) { u32 s=0; while (s<7&&LARGE[s]*8u>h*9) ++s; return s; }
/* a thing in one of its 8 sizes, standing on y in the middle of x */
static void thing(s32 x,s32 y,u32 s,const u8* d,const u8* m) { u32 n=LARGE[s],w=(n+15)>>4; blit(x-w*8,y-n,w,n,d+PLACE[s]*2,m+PLACE[s]*2,8); }

/* ---- sprites: 0 the scene's name, 1 how far it is, 2 and 3 together the crystals */
static u32 names[4][(18*16)/4] __attribute__((aligned(8))),bar[(18*16)/4] __attribute__((aligned(8))),none[8] __attribute__((aligned(8))),gems[2][2][(7*25*16)/4] __attribute__((aligned(8)));
static void place(u32* p,s32 x,s32 y,u32 h,u32 together) { u32 a,b; x+=0x81; y+=0x34; h+=y; a=(y&255)<<8|(x>>1&255); b=(h&255)<<8|together<<7|(y>>8&1)<<2|(h>>8&1)<<1|(x&1); p[0]=a<<16; p[1]=0; p[2]=b<<16; p[3]=0; }
static void hud_make(void) { u32 i; for (i=0;i<4;++i) { copy(names[i]+4,NAMES+i*256,64); place(names[i],8,218,16,0); } place(bar,248,218,16,0); }
static void hud_from(u32 n) { u32 y; for (y=2;y<8;++y) sprite_at[y]=(u32)none; sprite_at[0]=(u32)names[n]; sprite_at[1]=(u32)bar; for (y=0;y<16;++y) { u32* p=bar+4+y*4; p[0]=p[1]=0; p[2]=p[3]=y>2&&y<13?0xFFFFFFFF:0; } }

#ifdef TIME /* how long the parts of a step take, in lines of the picture */
static u32 spent[8],most[8],mark,first_mark; static u32 beam(void) { u32 a,t; do { t=now(); a=L(4)>>8&0x1FF; } while (t!=now()||a<2); return t*313+a; }
static void time_at(u32 k) { u32 b=beam(),d; if (!k) { mark=first_mark=b; return; } d=b-(k==7?first_mark:mark); spent[k]+=d; if (d>most[k]) most[k]=d; mark=b; }
#else
#define time_at(k)
#endif
/* ---- the players */
#define MAX 160
static s32 ax[MAX],ay[MAX],az[MAX],vx[MAX],vy[MAX],vz[MAX]; static u32 kind[MAX],timer[MAX],hit[MAX],nact; static s32 px,pz,yaw; static u32 step,turn;
static s32 depth_of[MAX]; static u32 order[MAX];
static void sort(u32 n) { static const u8 GAP[4]={23,10,4,1}; u32 g,i,j; for (g=0;g<4;++g) { u32 h=GAP[g]; for (i=h;i<n;++i) { u32 o=order[i]; s32 k=depth_of[o]; for (j=i;j>=h&&depth_of[order[j-h]]>k;j-=h) order[j]=order[j-h]; order[j]=o; } } }

/* ---- sound: a tune and drums on the four channels, for the race a tune from the disc */
static volatile u32 fx,music; static u32 beat,set_on; static const s8 silence[8] __attribute__((aligned(8)));
static u32 on_next,quiet_next;
static void voice(u32 c,const s8* s,u32 n,u32 period,u32 loud) { u32 o=0xA0+c*16; W(0x96)=1<<c; L(o)=(u32)s; W(o+4)=n/2; W(o+6)=period; W(o+8)=loud; on_next|=1<<c; }
static void sound(void) { u32 s=beat/7&31,t=beat%7,i; on_next=0;
	for (i=0;i<4;++i) if (quiet_next>>i&1) { L(0xA0+i*16)=(u32)silence; W(0xA4+i*16)=2; } quiet_next=0;
	if (fx) { if (fx>1) voice(3,S_BOOM,S_BOOM_n,200+(fx&3)*40,fx>8?64:44); fx=0; beat|=0; }
	else if (music&&!t) { if (!(s&3)) voice(3,S_KICK,S_KICK_n,214,64); else if ((s&3)==2) voice(3,S_SNARE,S_SNARE_n,214,50); else voice(3,S_HAT,S_HAT_n,190,30); }
	if (music==1&&!t) { voice(0,S_LEAD,S_LEAD_n,TUNE[s],46); voice(1,S_BASS,S_BASS_n,s&1?BASS[s>>2]/2:BASS[s>>2],60); if (!(s&7)) { const s8* p=s?S_MAJOR:S_MINOR; voice(2,p,S_MINOR_n,PADS[s>>3],24); quiet_next&=~4; } }
	if (on_next) { u32 v=W(6)>>8,k=0; while (k<9) { u32 q=W(6)>>8; if (q!=v) { v=q; ++k; } } W(0x96)=0x8200|on_next; quiet_next=on_next&~4; } if (music) ++beat; }
static void sound_off(void) { u32 i; music=0; fx=0; W(0x96)=15; for (i=0;i<4;++i) { W(0xA8+i*16)=0; W(0xAA+i*16)=0; } }

void picture_begins(void) { if (flip_wanted) { patch(); flip_wanted=0; } ++tick; sound(); }
extern void irq_picture(void),irq_other(void),fault(void);
static void irq_on(void) { u32 i; volatile u32* v=(volatile u32*)0; for (i=2;i<256;++i) v[i]=(u32)irq_other; v[27]=(u32)irq_picture; for (i=2;i<16;++i) v[i]=(u32)fault; W(0x9C)=0x7FFF; W(0x9A)=0xC020; asm volatile("move.w #0x2000,%sr"); }
static void irq_hold(u32 h) { W(0x9A)=h?0x4000:0xC000; }

static void hud(u32 n) { u32 i,y,k,g=0,a=0,b=0; for (i=0;i<10;++i) if (step*TICKS[n]>=i*50) g=i+1; for (i=0;i<g;++i) { u32 at=2+i*6; for (k=0;k<5;++k,++at) if (at<32) a|=0x80000000u>>at; else b|=0x80000000u>>(at-32); } for (y=4;y<12;++y) { bar[4+y*4]=a; bar[5+y*4]=b; } }
/* memory that each scene uses in its own way */
static union { u8 bytes[320*208]; u8 garden[496*448]; u8 sky[128*8*112]; } M __attribute__((aligned(8)));
extern void planes_akiko(const void*,void*,u32),copy_lines(const void*,void*,u32),land_column(u32,u32,void*,s32),wall_column(void*,const u8*,const u16*,s32,u32,u32),wall_double(void*,const u8*,const u16*,s32,u32,u32);
/* the same for an Amiga without Akiko: 32 bytes in, 8 planes out */
static void planes_by_hand(const u32* s,u8* to,u32 rows) { u32 g,i,t; for (;rows;--rows,to+=LINE-40) for (g=0;g<10;++g,to+=4,s+=8) { u32 a=s[0],b=s[2],c=s[4],d=s[6],e=s[1],f=s[3],h=s[5],k=s[7];
#define SWAP(a,b,n,m) (t=((a)^(b)>>(n))&(m),(a)^=t,(b)^=t<<(n))
#define TURN(a,b,c,d) SWAP(a,c,16,0xFFFF); SWAP(b,d,16,0xFFFF); SWAP(a,b,8,0xFF00FF); SWAP(c,d,8,0xFF00FF)
		TURN(a,b,c,d); TURN(e,f,h,k); SWAP(a,e,4,0x0F0F0F0F); SWAP(b,f,4,0x0F0F0F0F); SWAP(c,h,4,0x0F0F0F0F); SWAP(d,k,4,0x0F0F0F0F); SWAP(a,c,2,0x33333333); SWAP(b,d,2,0x33333333); SWAP(e,h,2,0x33333333); SWAP(f,k,2,0x33333333); SWAP(a,b,1,0x55555555); SWAP(c,d,1,0x55555555); SWAP(e,f,1,0x55555555); SWAP(h,k,1,0x55555555);
#define OUT(p,v) (*(u32*)(to+(p)*PLANE)=(v))
		OUT(7,a); OUT(6,b); OUT(5,c); OUT(4,d); OUT(3,e); OUT(2,f); OUT(1,h); OUT(0,k); } }
static void to_planes(u32 rows,u32 y) { u8* d=BACK+y*LINE+16; blit_wait(); if (akiko) planes_akiko(M.bytes,d,rows); else planes_by_hand((const u32*)M.bytes,d,rows); }

/* FLIGHT: over mountains and lakes, drawn by the processor from a map of heights */
#define HORIZON 84
#define VIEW 208
static s32 cam;
static s32 ground(s32 x,s32 y) { return (LAND+32768)[(s16)((y>>8&255)<<8|(x>>8&255))]>>8; }
static void flight_in(void) { u32 i; colours(FLIGHT_P); copper_make(0); clip_top=0; clip_low=VIEW; px=40<<8; pz=200<<8; yaw=0; cam=150;
	nact=40; for (i=0;i<nact;++i) { ax[i]=(s32)(rnd()%2400)-1200; ay[i]=(s32)(rnd()%500)-300; az[i]=120+rnd()%1400; vx[i]=(s32)(rnd()%9)-4; vy[i]=(s32)(rnd()%5)-2; vz[i]=(s32)(rnd()%13)-6; timer[i]=rnd(); hit[i]=0; } }
static void flight(void) { u32 i,k; s32 d,r; for (r=0;r<4;++r) { yaw+=sn((step*4+r)*4)>>6; px+=sn(yaw)*3/2; pz-=cs(yaw)*3/2; } d=ground(px,pz); for (k=1;k<5;++k) { r=ground(px+sn(yaw)*8*k,pz-cs(yaw)*8*k); if (r>d) d=r; } d+=60; cam+=(d-cam)/4;
	for (i=0;i<nact;++i) { timer[i]+=14; ax[i]+=vx[i]*4+(sn(timer[i])>>5); ay[i]+=vy[i]*2; az[i]+=vz[i]*2; d=az[i]+100; if (ax[i]>d) vx[i]=-1-(rnd()&3); if (ax[i]<-d) vx[i]=1+(rnd()&3); if (ay[i]>d>>3) vy[i]=-1-(rnd()&1); if (ay[i]<-(d>>1)) vy[i]=1+(rnd()&1); if (az[i]<130) vz[i]=2+(rnd()&3); if (az[i]>1500) vz[i]=-3-(rnd()&3);
		for (k=i+1;k<nact;++k) { d=az[i]-az[k]; if (d>60||d<-60) continue; d=ax[i]-ax[k]; if (d>70||d<-70) continue; d=ay[i]-ay[k]; if (d>50||d<-50||hit[i]||hit[k]) continue; d=vx[i]; vx[i]=vx[k]; vx[k]=d; d=vy[i]; vy[i]=vy[k]; vy[k]=d; hit[i]=hit[k]=10; fx=12; } if (hit[i]) --hit[i]; } }
static void landscape(void) { s32 c,S=sn(yaw),C=cs(yaw); u32 y,x0=(yaw>>1&511)&~3,n=512-x0; u8* p=M.bytes;
	for (y=0;y<112;++y,p+=320) { const u8* k=SKY_F+y*512; if (n>=320) copy_lines(k+x0,p,10); else { copy(p,k+x0,n>>2); copy(p+n,k,(320-n)>>2); } }
	for (c=0;c<160;++c) { s32 q=c*2-159,dx=S+C*q/160,dy=-C+S*q/160; land_column((u32)(pz+dy*2)<<16|((px+dx*2)&0xFFFF),((u32)dy<<16)+(u32)dx,M.bytes+VIEW*320+c*2,cam); } }
static void flight_out(void) { u32 i,n; landscape(); time_at(2); to_planes(VIEW,0); time_at(3); for (i=0;i<nact;++i) { depth_of[i]=az[i]; order[i]=i; } sort(nact); hud(0);
	for (n=0;n<nact;++n) { s32 z,x,y,h; u32 b,s; i=order[n]; z=az[i]; h=(s32)10250/z; x=160+ax[i]*138/z; y=HORIZON+ay[i]*138/z; b=vx[i]>1?2:vx[i]<-1?0:1; thing(x,y+(h>>1),size_of(h),SHIP+(b*4+(hit[i]&2?3:i&3))*ALL,SHIP_M+b*ALL); } }

/* RACE: a road that bends, line after line copied by the blitter */
#define ROADTOP 128
#define CARS 18
#define TREES 40
static s32 pos,bend; static s16 off[112]; static u8 zl[112],ytab[256];
static void race_in(void) { u32 i,y; colours(RACE_P); copper_make(0); clip_top=0; clip_low=240; for (y=0;y<128*8;++y) { copy(M.sky+y*112,SKY_R+y*64,16); copy(M.sky+y*112+64,SKY_R+y*64,12); }
	for (i=0;i<112;++i) zl[i]=3584/(i+4)>255?255:3584/(i+4); for (i=0;i<256;++i) { s32 y=i<4?111:1792/(s32)i-3; ytab[i]=y>111?111:y<0?0:y; }
	pos=0; bend=0; nact=CARS+TREES; for (i=0;i<nact;++i) { if (i<CARS) { kind[i]=0; ax[i]=(s32)(rnd()&63)-32; az[i]=i*28; vz[i]=5+(rnd()&3); } else { kind[i]=1; ax[i]=(i&1?1:-1)*(s32)(76+(rnd()&63)); az[i]=(i-CARS)*512/TREES; vz[i]=0; } vx[i]=0; hit[i]=0; timer[i]=rnd(); } }
static void race(void) { u32 i,k; s32 d; pos+=12; bend=(sn(pos>>1)+(sn(pos)>>1))>>2; for (i=0;i<CARS;++i) { az[i]=(az[i]+vz[i])&511; for (k=0;k<CARS;++k) if (k!=i) { d=(az[k]-az[i])&511; if (d<24) { d=ax[k]-ax[i]; if (d>-26&&d<26) { ax[i]+=d>0?-3:3; if (!hit[i]) { hit[i]=20; fx=7; } } } } if (ax[i]>46) ax[i]=46; if (ax[i]<-46) ax[i]=-46; if (hit[i]) --hit[i]; } }
static void race_out(void) { u32 i,n; s32 h=0,o=0; u32 far_x=((pos>>4)+(bend>>5))&511,near_x=((pos>>3)+(bend>>3))&511;
	strip(M.sky,far_x,112,0,80); strip(M.sky+80*8*112,near_x,112,80,48); for (i=112;i--;) { h+=bend+(i<60?bend:0); o+=h>>9; off[i]=(o>>3)*5/4; } for (i=0;i<112;++i) { s32 x=160-off[i]; if (x<0) x=0; if (x>303) x=303; strip(ROAD+((zl[i]+(pos>>1))>>4&1)*112*640+i*640,x,80,ROADTOP+i,1); }
	blit_wait(); time_at(2); for (i=0;i<nact;++i) { depth_of[i]=(az[i]-pos)&511; order[i]=i; } sort(nact); hud(1); time_at(3);
	for (n=0;n<nact;++n) { s32 z,y,x,w; u32 s; i=order[n]; z=depth_of[i]; if (z<14) continue; y=ytab[z>>1]; if (y<2) continue; w=(y+3)*181/100; x=160+off[y]+ax[i]*w/60; if (kind[i]) x+=ax[i]*w/90; s=size_of((y+3)*(kind[i]?66:58)/100); if (kind[i]) thing(x,ROADTOP+y,s,TREE+(i>>2&1)*ALL,TREE_M); else thing(x,ROADTOP+y,s,CAR+(1+i%3)*ALL,CAR_M); } thing(160+(sn(step*18)>>5),238,0,CAR,CAR_M); }

/* CROWD: as many animals as the blitter can draw in the time, in front of a garden of 512 by 256 points that glides both ways */
#define FIGURES_N 36
static void crowd_in(void) { u32 i,y; colours(CROWD_P); copper_make(1); clip_top=0; clip_low=240; for (y=0;y<496;++y) for (i=0;i<4;++i) { u8* d=M.garden+(y*4+i)*112; const u8* s=GARDEN+((y&255)*4+i)*64; copy(d,s,16); copy(d+64,s,12); }
	nact=FIGURES_N; for (i=0;i<nact;++i) { ax[i]=((s32)(rnd()%352)-32)<<4; ay[i]=(s32)(rnd()%150)<<4; vx[i]=(s32)(rnd()%60)-30; if (vx[i]>-6&&vx[i]<6) vx[i]=20; vy[i]=0; kind[i]=rnd()&3; timer[i]=rnd()&63; hit[i]=0; } }
static void crowd(void) { u32 i,k; s32 d; for (i=0;i<nact;++i) { ax[i]+=vx[i]; if (ax[i]<-32*16) ax[i]=320*16; if (ax[i]>320*16) ax[i]=-32*16; vy[i]+=6; ay[i]+=vy[i]; d=(176+(s32)kind[i]*8)<<4; if (ay[i]>d) { ay[i]=d; vy[i]=-(s32)(60+(rnd()&63)); } ++timer[i]; if (hit[i]) { --hit[i]; continue; }
		for (k=i+1;k<nact;++k) { d=ax[k]-ax[i]; if (d>280||d<-280) continue; d=ay[k]-ay[i]; if (d>280||d<-280||hit[k]) continue; d=vx[i]; vx[i]=vx[k]; vx[k]=d; vy[i]-=20; hit[i]=hit[k]=24; if (!(rnd()&7)) fx=6; break; } } }
static void crowd_out(void) { u32 i,k,b=step&1; s32 t; u32 gx=step*2&511,gy=step&255; hud(2); wipe(240); blit_wait(); time_at(2);
	for (i=0;i<7;++i) for (k=0;k<2;++k) { u32* g=gems[b][k]+i*25*4; const u8* s=CRYSTAL+((step>>2)+i&3)*768+k*384; copy(g+4,s,96); place(g,((step*3+i*97)&511)-96,8+i*30+(sn(step*12+i*160)*5>>9),24,k); }
	time_at(3); for (t=3;t>=0;--t) for (i=0;i<nact;++i) if (kind[i]==(u32)t) { u32 f=vx[i]<0?4:0,a=hit[i]>16?1:timer[i]>>2&3; blit(ax[i]>>4,ay[i]>>4,2,32,FIGURES+((f+a)*3+i%3)*512,FIGURES_M+(f+a)*512,4); }
	for (i=0;i<4;++i) { plane_at[i*2]=(u32)BACK+12+i*PLANE; plane_at[i*2+1]=(u32)M.garden+gy*448+i*112+(gx>>5<<2); } scroll_to=(-gx&15)<<4|(-gx>>4&1)<<10; sprite_at[2]=(u32)gems[b][0]; sprite_at[3]=(u32)gems[b][1]; }

/* BATTLE: through a maze, drawn by the processor */
#define ROOMH 192
#define RAYS 160
#define ROBOTS 34
static u32 depth[RAYS]; static s16 rayang[RAYS],fish[RAYS];
#define wall(x,y) MAZE[((y)>>8<<4|(x)>>8)&255]
static void battle_in(void) { u32 k; colours(BATTLE_P); copper_make(0); clip_top=8; clip_low=8+ROOMH;
	for (k=0;k<RAYS;++k) { rayang[k]=((s32)k*2-RAYS+1)*85/160; fish[k]=cs(rayang[k]); }
	px=0x180; pz=0x180; yaw=256; turn=0; nact=ROBOTS+30; for (k=0;k<nact;++k) { hit[k]=timer[k]=0; vx[k]=vy[k]=0; kind[k]=0; if (k<ROBOTS) { s32 x,y; do { x=rnd()&15; y=rnd()&15; } while (MAZE[y<<4|x]||x+y<5); ax[k]=x<<8|128; az[k]=y<<8|128; timer[k]=(rnd()&3)<<8; } } }
static u32 go(s32* x,s32* y,s32 a,u32 sh) { s32 m=70,dx=cs(a)>>sh,dy=sn(a)>>sh,n; u32 t=0; n=*x+dx+(dx>2?m:dx<-2?-m:0); if (wall(n,*y)) t=1; else *x+=dx; n=*y+dy+(dy>2?m:dy<-2?-m:0); if (wall(*x,n)) t=1; else *y+=dy; return t; }
static void battle(void) { u32 i,k; s32 d; if (turn) { --turn; yaw=(yaw+24)&1023; if (!turn) yaw=(yaw+32)&0x300; } else if (go(&px,&pz,yaw,2)) { yaw=(yaw+128)&0x300; turn=wall(px+sn(yaw),pz-cs(yaw))?11:32; if (!wall(px-sn(yaw),pz+cs(yaw))) turn=11; yaw&=0x300; }
	for (i=0;i<nact;++i) { if (i<ROBOTS) { if (go(&ax[i],&az[i],timer[i],3)) timer[i]=(rnd()&3)<<8; if (hit[i]) { --hit[i]; continue; } d=ax[i]-px; if (d>700||d<-700) continue; d=az[i]-pz; if (d>700||d<-700) continue; hit[i]=25; fx=16; for (k=ROBOTS;k<nact;++k) if (!timer[k]) { ax[k]=ax[i]; az[k]=az[i]; vx[k]=(s32)(rnd()&127)-64; vy[k]=(s32)(rnd()&127)-64; timer[k]=12+(rnd()&7); kind[k]=rnd()&63; if ((rnd()&255)<30) break; } }
		else if (timer[i]) { --timer[i]; ax[i]+=vx[i]; az[i]+=vy[i]; if (wall(ax[i],az[i])) { vx[i]=-vx[i]; vy[i]=-vy[i]; } } } }
static void battle_out(void) { static struct { const u8* tex; s32 h; const u16* light; } cols[RAYS]; s32 small=ROOMH; u8* to=M.bytes; u32 i,j,n=0,r; s32 S=sn(yaw),C=cs(yaw); for (r=0;r<RAYS;++r) { s32 a=yaw+rayang[r],dx=cs(a),dy=sn(a),mx=px>>8,my=pz>>8,sx,sy,side=0,d,u,w; u32 ix,iy,tx,ty; ix=dx?65536/(dx<0?-dx:dx):0x100000; iy=dy?65536/(dy<0?-dy:dy):0x100000; if (dx<0) { sx=-1; tx=(px&255)*ix>>8; } else { sx=1; tx=(256-(px&255))*ix>>8; } if (dy<0) { sy=-1; ty=(pz&255)*iy>>8; } else { sy=1; ty=(256-(pz&255))*iy>>8; }
		for (;;) { if (tx<ty) { d=tx; tx+=ix; mx+=sx; side=0; } else { d=ty; ty+=iy; my+=sy; side=1; } if ((w=MAZE[(my<<4|mx)&255])) break; }
		u=side?px+(d*dx>>8):pz+(d*dy>>8); u=(u&255)>>2; d=d*fish[r]>>8; if (d<24) d=24; depth[r]=d; a=(d>>9)+side*2; cols[r].tex=WALLS+((w-1)<<12)+(u<<6); cols[r].h=(187<<8)/d; cols[r].light=WALL_C+(a>7?7:a)*64; if (cols[r].h<small) small=cols[r].h; }
	time_at(2); /* ceiling and floor first, as far as a wall may leave them free, then the walls */ for (i=0;i<ROOMH;++i) if ((s32)i<=(ROOMH-small)>>1||(s32)i>=(ROOMH+small)>>1) fill(to+i*320,ROOM_C[i]*0x01010101u,80);
	for (r=0;r<RAYS;++r) { s32 h=cols[r].h; u32 st=(64u<<16)/(u32)h; if (h>ROOMH) wall_double(to+r*2,cols[r].tex,cols[r].light,ROOMH,(u32)(h-ROOMH)/2*st,st); else (h<128?wall_column:wall_double)(to+r*2+((ROOMH-h)>>1)*320,cols[r].tex,cols[r].light,h,0,st); }
	time_at(3); to_planes(ROOMH,8); time_at(4); for (i=0;i<nact;++i) { s32 x,y,z; if (i>=ROBOTS&&!timer[i]) continue; x=ax[i]-px; y=az[i]-pz; z=(x*C+y*S)>>8; if (z<60) continue; depth_of[i]=z; vz[i]=(y*C-x*S)>>8; order[n++]=i; } sort(n); hud(3);
	for (j=0;j<n;++j) { s32 z,x,h; i=order[j]; z=depth_of[i]; x=160+vz[i]*145/z; if (x<0||x>319||depth[x>>1]+20<(u32)z) continue; if (i<ROBOTS) { h=37500/z; r=hit[i]>20&&hit[i]&2?1:0; thing(x,8+ROOMH/2+(187<<7)/z,size_of(h),ROBOT+r*ALL,ROBOT_M); } else blit(x-8,8+ROOMH/2-8+(s32)(32-(s32)kind[i])*225/z,1,16,SPARK,SPARK_M,8); } }

/* ---- pages with letters */
static void letter(u32 x,u32 y,const u8* s,u32 col,u32 big) { u32 i,p,k; for (i=0;i<8;++i,++s) for (p=0;p<4;++p) if (col>>p&1) { u8* d=BACK+(y+i*(big?2:1))*LINE+p*PLANE+16+x; if (!big) d[0]=*s; else { u32 v=0; for (k=0;k<8;++k) if (*s>>k&1) v|=3<<k*2; d[0]=d[LINE]=v>>8; d[1]=d[LINE+1]=v; } } }
static void text(u32 x,u32 y,const char* t,u32 col) { for (;*t;++t,++x) letter(x+4,y*8,LETTERS+(*t-32)*8,col,0); }
static void number(u32 x,u32 y,u32 v,u32 point) { char b[12]; u32 n=11,k=0; b[11]=0; do { b[--n]='0'+v%10; v/=10; if (++k==point) b[--n]='.'; } while (v||k<=point); text(x-(11-n),y,b+n,1); }
static void hex(u32 x,u32 y,u32 v) { char b[9]; u32 i=8; b[8]=0; while (i) { b[--i]="0123456789ABCDEF"[v&15]; v>>=4; } text(x,y,b,1); }
static void big(u32 y,const char* t) { u32 n=0,i; while (t[n]) ++n; for (i=0;i<n;++i) letter(20-n+i*2,y*8,LETTERS+(t[i]-32)*8,3,1); }
static void blank(void) { u32 q=now(); while (now()==q); W(0x96)=0x01A0; W(0x106)=0; W(0x180)=0; W(0x100)=0x0200; blit_wait(); back=0; fill(screens,0,sizeof(screens)/4); }
static void page(void) { blank(); colours(PAGE_P); copper_make(0); for (back=0;back<8;++back) sprite_at[back]=(u32)none; back=0; }
static void dma_on(void) { W(0x96)=0x83E0; }
static void show_page(void) { show_buffer(0); scroll_to=0; patch(); { u32 q=now(); while (now()==q); } dma_on(); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"}; static u32 check,fps[4],low[4],disc_there;
static void scene(u32 n) { u32 start=now(),from,last,worst=500/TICKS[n],i=0,t,f,shown=0; blank(); rs=n*7919+1; step=0; hud_from(n); scroll_to=0; if (n==0) flight_in(); else if (n==1) race_in(); else if (n==2) crowd_in(); else battle_in(); if (n==1&&disc_there) { music=2; cd_go(TUNE_FROM,TUNE_TO,0); }
	while (now()-start<SETUP); from=last=now(); start=PART<0?start:last-SETUP;
	for (;step<STEPS[n];++step) {
#ifdef TIME
		time_at(0);
#endif
		if (n==0) { flight(); time_at(1); flight_out(); } else if (n==1) { race(); time_at(1); race_out(); } else if (n==2) { crowd(); time_at(1); crowd_out(); } else { battle(); time_at(1); battle_out(); } blit_wait();
#ifdef TIME
		time_at(7); if (step==STEPS[n]-1) { page(); for (i=1;i<8;++i) { number(14,4+i*2,spent[i]*100/313/STEPS[n],2); number(24,4+i*2,most[i]*100/313,2); } show_page(); for (;;); }
#endif
		if (n!=2) show_buffer(back); while (now()-last<TICKS[n]-1u); flip_wanted=1; while (flip_wanted); back^=1; last=now(); if (!shown) { shown=1; dma_on(); } if (++i==GROUP[n]) { t=last-from; f=500*GROUP[n]/(t?t:1); if (step>=GROUP[n]*2&&f<worst) worst=f; from=last; i=0; } }
	t=now()-start-SETUP; fps[n]=(u32)STEPS[n]*500/t; if (fps[n]>500u/TICKS[n]) fps[n]=500/TICKS[n]; low[n]=worst; for (i=0;i<nact;++i) { check=(check<<5|check>>27)^(u32)ax[i]; check=check*31+(u32)ay[i]+(u32)az[i]; check=(check<<7|check>>25)+(u32)vx[i]+timer[i]; } check+=px; check^=(u32)pz<<8;
	while (now()-start<SLOT); if (n==1&&disc_there) { cd_stop(); music=1; } }
static void title(void) { page(); big(3,"AMIGA CD32"); big(6,"BENCHMARK"); text(2,11,"FOUR SCENES, 11 SECONDS",1); text(2,13,"EACH. IT PLAYS BY ITSELF,",1); text(2,15,"NOTHING TO PRESS.",1); text(2,18,"TAKE THE TIME WITH A WATCH",4); text(2,20,"FROM THE FIRST SCENE TO THE",4); text(2,22,"RESULTS.",4); text(2,26,"VERSION",5); number(11,26,VERSION,0); show_page(); }
static void result(void) { u32 i; irq_hold(1); sound_off(); irq_hold(0); page(); big(2,"RESULTS"); text(2,6,"SCENE     GAME FPS  LOWEST",5); for (i=0;i<4;++i) { text(2,8+i*2,NAME[i],1); number(20,8+i*2,fps[i],1); number(28,8+i*2,low[i],1); } text(2,16,"SCORE = 44000 / SECONDS FROM",4); text(2,18,"THE FIRST SCENE TO THIS PAGE",4); text(2,21,"SAME RUN CHECK",1); hex(17,21,check); text(2,23,check==EXPECT?"AS IT SHOULD BE":"DIFFERENT FROM VERSION 1!",check==EXPECT?8:7); text(2,26,"VERSION",5); number(11,26,VERSION,0); show_page(); for (;;); }
int main(void) { u32 i; W(0x1DC)=0x20; W(0x96)=0x8240; akiko=AK16(2)==0xCAFE; if (akiko) { cd_open((u8*)0,misc); disc_there=cd_start(); } hud_make(); irq_on(); music=1; title(); i=now(); if (PART>=0) for (;;) scene(PART); while (now()-i<200); for (i=0;i<4;++i) scene(i); result(); return 0; }
