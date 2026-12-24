/* GameTank Benchmark: four scenes that always play the same. The blitter draws everything into the hidden one of two pictures */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define CONST const
#ifndef EXPECT
#define EXPECT 0x01959EE3ul
#endif
#define FW 128
#define FT 20
#define FH 58
#define FSPEED 2
#define FAR 256
#define RSPEED 4
#define RMUL 1
#define CW 128
#define BTURN 8
#define BWALK 50
#define NFLY 16
#define NCAR 8
#define NTREE 8
#define FLOORS 5
#define NFIG 40
#define NROB 6
#define MAXN 40
#define FULL "FULL  30 20 20 12"
extern volatile u8 ticks[2]; extern u8 bank,beat,bx,by,bw,bh,bc,rq,rdep,rside; extern s16 rbend; extern u16 dx,dy,rx,ry; extern u8 *src,*dst;
#pragma zpsym("ticks")
#pragma zpsym("bank")
#pragma zpsym("beat")
#pragma zpsym("bx")
#pragma zpsym("by")
#pragma zpsym("bw")
#pragma zpsym("bh")
#pragma zpsym("bc")
#pragma zpsym("rq")
#pragma zpsym("rbend")
#pragma zpsym("rdep")
#pragma zpsym("rside")
#pragma zpsym("dx")
#pragma zpsym("dy")
#pragma zpsym("rx")
#pragma zpsym("ry")
#pragma zpsym("src")
#pragma zpsym("dst")
#define POLL
static u16 readt(void) { u8 a,b; do { b=ticks[1]; a=ticks[0]; } while (b!=ticks[1]); return (u16)b<<8|a; }
#define tick readt()
static const u16 STEPS[4]={300,200,200,120}; static const u8 TICKS[4]={2,3,3,5}, SECOND[4]={30,20,20,12};
static void scene_in(u8 k); static void scene_out(u8 k); static void title(void); static void result(void);
#define ZPSMALL
#pragma bss-name(push,"ZEROPAGE")
#include "sim.h"
#include "names.h"
extern u8 rh[64], rt[64], mid[60];
void wb(void); void fill(void); void bars(void); void __fastcall__ spr(u8 a); void __fastcall__ quad(u8 a); void flip(void); void land(void); void __fastcall__ landgen(u8 a); void road(void); void ray(void); void walls(void); void row32(void); void sound(void); void quiet(void);
extern const u8 itx[],ity[],itw[],ith[],itol[],itoh[],itp[],pal[],art[],wbin[],wtop[],brick[],ph[],roadz[],roadw[],cw[],rw[];
#define LINE 12
static void bar(u8 y,u8 h,u8 c) { by=y; bh=h; bc=~c; bars(); }
static void box(u8 x,u8 y,u8 w,u8 h,u8 c) { bx=x; by=y; bw=w; bh=h; bc=~c; fill(); }
/* the two outer columns, without figures: some screens draw them out to the side */
static void edge(u8 y,u8 h,u8 c) { box(0,y,1,h,c); bx=127; fill(); }
static void text(u8 x,u8 y,const char* s) { u8 c; by=y; while ((c=*s++)) { if (c!=32) { bx=x; spr(c-32); } x+=6; } }
static u8* at(u8 x,u8 y) { return (u8*)0x4000+((u16)(y&127)<<7)+(x&127); }
/* puts all pictures into the sprite memory */
static void load(void) { u8 i,q,x,y,w,h,k,v; u8 b0=bank; const u8 *p; const u8 *a;
	for (i=0;i<NITEM;++i) { q=(itx[i]>>7)|(ity[i]>>6&2); quad(q); a=art+((u16)itoh[i]<<8|itol[i]); p=pal+itp[i]; w=itw[i]; h=ith[i]; for (y=0;y<h;++y) { dst=at(itx[i],ity[i]+y); for (x=0;x<w;) { k=*a++; v=k>>4; dst[x]=v?p[v-1]:0; ++x; v=k&15; dst[x]=v?p[v-1]:0; ++x; } } }
	bank=b0|1; for (i=0;i<2;++i) { quad(i<<1); bc=i?0xFB:0xF9; rq=i?0xF9:0xFB; dst=(u8*)0x4000; for (y=0;y<58;++y) { landgen(y); dst+=128; } }
	for (i=0;i<4;++i) for (h=0;h<48;++h) { k=i*NBIN+wbin[h]; bank=b0|(2+(k>>4)); quad((k>>2&1)|(k>>2&2)); dst=at((k&3)<<5,wtop[h]); src=(u8*)brick+(u16)(i*12+(h>30?0:h>18?3:h>9?6:9))*32; { const u8* s0=src; u8 e,n=(h+1)<<1; u16 t=0,st=(u16)(32*256u-1)/n; for (y=0;y<n;++y) { e=(u8)(t>>8); t+=st; src=(u8*)s0; if (e&7) src+=(e&8)?64:32; row32(); dst+=128; } } }
	bank=b0; quad(0); }
static void scene_in(u8 k) { k=k; wb(); }
static u8 ord[16];
static void sort(u8 n) { u8 i,j,k; for (i=0;i<n;++i) { k=i; for (j=i;j&&ay[ord[j-1]]>ay[k];--j) ord[j]=ord[j-1]; ord[j]=k; } }
static void flight_out(void) { u8 i,x; bar(LINE+6,52,0xBE); by=24; bx=(u8)(140-(u8)(step>>1)); spr(I_CLOUD); by=44; bx=(u8)(60-(u8)(step>>1)); spr(I_CLOUD); rq=(u8)pos; land();
	for (i=0;i<NFLY;++i) { bx=(u8)ax[i]; by=(u8)ay[i]; spr(hit[i]?I_UFO+1:I_UFO); } x=sn((u8)step)/5+34; for (i=0;i<3;++i) { bx=x+i*22; by=88+((i&1)<<2); spr(I_SHIP+i); } edge(18,52,0xBE); }
static void race_out(void) { u8 i,r,w,s; s16 x; bar(LINE+6,50,0xBE); rq=(u8)pos; rbend=bend/14; bx=46-(bend>>2); by=26; spr(I_CLOUD); road(); sort(nact); for (r=nact;r;) { --r; i=ord[r]; w=ay[i]>255?255:(u8)ay[i]; for (s=59;s&&roadz[s]<w;--s); if (s<3) continue; w=s>44?0:s>28?1:s>17?2:s>9?3:4; x=(ax[i]*(s16)roadw[s])/64+(s8)mid[s]-(cw[w]>>1); if (x<-30||x>127) continue; bx=(u8)x; w+=i<NCAR?I_CAR+(i%3)*CSIZES:I_TREE; by=69+s-ith[w]; spr(w); } edge(18,50,0xBE); }
static void crowd_out(void) { u8 i,f; bar(LINE+6,110,0x89); for (f=0;f<5;++f) { by=36+f*22; for (i=0;i<4;++i) { bx=i<<5; spr(I_FLOOR); } }
	for (i=0;i<NFIG;++i) { bx=(u8)ax[i]; f=(u8)ay[i]; by=20+f*22-(u8)vy[i]; spr(I_MAN+(f<<3)+((timer[i]>>2)&3)+(vx[i]<0?4:0)); if (bx>112) { bx-=128; spr(I_MAN+(f<<3)+((timer[i]>>2)&3)+(vx[i]<0?4:0)); } } for (f=0;f<5;++f) { edge(f?19+f*22:18,f?17:18,0x89); edge(36+f*22,1,0xFE); edge(37+f*22,4,0x3B); } }
static void battle_out(void) { u8 i,r,w,h; s16 c,s,x,y,z,l; c=cs(yaw); s=sn(yaw); { static const u8 BT[7]={18,34,46,66,80,94,128}, BC[6]={0x23,0x22,0x21,0x61,0x62,0x63}; for (i=0;i<6;++i) bar(BT[i],BT[i+1]-BT[i],BC[i]); }
	{ s16 qx,qy; qx=(c<<4)+s*16; qy=(s<<4)-c*16; for (i=0;i<64;++i) { dx=(u16)(qx>>6); dy=(u16)(qy>>6); qx-=s>>1; qy+=c>>1; rx=px; ry=pz; ray(); rh[i]=ph[rdep]; rt[i]=rside<<6|((rside&1?(u8)rx:(u8)ry)>>4); ck+=rdep; } } walls();
	for (r=0;r<NROB;++r) { x=(ax[r]-(s16)px)>>4; y=(ay[r]-(s16)pz)>>4; if (x>120||x<-120||y>120||y<-120) continue; z=(x*c+y*s)>>7; if (z<6) continue; l=(y*c-x*s)>>7; x=64+l*64/z; if (x<4||x>123) continue; w=(u8)(z>>1); h=ph[w]; if (h<rh[(u8)x>>1]) continue; w=h>40?0:h>26?1:h>17?2:h>11?3:4; bx=(u8)x-(rw[w]>>1); by=66+h-rw[w]; spr(w+(hit[r]?I_ROB+5:I_ROB)); } edge(18,28,0x22); edge(46,20,0x21); edge(66,14,0x61); edge(80,48,0x62); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static void scene_out(u8 k) { if (k==0) flight_out(); else if (k==1) race_out(); else if (k==2) crowd_out(); else battle_out(); bar(0,18,0x20); text(4,LINE-3,NAME[k]); box(48,LINE-2,76,5,0x07); box(49,LINE-1,74,3,0x20); box(49,LINE-1,1+(u8)(step*73/STEPS[k]),3,0x5E); flip(); }
/* pages with letters: 20 signs a line, 12 points from line to line */
static void digits(u8 x,u8 y,u16 v,u8 point) { u8 n=0; by=y; do { x-=6; bx=x; spr((u8)(v%10)+16); v/=10; if (point&&!n) { x-=6; bx=x; spr(14); ++n; } ++n; } while (v||(point&&n<3)); }
static void hex(u8 x,u8 y,u16 v) { u8 i,k; by=y; for (i=0;i<4;++i) { k=(u8)(v>>12); v<<=4; bx=x; spr(k<10?16+k:23+k); x+=6; } }
static void black(void) { bar(0,127,0x20); bar(127,1,0x20); }
static void title(void) { quiet(); black(); text(4,10,"GAMETANK BENCHMARK 1"); text(4,28,"FOUR SCENES OF"); text(4,40,"10 SECONDS."); text(4,52,"NOTHING TO PRESS."); text(4,70,"TAKE THE TIME WITH"); text(4,82,"A WATCH FROM FLIGHT"); text(4,94,"TO THE RESULTS."); flip(); beat=1; }
static void result(void) { u8 i; quiet(); black(); text(4,4,"GAMETANK BENCHMARK 1"); text(4,15,"SCENE    FPS  LOWEST"); for (i=0;i<4;++i) { text(4,26+i*11,NAME[i]); digits(76,26+i*11,fps[i],1); digits(124,26+i*11,low[i],0); }
#ifdef TIME
	for (i=0;i<4;++i) digits(28+i*28,70,busy[i]*10/(STEPS[i]/10),0);
#else
	text(4,70,FULL);
#endif
	text(4,81,"SPEED IN % = 4200 /"); text(4,92,"SECONDS FROM FLIGHT"); text(4,103,"CHECK"); hex(40,103,ch); hex(64,103,ck); text(4,114,ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT&0xFFFF)?"AS IT SHOULD BE":"NOT AS IT SHOULD BE"); flip(); }
void main(void) { black(); flip(); black(); flip(); load(); sound(); run(); }
