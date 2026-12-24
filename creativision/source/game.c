/* ColecoVision Benchmark and CreatiVision Benchmark: four scenes that always play the same. Both consoles draw with a TMS9918; bios-free apart from the start (see NOTES.md) */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define CONST const
#include "names.h"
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
#define NFLY 10
#define NCAR 6
#define NTREE 8
#define FLOORS 6
#ifdef __CC65__
#define NFIG 18
#define MAXN 18
#pragma bss-name(push,"ZEROPAGE")
#else
#define NFIG 24
#define MAXN 24
#endif
#define NROB 6
extern volatile u16 tick; void poll(void); /* counts pictures; has to be called at least 60 times a second */
#define POLL poll()
#ifdef __CC65__ /* a television of 50 pictures a second */
#define HZ 50
static const u16 STEPS[4]={250,83,250,166}; static const u8 TICKS[4]={2,6,2,3}, SECOND[4]={25,8,25,17};
#define FULL "FULL SPEED SHOWS 25 8 25 16"
#else
#define FULL "FULL SPEED SHOWS 20 6 30 8.5"
static const u16 STEPS[4]={200,60,300,86}; static const u8 TICKS[4]={3,10,2,7}, SECOND[4]={20,6,30,9};
#endif
static void scene_in(u8 k); static void scene_out(u8 k); static void title(void); static void result(void);
#include "sim.h"
/* arguments of the assembler part */
extern u16 va; extern u8 vn; extern const u8* vp; extern u8 b8[8]; extern u8 rh[32], rt[32]; extern u16 dx, dy, rx, ry; extern u8 rdep, rtyp, cl[4], cr[4], cm[4], cg[4], ck8[4], wrow;
#ifdef __CC65__
#pragma zpsym("tick")
#pragma zpsym("va")
#pragma zpsym("vn")
#pragma zpsym("vp")
#pragma zpsym("b8")
#pragma zpsym("dx")
#pragma zpsym("dy")
#pragma zpsym("rx")
#pragma zpsym("ry")
#pragma zpsym("rdep")
#pragma zpsym("rtyp")
#pragma zpsym("cl")
#pragma zpsym("cr")
#pragma zpsym("cm")
#pragma zpsym("cg")
#pragma zpsym("ck8")
#pragma zpsym("wrow")
#endif
void vaddr(void); void vcopy(void); /* vn bytes from vp, 0: 256 */ void vfill(void); /* vn times b8[0] */ void land(void); void roadrow(void); void ray(void); void wallrow(void); void vput(void); /* b8[0] to va */ void note(u8);
extern const u8 font[512], tune[], bass[], spr_ufo[], spr_man[], spr_car[], spr_tree[], spr_rob[], hills[], landp[], landz[96], roadz[48], roadw[48], tiles[], tilec[], wallp[], wallc[], water[16], ph[128];
static void at(u16 a) { va=a|0x4000; vaddr(); }
static void fill(u16 a,u8 v,u16 n) { at(a); b8[0]=v; while (n>=256) { vn=0; vfill(); POLL; at(a+=256); n-=256; } if (n) { vn=(u8)n; vfill(); } }
static void copy(u16 a,const u8* p,u16 n) { while (n) { at(a); vp=p; if (n>=256) { vn=0; n-=256; } else { vn=(u8)n; n=0; } vcopy(); a+=256; p+=256; } }
/* unpacks: 1 to 127: so many bytes follow, 128+n: n times the next byte, 0: end */
static const u8* pp; static void more(u16 a,const u8* p) { u8 n,m; at(a); if (p) pp=p; while ((n=*pp++)!=0) { m=n&127; vn=m; if (n&128) { b8[0]=*pp++; vfill(); } else { vp=pp; vcopy(); pp+=m; } } }
static void hide(void) { fill(0x1B00,208,128); }
static void text(u8 y,u8 x,const char* s,u8 c) { at(0x1800+((u16)y<<5)+x); while (*s) { b8[0]=(*s++-32)|c; vn=1; vfill(); } }
static const u8 INK[4]={0xF1,0xB1,0x71,0x31};
static void letters(void) { u8 z,c; u16 a; for (z=0;z<3;++z) for (c=0;c<4;++c) { a=(u16)z*2048+(u16)c*512; more(a,font); fill(0x2000+a,INK[c],512); } }
static void clear(void) { hide(); fill(0x1800,0,768); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
/* row 0: the name and how far the scene is. signs 0 to 63 of the upper third are letters, 64: empty bar, 65: full bar */
static void hud(u8 k) { static const u8 E0[8]={0,0,255,0,0,255,0,0}; more(0,font); fill(0x2000,0xF1,528); copy(512,E0,8); fill(520,0,2); fill(522,255,4); fill(526,0,2); fill(0x1800,0,32); text(0,1,NAME[k],0); fill(0x1800+12,64,18); }
static void bar(void) { u8 i=(u8)(step*18/STEPS[scn]); at(0x1800+12+i); b8[0]=65; vn=1; vfill(); }
static u8 sp; /* sprites so far */
static void sprite(u8 y,u8 x,u8 p,u8 c) { b8[0]=y-1; b8[1]=x; b8[2]=p<<2; b8[3]=c; vp=b8; vn=4; vcopy(); ++sp; }
static void sprites(void) { at(0x1B00); sp=0; }
static void nomore(void) { if (sp<32) { b8[0]=208; vn=1; vfill(); } }
static void count(u16 a,u8 v,u16 n) { at(a); while (n--) { b8[0]=v++; vn=1; vfill(); if (!(v&31)) at(a+=32); } }
extern u8 rb[128];
#define oz rb
static u16 ea; void landline(void);
static u8 mid[48];
static void landdraw(void) {
#ifdef __CC65__ /* the cartridge is too small for the picture: each line is calculated */
	u8 y,c; for (y=0;y<64;++y) { dx=3072/(y+6); landline(); ea=0x5000+((u16)(y>>3)<<8)+(y&7); for (c=0;c<32;++c) { va=ea; b8[0]=rb[c]; vput(); ea+=8; } POLL; }
#else
	copy(0x1000,landp,2048);
#endif
	}
static void scene_in(u8 k) { u8 i; u16 a; fill(0x1800,0,768); hide(); hud(k);
	if (k<2) { fill(0x0210,0,8); fill(0x2210,0x55,8); fill(0x1820,66,224); fill(0x2800,0x55,1024); fill(0x0800,0,1024); }
	if (k==0) { copy(0x3800,spr_ufo,64); fill(0x1900,0,128); more(0x0C00,hills); fill(0x2C00,0x25,1024); count(0x1980,128,128);
		landdraw(); fill(0x3000,0x23,2048); count(0x1A00,0,256); for (i=0;i<64;++i) oz[i]=99; }
	else if (k==1) { more(0x3800,spr_car); more(0x3980,spr_tree); more(0x0800,hills); fill(0x2800,0x65,1024); fill(0x0C00,0,3072); fill(0x2C00,0x22,3072); count(0x1900,0,512); for (i=0;i<48;++i) mid[i]=128; }
	else if (k==2) { copy(0x3800,spr_man,256); for (i=0;i<3;++i) { a=(u16)i<<11; more(a+528,tiles); more(0x2000+a+528,tilec); } fill(0x1820,66,736); for (i=0;i<6;++i) fill(0x1800+(u16)(i*3+6)*32,67,32); for (a=0;a<2;++a) fill(0x1AC0+a*32,68+(u8)a,32); }
	else { more(0x3800,spr_rob); for (i=0;i<3;++i) { a=(u16)i<<11; more(a+1024,wallp); more(0x2000+a+1024,wallc); fill(a+528,0,8); fill(0x2000+a+528,0x11,8); } fill(0x1820,66,736); } }
static u8 ord[14];
static void sort(u8 n) { u8 i,j,k; for (i=0;i<n;++i) { k=i; for (j=i;j&&ay[ord[j-1]]>ay[k];--j) ord[j]=ord[j-1]; ord[j]=k; } }
static const u8 SIZEP[6]={0,4,8,9,10,11}, SIZEH[6]={32,24,16,12,8,5};
/* a picture in one of six sizes, x: middle, y: foot */
static void sized(s16 x,s16 y,u8 s,u8 p,u8 c) { u8 h=SIZEH[s]; x-=h>>1; y-=h; if (x<0||x>240||y<8||y>190) return; p+=SIZEP[s]; if (s<2) { if (sp>28) return; h=s?12:16; sprite((u8)y,(u8)x,p,c); if (x+h<240) sprite((u8)y,(u8)x+h,p+1,c); sprite((u8)y+h,(u8)x,p+2,c); if (x+h<240) sprite((u8)y+h,(u8)x+h,p+3,c); } else if (sp<32) sprite((u8)y,(u8)x,p,c); }
static const u8 CC[4]={8,5,11,13}, FC[6]={15,11,7,9,13,10};
static void edge(u8 n,u8 v) { b8[0]=v; va=ea|(u16)(n&0xF8)|0x4000; vput(); }
static void flight_out(void) { u8 i,j,r,c; u8 q=(u8)pos;
	for (r=0;r<8;++r) { j=0; for (i=0;i<8;++i) { c=(u8)(landz[(r<<3)+i]+q)&16?0x23:0x3C; b8[i]=c; if (oz[(r<<3)+i]!=c) { oz[(r<<3)+i]=c; j=1; } } if (j) { at(0x3000+((u16)r<<8)); land(); } }
	sprites(); r=(u8)step%NFLY; for (i=0;i<NFLY;++i) { sprite((u8)ay[r],(u8)ax[r],0,hit[r]?8:14); sprite((u8)ay[r],(u8)ax[r],1,(timer[r]&8)?7:11); if (++r==NFLY) r=0; } nomore(); }
static const u8 LP[8]={255,127,63,31,15,7,3,1};
static u8 lof(u8 m,u8 w) { return m<w?0:m-w; } static u8 rof(u8 m,u8 w) { return (u8)(255-m)<w?255:m+w; }
/* new middle of a pair of lines: take the old edges away, draw the new ones */
static void mid2(u8 i,u8 m) { u8 l,w=roadw[i],o=mid[i]; ea=0x0C00+((u16)(i>>2)<<8)+((i&3)<<1); if (o!=m) { edge(lof(o,w),0); edge(rof(o,w),0); edge(o,0); mid[i]=m; } l=lof(m,w); edge(l,LP[l&7]); l=rof(m,w); edge(l,(u8)~LP[l&7]); edge(m,i<20?0x10:0x3C); }
static void race_out(void) { s16 x=128<<5,d=0; u8 i,r,l,m,w,q=(u8)pos;
	for (i=48;i;) { --i; if (!(i&7)) POLL; x+=d; d+=bend>>4; mid2(i,x<0?0:x>255*32?255:(u8)(x>>5)); }
	at(0x2C00); for (r=0;r<12;++r) { for (i=0;i<4;++i) { l=(r<<2)+i; m=mid[l]; w=roadw[l]; cl[i]=m<w?0:(m-w)>>3; cr[i]=(u8)(255-m)<w?31:(m+w)>>3; if (cr[i]==cl[i]) { if (cl[i]) --cl[i]; else ++cr[i]; } w=(u8)(roadz[l]+q); if (!i) POLL; cg[i]=w&32?0x2C:0x23; ck8[i]=w&8?0xEF:0xE8; } roadrow(); }
	POLL; sort(nact); sprites(); for (r=0;r<nact;++r) { i=ord[r]; if (!(r&3)) POLL; w=ay[i]>255?255:(u8)ay[i]; for (l=47;l&&roadz[l]<w;--l); m=roadw[l]; d=(ax[i]*(s16)m)/64; x=(s16)mid[l]+d; w=l>42?0:l>34?1:l>23?2:l>14?3:l>6?4:5; if (l>1) sized(x,96+(l<<1),w,i<NCAR?0:12,i<NCAR?(hit[i]?15:CC[i&3]):12); } nomore(); }
static void crowd_out(void) { u8 i,r=(u8)(step*5)%NFIG; sprites(); for (i=0;i<NFIG;++i) { sprite((u8)((u8)ay[r]*24+33-(u8)vy[r]),(u8)ax[r],(vx[r]<0?4:0)+((timer[r]>>2)&3),FC[(u8)ay[r]]); if (++r==NFIG) r=0; } nomore();
	i=(u8)step&7; vp=water+i; vn=8; at(0x1000+544); vcopy(); }
static void battle_out(void) { u8 i,r,w; s16 c,s,x,y,z,l; c=cs(yaw); s=sn(yaw); { s16 qx,qy; qx=(c<<4)-(-s*15+(-s>>1)); qy=(s<<4)-(c*15+(c>>1)); /* 16 times the direction, minus the half width */
		for (i=0;i<32;++i) { dx=(u16)(qx>>6); dy=(u16)(qy>>6); qx+=-s; qy+=c; rx=px; ry=pz; ray(); rh[i]=ph[rdep]; rt[i]=rtyp; ck+=rdep; if (!(i&3)) POLL; } }
	at(0x1880); for (i=0;i<16;++i) { wrow=i<8?(7-i)<<3:(i-8)<<3; rdep=i<8?0:1; wallrow(); if (!(i&3)) { POLL; at(0x1880+((u16)(i+1)<<5)); } }
	for (i=0;i<NROB;++i) { ord[i]=i; } sprites(); for (r=0;r<NROB;++r) { i=r; x=(ax[i]-(s16)px)>>4; y=(ay[i]-(s16)pz)>>4; if (x>120||x<-120||y>120||y<-120) continue; z=(x*c+y*s)>>7; if (z<8) continue; l=(y*c-x*s)>>7; x=128+l*128/z; if (x<4||x>251) continue; w=(u8)(z>>1); if (ph[w]<rh[(u8)x>>3]) continue; w=z<20?0:z<28?1:z<40?2:z<60?3:z<90?4:5; y=96+(s16)(ph[(u8)(z>>1)]); sized(x,y,w,0,hit[i]?11:(i&1)?8:15); } nomore(); }
static void scene_out(u8 k) { if (k==0) flight_out(); else if (k==1) race_out(); else if (k==2) crowd_out(); else battle_out(); bar(); }
static void music(u8 t) { u8 i=t&31; note(0x80|tune[i*2]); note(tune[i*2+1]); note(0xA0|bass[(i>>2)*2]); note(bass[(i>>2)*2+1]); note(0x94); note(0xB6); note(0xE4|(i&1)); note(i&3?0xFF:0xF9); }
static u8 beat, lastb; void sound(void) { u8 b=(u8)(tick>>3); if (b!=lastb&&beat) { lastb=b; music(b); } else if (beat&&((u8)tick&7)==3) note(0xFF); }
static void hush(void) { beat=0; note(0x9F); note(0xBF); note(0xDF); note(0xFF); }
static void digits(u8 y,u8 x,u16 v,u8 point,u8 c) { u8 n=0,b[7]; do { b[n++]=(u8)(v%10)+16; v/=10; if (point&&n==1) b[n++]=14; } while (v||(point&&n<3)); at(0x1800+((u16)y<<5)+x-n); while (n) { b8[0]=b[--n]|c; vn=1; vfill(); } }
static void hex(u8 y,u8 x,u16 v) { u8 i,k; at(0x1800+((u16)y<<5)+x); for (i=0;i<4;++i) { k=(u8)(v>>12); v<<=4; b8[0]=(k<10?16+k:23+k)|64; vn=1; vfill(); } }
static void title(void) { hush(); clear(); letters(); text(3,2,NAME1,64); text(5,2,"BENCHMARK",64); text(9,2,"FOUR SCENES OF 10 SECONDS.",0); text(11,2,"IT PLAYS BY ITSELF,",0); text(13,2,"NOTHING TO PRESS.",0); text(16,2,"TAKE THE TIME WITH A WATCH",128); text(18,2,"FROM FLIGHT TO THE RESULTS.",128); text(21,2,"VERSION 1",192); beat=1; }
static void result(void) { u8 i; hush(); clear(); letters(); text(1,2,NAME1,64); text(1,2+sizeof(NAME1),"BENCHMARK 1",64); text(3,2,"SCENE     GAME FPS   LOWEST",128); for (i=0;i<4;++i) { text(5+i*2,2,NAME[i],0); digits(5+i*2,20,fps[i],1,0); digits(5+i*2,29,low[i],0,0); }
#ifdef TIME
	for (i=0;i<4;++i) digits(13,6+i*7,busy[i]*100/((u16)TICKS[i]*(STEPS[i]/10))/10,0,192);
#else
	text(13,2,FULL,192);
#endif
	text(15,2,"SPEED IN PER CENT = 4200 /",0); text(17,2,"SECONDS FROM FLIGHT TO HERE",0); text(19,2,"SAME RUN CHECK",128); hex(19,18,ch); hex(19,22,ck);
	if (ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT&0xFFFF)) text(21,2,"AS IT SHOULD BE",192); else text(21,2,"NOT AS IT SHOULD BE",64); }
void main(void) { hush(); run(); }
