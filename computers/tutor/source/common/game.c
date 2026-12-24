/* ColecoVision Benchmark and CreatiVision Benchmark: four scenes that always play the same. Both consoles draw with a TMS9918; bios-free apart from the start (see NOTES.md) */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define CONST const
#ifdef GCC4
#define COLD __attribute__((noinline))
#define ZP __attribute__((section(".pad")))
#elif defined(CRV) /* llvm-mos */
#define COLD __attribute__((noinline,minsize)) /* runs before or after a scene: short instead of fast */
#define ZP __attribute__((section(".zp.bss")))
#else /* SDCC */
#define COLD
#define ZP
#endif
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
#define NFLY 16 /* 32 sprites: more the picture chip hasn't got */
#define NCAR 12
#define NTREE 12
#define FLOORS 6
#define NFIG 30
#define MAXN 30
#define NROB 12
extern ZP volatile u16 tick; void poll(void); /* counts pictures; has to be called at least 60 times a second */
#define POLL poll()
#ifdef PAL /* 50 pictures a second */
#define HZ 50
static const u16 STEPS[4]={250,83,500,100}; static const u8 TICKS[4]={2,6,1,5}, SECOND[4]={25,8,50,10};
#define FULL "FULL SPEED SHOWS 25 8 50 10"
#elif defined(SPEEDS) /* names.h of the computer says it */
#elif defined(CRV)
#define HZ 50
static const u16 STEPS[4]={250,100,500,166}; static const u8 TICKS[4]={2,5,1,3}, SECOND[4]={25,10,50,17};
#define FULL "FULL SPEED SHOWS 25 10 50 16"
#else
#define FULL "FULL SPEED SHOWS 30 7 60 10"
static const u16 STEPS[4]={300,75,600,100}; static const u8 TICKS[4]={2,8,1,6}, SECOND[4]={30,8,60,10};
#endif
static COLD void scene_in(u8 k); static void scene_out(u8 k); static COLD void title(void); static COLD void result(void);
extern u8 rb[128];
#include "sim.h"
/* arguments of the assembler part */
extern ZP u16 va; extern ZP u8 vn; extern ZP const u8* vp; extern ZP u8 b8[8]; extern u8 rh[32], rt[32]; extern ZP u16 dx, dy, rx, ry; extern ZP u8 rdep, rtyp, cl[4], cr[4], cm[4], cg[4], ck8[4], wrow;      
void vaddr(void); void vcopy(void); /* vn bytes from vp, 0: 256 */ void vfill(void); /* vn times b8[0] */ void land(void); void roadrow(void); void ray(void); void wallrow(void); void vput(void); /* b8[0] to va */ void note(u8);
extern const u8 font[512], tune[], bass[], spr_ufo[], spr_man[], spr_car[], spr_tree[], spr_rob[], hills[], landp[], landz[96], roadz[48], roadw[48], tiles[], tilec[], wallp[], wallc[], water[16], ph[128];
static void at(u16 a) { va=a|0x4000; vaddr(); }
static COLD void fill(u16 a,u8 v,u16 n) { at(a); b8[0]=v; while (n>=256) { vn=0; vfill(); POLL; at(a+=256); n-=256; } if (n) { vn=(u8)n; vfill(); } }
static COLD void copy(u16 a,const u8* p,u16 n) { while (n) { at(a); vp=p; if (n>=256) { vn=0; n-=256; } else { vn=(u8)n; n=0; } vcopy(); a+=256; p+=256; } }
/* unpacks: 1 to 127: so many bytes follow, 128+n: n times the next byte, 0: end */
static const u8* pp; static COLD void more(u16 a,const u8* p) { u8 n,m; at(a); if (p) pp=p; while ((n=*pp++)!=0) { m=n&127; vn=m; if (n&128) { b8[0]=*pp++; vfill(); } else { vp=pp; vcopy(); pp+=m; } } }
static COLD void hide(void) { fill(0x1B00,208,128); }
static COLD void text(u8 y,u8 x,const char* s,u8 c) { at(0x1800+((u16)y<<5)+x); while (*s) { b8[0]=(*s++-32)|c; vn=1; vfill(); } }
static const u8 INK[4]={0xF1,0xB1,0x71,0x31};
static COLD void letters(void) { u8 z,c; u16 a; for (z=0;z<3;++z) for (c=0;c<4;++c) { a=(u16)z*2048+(u16)c*512; more(a,font); fill(0x2000+a,INK[c],512); } }
static COLD void clear(void) { hide(); fill(0x1800,0,768); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
/* row 0: the name and how far the scene is. signs 0 to 63 of the upper third are letters, 64: empty bar, 65: full bar */
static COLD void hud(u8 k) { static const u8 E0[8]={0,0,255,0,0,255,0,0}; more(0,font); fill(0x2000,0xF1,528); copy(512,E0,8); fill(520,0,2); fill(522,255,4); fill(526,0,2); fill(0x1800,0,32); text(0,1,NAME[k],0); fill(0x1800+12,64,18); }
static void bar(void) { u8 i=(u8)(step*18/STEPS[scn]); at(0x1800+12+i); b8[0]=65; vn=1; vfill(); }
static u8 sp; /* sprites so far */
#ifndef CRV
void out4(void);
#define vcopy4 out4()
#else
#define vcopy4 vp=b8; vn=4; vcopy()
#endif
static void sprite(u8 y,u8 x,u8 p,u8 c) { b8[0]=y-1; b8[1]=x; b8[2]=p<<2; b8[3]=c; vcopy4; ++sp; }
static void sprites(void) { at(0x1B00); sp=0; }
static void nomore(void) { if (sp<32) { b8[0]=208; vn=1; vfill(); } }
static COLD void count(u16 a,u8 v,u16 n) { at(a); while (n--) { b8[0]=v++; vn=1; vfill(); if (!(v&31)) at(a+=32); } }
#define oz rb
static u16 ea; void landline(void);
#ifdef CRV
static u8 mid[48];
#else
extern u8 mid[48];
#endif
static COLD void landdraw(void) {
#if defined(CRV) || defined(SMALLROM) /* the cartridge is too small for the picture: each line is calculated */
	u8 y,c; for (y=0;y<64;++y) { dx=3072/(y+6); landline(); ea=0x5000+((u16)(y>>3)<<8)+(y&7); for (c=0;c<32;++c) { va=ea; b8[0]=rb[c]; vput(); ea+=8; } POLL; }
#else
	copy(0x1000,landp,2048);
#endif
	}
static COLD void scene_in(u8 k) { u8 i; u16 a; va=0x8182; vaddr(); /* dark until all is ready */ fill(0x1800,0,768); hide(); hud(k);
	if (k<2) { fill(0x0210,0,8); fill(0x2210,0x55,8); fill(0x1820,66,224); fill(0x2800,0x55,1024); fill(0x0800,0,1024); }
	if (k==0) { copy(0x3800,spr_ufo,64); fill(0x1900,0,128); more(0x0C00,hills); fill(0x2C00,0x25,1024); count(0x1980,128,128);
		landdraw(); fill(0x3000,0x23,2048); count(0x1A00,0,256); for (i=0;i<64;++i) oz[i]=99; }
	else if (k==1) { more(0x3800,spr_car); more(0x3980,spr_tree); more(0x0800,hills); fill(0x2800,0x65,1024); fill(0x0C00,0,3072); fill(0x2C00,0x22,3072); count(0x1900,0,512); for (i=0;i<48;++i) mid[i]=128; }
	else if (k==2) { copy(0x3800,spr_man,256); for (i=0;i<3;++i) { a=(u16)i<<11; more(a+528,tiles); more(0x2000+a+528,tilec); } fill(0x1820,66,736); for (i=0;i<6;++i) fill(0x1800+(u16)(i*3+6)*32,67,32); for (a=0;a<2;++a) fill(0x1AC0+a*32,68+(u8)a,32); }
	else { more(0x3800,spr_rob); for (i=0;i<3;++i) { a=(u16)i<<11; more(a+1024,wallp); more(0x2000+a+1024,wallc); fill(a+528,0,8); fill(0x2000+a+528,0x11,8); } fill(0x1820,66,736); }
	scene_out(k); va=0x81C2; vaddr(); }
static u8 ord[24];
#define far (rb+96)
static void sort(u8 n) { u8 i,j,k,w; s16 a; if (!step) for (i=0;i<n;++i) ord[i]=i; for (i=0;i<n;++i) { a=ay[i]; far[i]=a>255?255:(u8)a; } for (i=1;i<n;++i) { k=ord[i]; w=far[k]; for (j=i;j&&far[ord[j-1]]>w;--j) ord[j]=ord[j-1]; ord[j]=k; } }
static const u8 SIZEP[6]={0,4,8,9,10,11}, SIZEH[6]={32,24,16,12,8,5};
/* a picture in one of six sizes, x: middle, y: foot */
static void sized(s16 x,s16 y,u8 s,u8 p,u8 c) { u8 h=SIZEH[s]; x-=h>>1; y-=h; if (x<0||x>240||y<8||y>190) return; p+=SIZEP[s]; if (s<2) { if (sp>28) return; h=s?12:16; sprite((u8)y,(u8)x,p,c); if (x+h<240) sprite((u8)y,(u8)x+h,p+1,c); sprite((u8)y+h,(u8)x,p+2,c); if (x+h<240) sprite((u8)y+h,(u8)x+h,p+3,c); } else if (sp<32) sprite((u8)y,(u8)x,p,c); }
static const u8 CC[4]={8,5,11,13};
const u8 FC[6]={15,11,7,9,13,10};
static void edge(u8 n,u8 v) { b8[0]=v; va=ea|(u16)(n&0xF8)|0x4000; vput(); }
#ifndef CRV
u8 landcol(u8,u8); void hillrow(u8,u8); void flysprites(u8); void crowdsprites(u8);
#endif
static void flight_out(void) { u8 i,r,q=(u8)pos;
#ifdef CRV
	u8 c,j;
	for (r=0;r<8;++r) { j=0; for (i=0;i<8;++i) { c=(u8)(landz[(r<<3)+i]+q)&16?0x23:0x3C; b8[i]=c; if (oz[(r<<3)+i]!=c) { oz[(r<<3)+i]=c; j=1; } } if (j) { at(0x3000+((u16)r<<8)); land(); } }
	/* the hills go by, whole signs at a time */
	c=128; for (r=0;r<4;++r) { q=(u8)step>>3; for (i=0;i<32;++i) rb[64+i]=c+((q+i)&31); c+=32; at(0x1980+((u16)r<<5)); vp=rb+64; vn=32; vcopy(); }
#else
	for (r=0;r<8;++r) if (landcol(r<<3,q)) { at(0x3000+((u16)r<<8)); land(); }
	i=(u8)step+16; /* one row a step: they go by sign by sign */ r=i&7; if (r<4) { r<<=5; at(0x1980+r); hillrow(i>>3,128+r); } if (!step) for (r=0;r<128;r+=32) { at(0x1980+r); hillrow(2,128+r); }
	sprites(); flysprites((u8)step%NFLY);
#endif
#ifdef CRV
	sprites(); r=(u8)step%NFLY; for (i=0;i<NFLY;++i) { sprite((u8)ay[r],(u8)ax[r],0,hit[r]?8:14); sprite((u8)ay[r],(u8)ax[r],1,(timer[r]&8)?7:11); if (++r==NFLY) r=0; } 
#endif
	}
#ifdef CRV
static const u8 LP[8]={255,127,63,31,15,7,3,1};
static u8 lof(u8 m,u8 w) { return m<w?0:m-w; } static u8 rof(u8 m,u8 w) { return (u8)(255-m)<w?255:m+w; }
/* new middle of a pair of lines: take the old edges away, draw the new ones */
static void mid2(u8 i,u8 m) { u8 l,w=roadw[i],o=mid[i]; ea=0x0C00+((u16)(i>>2)<<8)+((i&3)<<1); if (o!=m) { edge(lof(o,w),0); edge(rof(o,w),0); edge(o,0); mid[i]=m; } l=lof(m,w); edge(l,LP[l&7]); l=rof(m,w); edge(l,(u8)~LP[l&7]); edge(m,i<20?0x10:0x3C); }
#else
void mid2(u8,u8); void rowprep(u8,u8); void roadmid(s16);
#endif
static void race_out(void) { s16 x=128<<5,d=0; u8 i,r,l,m,w,q=(u8)pos;
	
#ifndef CRV
	roadmid(bend>>4);
#else
	{ s16 e=bend>>4; for (i=48;i;) { --i; if (!(i&7)) POLL; x+=d; d+=e; mid2(i,x<0?0:x>255*32?255:(u8)(x>>5)); } }
#endif
	at(0x2C00); for (r=0;r<12;++r) {
#ifndef CRV
	rowprep(r<<2,q); POLL;
#else
	for (i=0;i<4;++i) { l=(r<<2)+i; m=mid[l]; w=roadw[l]; cl[i]=m<w?0:(m-w)>>3; cr[i]=(u8)(255-m)<w?31:(m+w)>>3; if (cr[i]==cl[i]) { if (cl[i]) --cl[i]; else ++cr[i]; } w=(u8)(roadz[l]+q); if (!i) POLL; cg[i]=w&32?0x2C:0x23; ck8[i]=w&8?0xEF:0xE8; }
#endif
	roadrow(); }
	POLL; sort(nact); l=47; sprites(); for (r=0;r<nact;++r) { i=ord[r]; if (!(r&3)) POLL; w=far[i]; while (l&&roadz[l]<w) --l; m=roadw[l]; d=(ax[i]*(s16)m)/64; x=(s16)mid[l]+d; w=l>42?0:l>34?1:l>23?2:l>14?3:l>6?4:5; if (l>1) sized(x,96+(l<<1),w,i<NCAR?0:12,i<NCAR?(hit[i]?15:CC[i&3]):12); } nomore(); }
const u8 FY[6]={33,57,81,105,129,153};
static void crowd_out(void) { u8 i,r=(u8)(step*5)%NFIG; sprites();
#ifndef CRV
	crowdsprites(r); sp=NFIG;
#else
	for (i=0;i<NFIG;++i) { sprite((u8)(FY[(u8)ay[r]]-(u8)vy[r]),(u8)ax[r],(vx[r]<0?4:0)+((timer[r]>>2)&3),FC[(u8)ay[r]]); if (++r==NFIG) r=0; }
#endif
	nomore();
	i=(u8)step&7; vp=water+i; vn=8; at(0x1000+544); vcopy(); }
static void battle_out(void) { u8 i,r,w; s16 c,s,x,y,z,l; c=cs(yaw); s=sn(yaw); { s16 qx,qy,e=-s*4,f=c*4; qx=((c<<4)-(-s*15+(-s>>1)))*4; qy=((s<<4)-(c*15+(c>>1)))*4; /* 64 times the direction, minus the half width */
		for (i=0;i<32;++i) { dx=(u16)(qx>>8); dy=(u16)(qy>>8); qx+=e; qy+=f; dy<<=4; rx=px; ry=pz<<4; ray(); rh[i]=ph[rdep]; rt[i]=rtyp; ck+=rdep; if (!(i&3)) POLL; } }
	at(0x1840); for (i=0;i<20;++i) { wrow=i<10?(9-i)<<3:(i-10)<<3; rdep=i<10?0:1; wallrow(); if (!(i&3)) { POLL; at(0x1840+((u16)(i+1)<<5)); } }
	sprites(); for (r=0;r<NROB;++r) { i=r; x=(ax[i]-(s16)px)>>4; y=(ay[i]-(s16)pz)>>4; if (x>120||x<-120||y>120||y<-120) continue; z=(x*c+y*s)>>7; if (z<8) continue; l=(y*c-x*s)>>7; x=128+l*128/z; if (x<4||x>251) continue; w=(u8)(z>>1); if (ph[w]<rh[(u8)x>>3]) continue; w=z<20?0:z<28?1:z<40?2:z<60?3:z<90?4:5; y=96+(s16)(ph[(u8)(z>>1)]); sized(x,y,w,0,hit[i]?11:(i&1)?8:15); } nomore(); }
static void scene_out(u8 k) { if (k==0) flight_out(); else if (k==1) race_out(); else if (k==2) crowd_out(); else battle_out(); bar(); }
static COLD void music(u8 t) { u8 i=t&31; note(0x80|tune[i*2]); note(tune[i*2+1]); note(0xA0|bass[(i>>2)*2]); note(bass[(i>>2)*2+1]); note(0x94); note(0xB6); note(0xE4|(i&1)); note(i&3?0xFF:0xF9); }
static u8 beat, lastb; void sound(void) { u8 b=(u8)(tick>>3); if (b!=lastb&&beat) { lastb=b; music(b); } else if (beat&&((u8)tick&7)==3) note(0xFF); }
static COLD void hush(void) { beat=0; note(0x9F); note(0xBF); note(0xDF); note(0xFF); }
static COLD void digits(u8 y,u8 x,u16 v,u8 point,u8 c) { u8 n=0,b[7]; do { b[n++]=(u8)(v%10)+16; v/=10; if (point&&n==1) b[n++]=14; } while (v||(point&&n<3)); at(0x1800+((u16)y<<5)+x-n); while (n) { b8[0]=b[--n]|c; vn=1; vfill(); } }
static COLD void hex(u8 y,u8 x,u16 v) { u8 i,k; at(0x1800+((u16)y<<5)+x); for (i=0;i<4;++i) { k=(u8)(v>>12); v<<=4; b8[0]=(k<10?16+k:23+k)|64; vn=1; vfill(); } }
static COLD void title(void) { hush(); clear(); letters(); text(3,2,NAME1,64); text(5,2,"BENCHMARK",64); text(9,2,"FOUR SCENES OF 10 SECONDS.",0); text(11,2,"IT PLAYS BY ITSELF,",0); text(13,2,"NOTHING TO PRESS.",0); text(16,2,"TAKE THE TIME WITH A WATCH",128); text(18,2,"FROM FLIGHT TO THE RESULTS.",128); text(21,2,"VERSION 1",192); beat=1; }
static COLD void result(void) { u8 i; hush(); clear(); letters(); text(1,2,NAME1,64); text(1,2+sizeof(NAME1),"BENCHMARK 1",64); text(3,2,"SCENE     GAME FPS   LOWEST",128); for (i=0;i<4;++i) { text(5+i*2,2,NAME[i],0); digits(5+i*2,20,fps[i],1,0); digits(5+i*2,29,low[i],0,0); }
#ifdef TIME
	for (i=0;i<4;++i) digits(13,6+i*7,busy[i]*100/((u16)TICKS[i]*(STEPS[i]/10))/10,0,192);
#else
	text(13,2,FULL,192);
#endif
	text(15,2,"SPEED IN PER CENT = 4200 /",0); text(17,2,"SECONDS FROM FLIGHT TO HERE",0); text(19,2,"SAME RUN CHECK",128); hex(19,18,ch); hex(19,22,ck);
	if (ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT&0xFFFF)) text(21,2,"AS IT SHOULD BE",192); else text(21,2,"NOT AS IT SHOULD BE",64); }
void main(void) { hush(); run(); }
