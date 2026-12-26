/* PurMark Emulation Benchmarks, CreatiVision (version 3): the Dreamcast's four scenes. A still drawing of each scene is unpacked into
   the picture chip, what moves are its sprites (doubled, so that a dot is as large as in the drawings). sim.h is version 2's: the same steps, the same check number. */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define CONST const
#define COLD __attribute__((noinline,minsize))
#define ZP __attribute__((section(".zp.bss")))
#include "names_v.h"
#include "tables.h"
#define FW 256
#define FT 12
#define FH 78
#define FSPEED 3
#define FAR 256
#define RSPEED 5
#define RMUL 1
#define CW 256
#define BTURN 8
#define BWALK 60
#define NFLY 16
#define NCAR 12
#define NTREE 12
#define FLOORS 6
#define NFIG 30
#define MAXN 30
#define NROB 12
extern ZP volatile u16 tick; void poll(void);
#define POLL poll()
#define HZ 50
static const u16 STEPS[4]={250,100,500,166}; static const u8 TICKS[4]={2,5,1,3}, SECOND[4]={25,10,50,17};
static COLD void scene_in(u8 k); static void scene_out(u8 k); static COLD void title(void); static COLD void result(void);
extern u8 rb[128];
#include "sim.h"
extern ZP u16 va; extern ZP u8 vn; extern ZP const u8* vp; extern ZP u8 b8[8];
extern ZP u16 dx, dy, rx, ry; extern ZP u8 rdep, rtyp;
void vaddr(void); void vcopy(void); void vfill(void); void ray(void); void vput(void); void note(u8);
static void at(u16 a) { va=a|0x4000; vaddr(); }
static COLD void fill(u16 a,u8 v,u16 n) { at(a); b8[0]=v; while (n>=256) { vn=0; vfill(); POLL; at(a+=256); n-=256; } if (n) { vn=(u8)n; vfill(); } }
static COLD void copy(u16 a,const u8* p,u16 n) { while (n) { at(a); vp=p; if (n>=256) { vn=0; n-=256; } else { vn=(u8)n; n=0; } vcopy(); a+=256; p+=256; POLL; } }
/* ---- the drawings: 96 rows of 32 bytes, each shown on two lines. Tokens: 0 to 31 so many+1 bytes follow; 128+k*32+n: n+1 bytes again from 1, 2, 32 or 64 back; 127 end */
static const u8 BACK[4]={1,2,32,64};
static COLD void unpack(const u8* p,u16 base) { u8 c,n,o=0,v,i=0,k; u16 row=base,a; u8 x=0,y=0;
	while ((c=*p++)!=127) {
		if (c&128) { o=BACK[(c>>5)&3]; n=(c&31)+1; } else { o=0; n=c+1; }
		while (n--) { v=o?rb[(u8)(i-o)&63]:*p++; rb[i&63]=v; ++i;
			a=(row+((u16)x<<3)+y)|0x4000; b8[0]=v; for (k=0;k<4;++k,++a) { va=a; vput(); }
			if (++x==32) { x=0; y+=4; if (y==8) { y=0; row+=256; } POLL; } } } }
static void nosprites(void) { at(0x1B00); b8[0]=208; vn=1; vfill(); }
static COLD void draw(const u8* n,const u8* c) { u8 i; va=0x8182; vaddr(); nosprites(); unpack(n,0); unpack(c,0x2000); }
static COLD void names(void) { u8 i; at(0x1800); vn=1; for (i=0;i<3;++i) { b8[0]=0; do { vfill(); ++b8[0]; } while (b8[0]); POLL; } }
static void show(void) { va=0x81C3; vaddr(); }
/* ---- letters */
static void glyph(u8 y,u8 col,u8 ch,u8 c) { u8 i; const u8* g=font+((u16)fmap[ch-32]<<3);
	for (i=0;i<8;++i,++y) { va=(((u16)(y>>3)<<8)+((u16)col<<3)+(y&7))|0x4000; b8[0]=g[i]; vput(); va+=0x2000; b8[0]=c; vput(); } POLL; }
static COLD void say(u8 y,u8 col,const char* s,u8 c) { while (*s) glyph(y,col++,*s++,c); }
static COLD void mid(u8 y,const char* s,u8 c) { u8 n=0; while (s[n]) ++n; say(y,(u8)(32-n)>>1,s,c); }
static COLD void number(u8 y,u8 right,u16 v,u8 point,u8 c) { u8 n=0; do { glyph(y,right--,'0'+(u8)(v%10),c); v/=10; if (point&&!n) glyph(y,right--,'.',c); ++n; } while (v||(point&&n<2)); }
static COLD void hex(u8 y,u8 x,u16 v) { u8 i,k; for (i=0;i<4;++i) { k=(u8)(v>>12); v<<=4; glyph(y,x+i,k<10?'0'+k:'A'-10+k,0xB1); } }
/* ---- sprites */
static u8 sp;
static void sprites(void) { at(0x1B00); sp=0; }
static __attribute__((noinline)) void sprite(u8 y,u8 x,u8 p,u8 c) { if (sp<32) { b8[0]=y-1; b8[1]=x; b8[2]=p; b8[3]=c; vp=b8; vn=4; vcopy(); ++sp; } }
static void nomore(void) { if (sp<32) { b8[0]=208; vn=1; vfill(); } }
/* ---- sound: two voices of the song, a drum and the farts on the noise channel */
#ifndef NOFART
#define NOFART 0
#endif
static u8 beat, lastb, part, quiet; static u16 t0; static u16 len;
static void music(u8 i) { const u8* m=mus+((u16)part<<6); u8 j=i&15, a, f=0; u16 d=tick-t0;
	a=part==2?5:4; if (d<32) a+=(u8)((32-d)>>2); else if (len&&d+32>len) a=d>=len?15:a+(u8)((32-(len-d))>>2); if (a>15) a=15;
	if (part==3&&!NOFART) { if ((d>=15&&d<53)||(d>=115&&d<157)||(d>=190&&d<213)||(d>=315&&d<336)||(d>=445&&d<458)) f=1; }
#ifdef FARTONLY /* for measuring only */
	if (part==3) { note(0x9F); note(0xBF); if (f) { note(0xE6); note(0xF0|(a+3>15?15:a+3)); } else note(0xFF); return; }
#endif
	m+=(u16)j<<1; note(0x80|m[0]); note(m[1]); note(0xA0|m[32]); note(m[33]); note(0x90|a); note(0xB0|a);
	if (f) { note(0xE6); note(0xF0|(a+3>15?15:a+3)); } else if (!(j&3)) { note(0xE4); note(0xF0|a); } else note(0xFF); }
void sound(void) { u8 b=(u8)(tick>>2); if (beat&&b!=lastb) { lastb=b; music(b); } }
static COLD void hush(void) { beat=0; note(0x9F); note(0xBF); note(0xDF); note(0xFF); }
static COLD void tune_of(u8 p,u16 n) { part=p; len=n; t0=tick; lastb=255; beat=1; }
/* ---- the four scenes */
static COLD void scene_in(u8 k) {
	hush();
	if (k==0) draw(bg0n,bg0c); else if (k==1) draw(bg1n,bg1c); else if (k==2) draw(bg2n,bg2c); else draw(bg3n,bg3c);
	tune_of(k+1,STEPS[k]*TICKS[k]); scene_out(k); show(); }
static void four(u8 x,u8 y,u8 p,u8 c) { sprite(y,x,p,c); sprite(y,x+32,p+4,c); sprite(y+32,x,p+8,c); sprite(y+32,x+32,p+12,c); }
static const u8 LC[3]={14,15,6};
static void flight_out(void) { u8 j,y,c,i; u8 q=(u8)(step<<1)%64, o=(u8)((u16)(step<<1)/64)%3;
	sprites(); c=o;
	for (j=0;j<3;++j) { if (!(j==0&&q>8)) { y=(u8)(8+j*64-q); four(82,y,P_link,LC[c]); four(82,y,P_linkk,1); } if (++c==3) c=0; }
	for (i=0;i<10;++i) sprite((u8)(ay[i]+8),(u8)ax[i],P_spark,hit[i]?11:15); nomore(); }
static const u8 CC[4]={9,11,8,10};
static u8 ord[NCAR];
static void race_out(void) { u8 i,j,k,y,n; s16 x,hw;
	if (!step) for (i=0;i<NCAR;++i) ord[i]=i;
	for (i=1;i<NCAR;++i) { k=ord[i]; for (j=i;j&&ay[ord[j-1]]>ay[k];--j) ord[j]=ord[j-1]; ord[j]=k; }
	sprites();
	for (n=0;n<7;++n) { i=ord[n]; y=(u8)(56+1900/((u16)ay[i]+13)); hw=(((s16)y-56)*3)>>2; x=152-(((s16)y-56)>>2)+(ax[i]*(hw+4))/64; if (x<16||x>236) continue;
		if (y>100) { sprite(y-32,(u8)x-16,P_car,hit[i]?15:CC[i&3]); } else sprite(y-22,(u8)x-16,P_carf,hit[i]?15:CC[i&3]);
		POLL; }
	nomore(); }
static void crowd_out(void) { u8 i,r=(u8)(step*5)%NFIG, x;
	sprites();
	if (step>=260) { x=step<380?(u8)(255-((step-260)>>1)):195; sprite(92,x,P_walk,11); sprite(92,x,P_walkk,1); }
	for (i=0;i<NFIG;++i) { if ((r%5)!=4) sprite((u8)(128+ay[r]*9-(vy[r]>>2)),(u8)ax[r],P_eyes,15); if (++r==NFIG) r=0; }
	nomore(); }
static const u8 KC[4]={14,15,11,7};
static void battle_out(void) { u8 i; s16 c=cs(yaw), s=sn(yaw), qx,qy,e=-s*4,f=c*4;
	qx=((c<<4)-(-s*15+(-s>>1)))*4; qy=((s<<4)-(c*15+(c>>1)))*4;
	for (i=0;i<32;++i) { dx=(u16)(qx>>8); dy=(u16)(qy>>8); qx+=e; qy+=f; dy<<=4; rx=px; ry=pz<<4; ray(); ck+=rdep; if (!(i&3)) POLL; }
	sprites(); for (i=0;i<8;++i) sprite((u8)(30+((ay[i]>>6)&63)),(u8)(ax[i]>>4),P_kit0,hit[i]?11:KC[i&3]); nomore(); }
static void bar(void) { u8 i=(u8)(step*12/STEPS[scn]),j; va=(0x0100+((u16)(25+(i>>1))<<3)+2)|0x4000; b8[0]=(i&1)?0xFF:0xF0; vput(); ++va; vput(); va+=0x1FFF; b8[0]=0xB1; vput(); ++va; vput(); }
static void scene_out(u8 k) { if (k==0) flight_out(); else if (k==1) race_out(); else if (k==2) crowd_out(); else battle_out(); bar(); }
static COLD void logotype(void) { u8 r,c,k; u16 i=0,a; for (r=1;r<4;++r) for (c=10;c<22;++c) { a=((u16)r<<8)+((u16)c<<3); va=a|0x4000; for (k=0;k<8;++k,++va) { b8[0]=logo[i++]; vput(); } va=(0x2000+a)|0x4000; b8[0]=0xB1; for (k=0;k<8;++k,++va) vput(); } }
static COLD void title(void) { hush(); draw(bgtn,bgtc); logotype(); mid(32,"EMULATION BENCHMARKS",0xF1); mid(160,NAME1,0xF1); mid(171,"YOU ARE BEING MEASURED",0x91); say(183,1,"VERSION 3",0xE1); tune_of(0,200); show(); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static COLD void result(void) { u8 i,y;
	hush(); va=0x8182; vaddr(); nosprites(); fill(0,0,6144); fill(0x2000,0x81,6144); fill(0x2200,0x11,5120);
	mid(14,"YOU HAVE BEEN MEASURED",0xB1); say(32,3,"SCENE    GAME FPS  LOWEST",0xE1);
	for (i=0,y=46;i<4;++i,y+=12) { say(y,3,NAME[i],0xF1); number(y,19,fps[i],1,0xF1); number(y,27,low[i],0,0xF1); }
	mid(97,"SPEED = 4200/SECONDS",0xB1); mid(112,"THAT IS ALL OF YOU.",0x91); say(128,3,"SAME RUN CHECK",0xF1); hex(128,18,ch); hex(128,22,ck);
	if (ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT&0xFFFF)) mid(142,"AS IT SHOULD BE",0x91); else mid(142,"NOT AS IT SHOULD BE",0x91);
	mid(159,"PURMARK EMULATION BENCHMARKS",0xE1); mid(172,NAME1 ", VERSION 3",0xE1); show(); }
void main(void) { hush(); names(); copy(0x3800,spat,SPATN); run(); }
