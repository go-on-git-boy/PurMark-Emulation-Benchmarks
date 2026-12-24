/* Atari 7800 Benchmark: four scenes that always play the same. MARIA draws lists of objects, one list for each strip of the picture */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define CONST const
#define ZP __attribute__((section(".zp.bss")))
#ifndef EXPECT
#define EXPECT 0xC0269201ul
#endif
#define P(a) (*(volatile u8*)(a))
#define FW 160
#define FT 2
#define FH 66
#define FSPEED 2
#define FAR 256
#define RSPEED 4
#define RMUL 1
#define CW 160
#define BTURN 8
#define BWALK 60
#define MORE
#define SPARE
#define NFLY 32
#define NCAR 14
#define NTREE 16
#define FLOORS 6
#define NFIG 60
#define NROB 16
#define MAXN 60
#define FULL "FULL SPEED SHOWS 30 20 30 11.9"
extern ZP volatile u8 ticks[2];
#define POLL
static u16 readt(void) { u8 a,b; do { b=ticks[1]; a=ticks[0]; } while (b!=ticks[1]); return (u16)b<<8|a; }
#define tick readt()
static const u16 STEPS[4]={300,200,300,120}; static const u8 TICKS[4]={2,3,2,5}, SECOND[4]={30,20,30,12};
static void scene_in(u8 k); static void scene_out(u8 k); static void title(void); static void result(void);
#define ZPSMALL
#include "sim.h"
extern ZP u8 sx,sy,sl,sh,sw,zn,rq,rdep,rside,ru,wrow,beat,bn; extern ZP u8 *base; extern ZP s16 rbend; extern ZP u16 dx,dy,rx,ry;   
extern u8 zend[44], rh[40], rt[40], mid[44], bgs[4];
void wait(void); void wipe(void); void landlist(void); void roadlist(void); void ray(void); void wallrow(void); void sprite(void); /* 16 lines, over two strips */ void slice(void); /* sl lines in strips of 2 */ void begin_strips(void); void end_strips(void); void quiet(void);
extern const u8 roadz[44], roadw[44], ph[128], pals[24], spr[], LANDDL[];
/* length of one strip's list. MARIA has about 420 of its cycles a line for objects, one of 4 bytes takes 20: no more than 20 of them fit */
#define FLYW 84
#define ROADW 36 /* also in fast.s */
#define CROWDW 64
#define DLL ((u8*)0x1800)
#define DLS ((u8*)0x1980)
#define TXT ((u8*)0x2200) /* 40 signs, 16 rows */
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static u8* d; u8 stride;
static void zero(u8* p,u16 n) { while (n>=256) { base=p; bn=0; wipe(); p+=256; n-=256; } if (n) { base=p; bn=(u8)n; wipe(); } }
static __attribute__((noinline)) void put(u8* p,const char* s) { while (*s) *p++=*s++-32; }
static void strip(u8 lines,u8* list,u8 flags) { *d++=flags|(lines-1); *d++=(u16)list>>8; *d++=(u8)(u16)list; }
/* an object of signs: 20 signs from the map at p, in the letters' or the maze's way */
static u8* signs(u8* l,u8* p,u8 pal,u8 x) { l[0]=(u8)(u16)p; l[1]=0x60; l[2]=(u16)p>>8; l[3]=pal<<5|12; l[4]=x; return l+5; }
static void row(u8* l,u8* p,u8 pal) { l=signs(l,p,pal,0); l=signs(l,p+20,pal,80); l[0]=l[1]=0; }
static u8 none[2]; static u8 hudl[12];
#define HUDM ((u8*)0x1FE0)
static void bar(void) { HUDM[17+(u8)(step*20/STEPS[scn])]=65; }
/* above: 26 empty lines, the line of text, the interrupt that changes to the scene */
static void top(void) { d=DLL; none[0]=none[1]=0; strip(16,none,0); strip(9,none,0); strip(8,hudl,0); strip(3,none,0); strip(1,none,0x80); }
static void bottom(u8 n) { strip(2,none,0); strip(1,none,0x80); while (n>16) { strip(16,none,0); n-=16; } strip(n,none,0); strip(16,none,0); strip(16,none,0); }
extern const u8 first[]; /* a list that shows nothing */
static void off(void) { wait(); beat|=2; P(0x2C)=(u16)first>>8; P(0x30)=(u8)(u16)first; wait(); }
static void on(u8 mode) { u8 i; for (i=0;i<24;++i) P(0x21+i+i/3)=pals[i]; bgs[3]=mode; wait(); P(0x30)=0; P(0x2C)=0x18; beat&=1; }
static void scene_in(u8 k) { u8 i; u16 a; off(); for (i=0;i<40;++i) HUDM[i]=0; put(HUDM+2,NAME[k]); for (i=0;i<20;++i) HUDM[17+i]=64; row(hudl,HUDM,0); zero(DLS,0x640); top(); stride=0;
	if (k==0) { bgs[0]=0x9A; bgs[1]=0xC6; zn=6; sw=FLYW; begin_strips(); end_strips(); for (i=0;i<6;++i) strip(16,DLS+(u16)i*FLYW,0x40); strip(1,none,0x80); base=d; for (i=0;i<64;++i) strip(1,none,0); bottom(24); }
	else if (k==1) { bgs[0]=0x9A; bgs[1]=0xC6; for (i=0;i<4;++i) strip(16,none,0); strip(1,none,0x80); base=d; zn=44; sw=ROADW; stride=ROADW; begin_strips(); end_strips(); for (i=0;i<44;++i) strip(2,DLS+(u16)i*ROADW,0); bottom(33); }
	else if (k==2) { bgs[0]=0x82; bgs[1]=0; zn=12; sw=CROWDW; for (i=0;i<12;++i) strip(16,DLS+(u16)i*CROWDW,0x40); begin_strips(); end_strips(); bottom(2); }
	else { bgs[0]=0x00; bgs[1]=0; strip(16,none,0); strip(14,none,0); zn=16; sw=28; begin_strips(); end_strips(); for (i=0;i<16;++i) { row(DLS+640+(u16)i*28,DLS+(u16)i*40,4); strip(8,DLS+640+(u16)i*28,0); } bottom(33); }
	scene_out(k); on(0x40); }
static u8 ord[32],far[32];
static void sort(u8 n) { u8 i,j,k,w; s16 a; if (!step) for (i=0;i<n;++i) ord[i]=i; for (i=0;i<n;++i) { a=ay[i]; far[i]=a>255?255:(u8)a; } for (i=1;i<n;++i) { k=ord[i]; w=far[k]; for (j=i;j&&far[ord[j-1]]>w;--j) ord[j]=ord[j-1]; ord[j]=k; } }
/* places of the pictures in the block of 16 pages, 4 points a byte: figures 0 to 31, saucer 32, big ship 36, floor 44, cloud 48, cars 64, trees 80, robots 96 */
#define PIC(o,w,p) (sl=(o),sw=(p)<<5|(32-(w)))
static void flight_out(void) { u8 i,x; zn=6; stride=FLYW; wait(); rq=(u8)pos; landlist(); begin_strips(); for (i=0;i<3;++i) { PIC(48,8,0); sx=(u8)(i*60-(u8)(step>>1)); if (sx>=160&&sx<224) sx-=64; sy=8+i*18; sprite(); }
	for (i=0;i<NFLY;++i) { PIC(32,4,hit[i]?2:1); sx=(u8)ax[i]; sy=(u8)ay[i]; sprite(); } x=sn((u8)step)/3+70; for (i=0;i<3;++i) { PIC(36,4,i+3); sx=x+i*20; sy=74+((i&1)<<1); sprite(); } end_strips(); }
static const u8 SZ[5]={64,68,71,73,75}, WZ[5]={4,3,2,2,1}, HZT[5]={16,12,8,6,4};
static void race_out(void) { u8 i,r,w,s=0; s16 x; rq=(u8)pos; rbend=(bend<<4)+(bend<<3); zn=44; stride=ROADW; wait(); roadlist(); sort(nact); for (r=nact;r;) { --r; i=ord[r]; w=far[i]; while (s<43&&roadz[s+1]>=w) ++s; if (roadz[s]<w) continue; if (s<3||s>42) continue; x=(ax[i]*(s16)roadw[s])/64; w=s>32?0:s>22?1:s>14?2:s>7?3:4; x+=(s16)mid[s]-(WZ[w]<<1); if (x<0||x>150) continue;
		PIC(SZ[w]+(i<NCAR?0:16),WZ[w],i<NCAR?(i&3)+3:7); sx=(u8)x; if (HZT[w]>(s<<1)) continue; sy=s-(HZT[w]>>1); rside=HZT[w]; slice(); } end_strips(); }
static void crowd_out(void) { u8 i,f; zn=12; stride=CROWDW; wait(); begin_strips(); for (f=0;f<6;++f) for (i=0;i<5;++i) { PIC(56,8,7); sx=i<<5; sy=(f<<5)+16; sprite(); }
	zn=12; for (i=0;i<NFIG;++i) { PIC((((timer[i]>>2)&3)<<2)+(vx[i]<0?16:0),4,(ay[i]&3)+3); sx=(u8)ax[i]; if (sx>=160) sx=0; sy=((u8)ay[i]<<5)+11-(u8)vy[i]; if (sy>200) sy=0; sprite(); } end_strips(); }
static void battle_out(void) { u8 i,r,w; s16 c,s,x,y,z,l; c=cs(yaw); s=sn(yaw); { s16 qx,qy; qx=(c<<4)+s*16; qy=(s<<4)-c*16; s16 ds=(s*4)/5,dc=(c*4)/5;
		for (i=0;i<40;++i) { dx=(u16)(qx>>6); dy=(u16)(qy>>6); qx-=ds; qy+=dc; dy<<=4; rx=px; ry=pz<<4; ray(); rh[i]=ph[rdep]; rt[i]=rside<<4; ck+=rdep; } }
	wait(); base=DLS; for (i=0;i<16;++i) { wrow=i<8?(7-i)<<3:(i-8)<<3; bn=i<8?0:8; wallrow(); base+=40; }
	zn=16; stride=28; for (i=0;i<16;++i) zend[i]=10; for (r=0;r<NROB;++r) { i=r; x=(ax[i]-(s16)px)>>4; y=(ay[i]-(s16)pz)>>4; if (x>120||x<-120||y>120||y<-120) continue; z=(x*c+y*s)>>7; if (z<8) continue; l=(y*c-x*s)>>7; x=80+l*80/z; if (x<8||x>148) continue; w=(u8)(z>>1); if (ph[w]<rh[(u8)x>>2]) continue; y=(64+ph[w])>>3; w=z<24?0:z<44?2:4; if (y<2||y>15) continue; /* whole strips of 8 lines */
		PIC(SZ[w]+32,WZ[w],hit[i]?2:3); sx=(u8)x-(WZ[w]<<1); rside=w?1:2; { u8 *q; u8 v,k; for (k=0;k<rside;++k) { v=(u8)y-rside+k; if (zend[v]>18) continue; q=DLS+640+(u16)v*28+zend[v]; q[0]=sl; q[1]=sw; q[2]=0xC0+(w==0?8-k*8:w==2?8:8); q[3]=sx; zend[v]+=4; } } }
	for (i=0;i<16;++i) DLS[640+(u16)i*28+zend[i]+1]=0; }
static void scene_out(u8 k) { if (k==0) flight_out(); else if (k==1) race_out(); else if (k==2) crowd_out(); else battle_out(); bar(); }
/* ---- pages with letters: 40 signs, rows of 8 lines with 4 between */
static u8* line(u8 y) { return TXT+(u16)y*40; }
static __attribute__((noinline)) void text(u8 y,u8 x,const char* s) { put(line(y)+x,s); }
static void page(void) { u8 i; off(); zero(TXT,560); zero(DLS,256); d=DLL; none[0]=none[1]=0; strip(16,none,0); strip(16,none,0); for (i=0;i<14;++i) { row(DLS+i*12,line(i),i<2?1:i>11?2:0); strip(8,DLS+i*12,0); strip(5,none,0); } bottom(16); }
static __attribute__((noinline)) void digits(u8 y,u8 x,u16 v,u8 point) { u8 n=0; u8* q=line(y)+x; do { *--q=(u8)(v%10)+16; v/=10; if (point&&!n) { *--q=14; ++n; } ++n; } while (v||(point&&n<3)); }
static __attribute__((noinline)) void hex(u8 y,u8 x,u16 v) { u8 i,k; u8* q=line(y)+x; for (i=0;i<4;++i) { k=(u8)(v>>12); v<<=4; *q++=k<10?16+k:23+k; } }
static void title(void) { quiet(); page(); text(0,4,"ATARI 7800"); text(1,4,"BENCHMARK"); text(3,4,"FOUR SCENES OF 10 SECONDS."); text(4,4,"IT PLAYS BY ITSELF,"); text(5,4,"NOTHING TO PRESS."); text(7,4,"TAKE THE TIME WITH A WATCH"); text(8,4,"FROM FLIGHT TO THE RESULTS."); text(12,4,"VERSION 2"); bgs[0]=bgs[1]=0; on(0x43); beat=1; }
static void result(void) { u8 i; beat=0; quiet(); page(); text(0,4,"ATARI 7800 BENCHMARK 2"); text(2,4,"SCENE      GAME FPS    LOWEST"); for (i=0;i<4;++i) { text(3+i,4,NAME[i]); digits(3+i,23,fps[i],1); digits(3+i,33,low[i],0); }
#ifdef TIME
	for (i=0;i<4;++i) digits(7,10+i*7,busy[i]*100/((u16)TICKS[i]*(STEPS[i]/10))/10,0);
#else
	text(7,4,FULL);
#endif
	text(9,4,"SPEED IN PER CENT = 4200 /"); text(10,4,"SECONDS FROM FLIGHT TO HERE"); text(12,4,"SAME RUN CHECK"); hex(12,20,ch); hex(12,24,ck); text(13,4,ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT&0xFFFF)?"AS IT SHOULD BE":"NOT AS IT SHOULD BE"); on(0x43); }
void main(void) { run(); }
