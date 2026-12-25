/* PurMark for the Nintendo Entertainment System with the MMC3 chip in the cartridge: four scenes that always play the same. It uses the hardware only, no library.
   The lower part of every scene is made of 88 lines that each have their own place and pictures (start.s counts the time from line to line), and the recording plays all the time. */
#ifndef PART
#define PART -1
#endif
#define VERSION 3
#define COLD __attribute__((noinline,minsize)) /* runs before or after a scene: short instead of fast */
typedef unsigned char u8; typedef signed char s8; typedef unsigned u16; typedef int s16; typedef unsigned long u32;
#define P(a) (*(volatile u8*)(a))
/* 0xA000 to 0xBFFF is a window: each scene has its own 8 KB of program and tables there, the pages with letters too */
#define O0 __attribute__((section(".o0")))
#define O1 __attribute__((section(".o1")))
#define O2 __attribute__((section(".o2")))
#define O3 __attribute__((section(".o3")))
#define O4 __attribute__((section(".o4")))
#define F0 __attribute__((section(".o0c"),noinline))
#define F1 __attribute__((section(".o1c"),noinline))
#define F2 __attribute__((section(".o2c"),noinline))
#define F3 __attribute__((section(".o3c"),noinline))
#define F4 __attribute__((section(".o4c"),noinline,minsize))
#define HIGH __attribute__((section(".high"),noinline)) /* the other fixed 8 KB */
#define BANK_O 40
#include "assets.h"
#include "load.h"
#define SLOT 630
#define SETUP 28
#define PICS 600
/* start.s */
extern u8 oam[256]; extern u8 line_x[512],line_p[88],line_b[88],pics[2048],q_hi[],q_lo[],q_w[],q_h[],q_t[];
#define FAST __attribute__((section(".zp.bss")))
#define Z extern volatile u8 FAST
extern volatile u16 FAST tick,shown; Z ready,set_,ctrl,ctrl_top,x_top[2],bank_top[6],latch,line0,line1,off_,idle[3],song,bang,q_n,pal_at,pal_v,sp_latch[2],sp_x[2],sp_b[8],l_add;
extern const u8 *volatile FAST hk_x,*volatile FAST hk_p,*volatile FAST hk_b,*FAST l_mx,*FAST l_mp; Z hk_next; extern u16 FAST tx,mid_; extern u8 FAST ty,tt,ta,oat,oleft,rp8,foot_,shape_; extern void (*volatile FAST evt)(void); extern const u8* volatile FAST l_x; extern const u8* volatile FAST l_p; extern const u8* volatile FAST l_b;
extern const u8 row_[256],wide_[256]; void thing(u8 shape),road_things(void),sparks(u8 sheet,u8 a);
void ev_lines(void),ev_split(void),ev_none(void),wait_(void),land_lines(void),neck_lines(void),row_lines(u8 last,u8 n),music_on(void),prg(u8 bank); u16 mulw(u8 a,u8 b); extern volatile u16 FAST r_h,r_g;
#define LOW __attribute__((section(".fast")))
#define sn(a) (sine[(u8)(a)])
#define cs(a) (sine[(u8)((a)+64)])
static inline u8 mulh(u8 a,u8 b) { return mulw(a,b)>>8; }
static s16 smulw(s8 a,u8 b) { if (a<0) return -(s16)mulw(-a,b); return mulw(a,b); }
static u16 rs FAST; static __attribute__((noinline)) u8 rnd(void) { rs^=rs<<7; rs^=rs>>9; rs^=rs<<8; return (u8)rs; }
static COLD u16 now(void) { u16 t; do t=tick; while (t!=tick); return t; }
static u8 sc; static u16 pic FAST; static u8 p1 FAST,p3 FAST; /* the picture, and three times that */
static u16 beat_ FAST; static u8 beat FAST,since FAST; /* eight beats a second; since: 0 to 255 between two of them */

/* ---- the memory of the picture */
static COLD void frame(void) { u8 t=tick; while ((u8)tick==t); }
static COLD void blank(void) { frame(); off_=1; P(0x2001)=0; P(0xE000)=0; ctrl=ctrl_top=0xA0; P(0x2000)=0xA0; ready=0; q_n=0; pal_at=0; }
static COLD void at(u16 a) { (void)P(0x2002); P(0x2006)=a>>8; P(0x2006)=a; }
static COLD void fill(u16 a,u16 n,u8 v) { at(a); while (n--) P(0x2007)=v; }
static COLD void put(u16 a,const u8* p,u16 n) { at(a); while (n--) P(0x2007)=*p++; }
static COLD void colours(const u8* p) { u8 i; at(0x3F00); for (i=0;i<32;++i) P(0x2007)=p[i&3?i:0]; }
static COLD void hide(void) { u8 i=0; do oam[i]=0xF8; while (i+=4); }
static COLD void show(void) { off_=0; ready=1; wait_(); }
/* a map of 64 by 18 cells over both pages, moved to the right by some columns */
static COLD void wide(const u8* m,u8 right) { u8 y,x; for (y=0;y<18;++y) for (x=0;x<64;++x) { u8 c=x+right&63; at((c&32?0x2400:0x2000)+((u16)y<<5)+(c&31)); P(0x2007)=m[((u16)y<<6)+x]; } }
/* the 64 pieces of a row stand side by side over both pages; the row below the last line shows its last piece again */
static COLD void rows(void) { u8 k,x,y; for (k=0;k<2;++k) { at((k?0x2400:0x2000)+18*32); for (y=18;y<30;++y) for (x=0;x<32;++x) P(0x2007)=x+(k?32:0); } }
#define PAGE(y) (((y)&0xC0)>>6)
static COLD void lines(void) { u8 k=0; line0=144; line1=232; latch=143; evt=ev_lines; do { line_p[k]=PAGE(144+k); line_x[k]=line_x[k+256]=0; } while (++k<88); hk_x=line_x-144; hk_p=line_p-144; hk_b=line_b-144; hk_next=BANK_O; }
static void turn(void) { hk_x=line_x-144+(set_?256:0); set_^=1; } /* the lines are written: show them with this picture, and write into the others next */
#define PIC_OF(n) (pics+((u16)((n)>>1)<<8)+((n)&1?88:0)) /* sixteen times the banks of 88 lines */
static COLD void sixteen(const u8* p,u8 n) { u8 k,i; for (k=0;k<n;++k) for (i=0;i<88;++i) PIC_OF(k)[i]=*p++; }
static HIGH void far(u8 b,void (*f)(void)) { prg(b); f(); prg(BANK_O+sc); }

/* ---- things in front: 64 sprites of 8 by 16. Where the list starts changes with each picture, so that not always the same ones are missing in a full line */
static void things(void) { oat=(u8)(p1<<6)+(u8)(p1<<2); oleft=64; }
static __attribute__((noinline)) void sprite(u8 x,u8 y,u8 t,u8 a) { u8 o=oat; if (!oleft) return; --oleft; oam[o]=y-1; oam[o+1]=t|1; oam[o+2]=a; oam[o+3]=x; oat=o+4; }
static void things_end(void) { u8 o=oat,n=oleft; while (n) { oam[o]=0xF8; o+=4; --n; } }
/* the small bar at the top: how far the scene is */
static u8 done FAST,done_ FAST;
static __attribute__((noinline)) void bar(u8 sheet,u8 a) { u8 d=done,x; if (++done_==19) { done_=0; done=d+1; } for (x=212;x!=244;x+=8) { u8 n=d>8?8:d; d-=n; sprite(x,12,sheet+(n<<1),a); } }
/* start.s has the fast way for things of which all can be seen; this is for those at the edge: tx, ty, tt, ta, shape_ */
static const u8 COLS[5]={4,3,2,1,3},ROWS[5]={2,2,1,1,1};
void many_slow(void) { u8 c,cols=COLS[shape_],rows=ROWS[shape_],k=tt,q,o=oat,h; s8 d=2; if (ta&64) { d=-2; k+=(u8)(cols<<1)-2; }
	for (;rows;--rows,ty+=16) { u8 t=k; q=tx; h=tx>>8; for (c=cols;c&&oleft;--c) { if (!h&&q<249) { oam[o]=ty; oam[o+1]=t; oam[o+2]=ta; oam[o+3]=q; o+=4; --oleft; } if (q>=248) ++h; q+=8; t+=d; } k+=(u8)(cols<<1); } oat=o; }
#define many(x,y,c,r,t,a) (tx=(x),ty=(y)-1,tt=(t)|1,ta=(a),thing((c)==4?0:(c)==1?3:(c)==2?2:(r)==2?1:4))
#define two(x,y,t,a) many(x,y,2,1,t,a)
/* sparks that fly up and fall; the space that is left in the list is theirs */
u8 kx[SPARKS] LOW,ky[SPARKS] LOW,kl[SPARKS] LOW; s8 kv[SPARKS] LOW,kw[SPARKS] LOW; static u8 kat;
static __attribute__((noinline)) void burst(u8 x,u8 y,u8 n) { u8 k=kat; do { if (++k>=SPARKS) k=0; kx[k]=x; ky[k]=y; kv[k]=(s8)rnd()>>5; kw[k]=-(s8)(8+(rnd()&31)); kl[k]=24+(rnd()&15); } while (--n); kat=k; }

/* ---- who moves */
#define MAX 48
u8 xx[MAX] LOW,yy[MAX] LOW,tattr[MAX] LOW,tbase[MAX] LOW,lift[MAX] LOW; static u8 kind[MAX] LOW,timer[MAX] LOW,hit[MAX] LOW; static s8 vx[MAX] LOW,vy[MAX] LOW; u8 nact FAST; static u16 pos FAST; static u8 heading;

/* FLIGHT: a tower of cats, each out of the mouth of the one below; others that left already; a land of loudspeakers */
static const u8 O0 C_FLIGHT[32]={0x04,0x0F,0x27,0x37, 0x04,0x15,0x27,0x25, 0x04,0x0F,0x17,0x37, 0x04,0x0F,0x0F,0x0F, 0x04,0x0F,0x27,0x37, 0x04,0x0F,0x10,0x30, 0x04,0x0F,0x25,0x35, 0x04,0x16,0x28,0x30};
static const s8 O0 wave_[16]={0,0,1,1,1,1,1,0,0,-1,-1,-1,-1,-1,-1,0}; static const u8 O0 GLOW[8]={0x30,0x37,0x38,0x28,0x27,0x27,0x37,0x37};
static F0 void flight_in(void) { u8 i,y,k; colours(C_FLIGHT); wide(fsky_m,2); rows(); for (k=0;k<2;++k) { at(k?0x27C0:0x23C0); for (i=0;i<64;++i) { u8 x=(i&7)+(k?8:0),r=i>>3; P(0x2007)=r>4?0xAA:r==4?(x>=3&&x<6?0:x==2?1:x==6?4:5)|0xA0:(x>=3&&x<6)?0:x==2?0x11:x==6?0x44:0x55; } }
	lines(); for (k=0;k<LAND_PH;++k) for (i=0;i<88;++i) PIC_OF(k)[i]=B_land+(u8)(k*11)+(i>>3); bank_top[0]=B_t_flight; bank_top[1]=B_t_flight+2; bank_top[2]=B_fsky; heading=0; nact=FLYERS;
	for (i=0;i<nact;++i) { xx[i]=rnd(); yy[i]=30+(rnd()&127); vx[i]=(s8)rnd()>>6; if (!vx[i]) vx[i]=1; vy[i]=(s8)rnd()>>6; kind[i]=i; timer[i]=rnd(); hit[i]=0; } }
static F0 void flight(void) { u8 i,k,b,y; u16 st,a; s8 c; static u8 ph,sq,tw; heading=sn(p1)>>1; pos+=heading>>2; if (!pic) ph=sq=tw=0;
	for (i=0;i<nact;++i) { u8 q=timer[i]+=2; s8 v=vx[i]; xx[i]+=v+wave_[q>>4]; y=yy[i]; if (!(q&2)) y+=vy[i]; if (y<24) vy[i]=1; if (y>176) vy[i]=-1; yy[i]=y; if (hit[i]) { --hit[i]; continue; } k=i+1; if (k==nact) k=0; b=xx[i]-xx[k]+14; if (b<28) { b=y-yy[k]+12; if (b<24) { vx[i]=vx[k]; vx[k]=v; hit[i]=16; if (!(rnd()&3)) { bang=1; burst(xx[i]+4,y+8,5); } } } }
	things(); bar(F_BAR0,3); { u8 t=sn(p3); s8 f=(s8)t>>5; k=(u8)(f+4)>>1; if (k>4) k=4; many(112+((s8)t>>2),150+(sn((u8)(p1<<1))>>4),4,2,HERO0+(k<<4),0); }
	for (i=0;i<nact;++i) { u8 n=kind[i],h=hit[i]&2?3:n&3?n&1:2; if (n<3) { u8 t=(timer[i]>>5)&3; many(xx[i],yy[i],3,2,MID0+(t==3?1:t)*12,n); } else { k=(vy[i]<0?2:3)+(hit[i]>>2)&7; two(xx[i],yy[i],FLY0+(k<<2),h); } }
	if (!(p1&3)) burst(120+(sn(p3)>>2),170+(sn((u8)(p1<<1))>>4),1); sparks(F_SPARK0,3); things_end();
	/* the land: x = 128 + c * (line + LAND_B) / LAND_DIV; the next square is the same picture, one place further */ if (p1&1) if (++ph==LAND_PH) { ph=0; ++sq; } c=(s8)(pos>>1)+(sq&1?256/LAND_N:0); k=c<0?-c:c; st=(u16)k*2+mulh(k,65536/LAND_DIV-512); a=st*LAND_B; if (c<0) { st=-st; a=-a; } r_h=a+0x8000; r_g=st; hk_b=PIC_OF(ph)-144; land_lines(); turn();
	if (!(p1&3)) if (++tw==16) tw=0; k=B_tower+45-(u8)(tw+(tw<<1)); bank_top[3]=k; bank_top[4]=k+1; bank_top[5]=k+2; pal_at=0x0B; pal_v=GLOW[since>>5]; x_top[1]=16+(sn((u8)(p1+(p1>>1)))>>4); }

/* RACE: the road is a tongue, and every car is driven by a smaller car */
static const u8 O1 C_RACE[32]={0x04,0x15,0x27,0x25, 0x04,0x0F,0x30,0x1B, 0x04,0x15,0x25,0x37, 0x04,0x15,0x25,0x37, 0x04,0x0F,0x28,0x30, 0x04,0x0F,0x11,0x30, 0x04,0x0F,0x2A,0x30, 0x04,0x15,0x37,0x30};
static F1 void race_in(void) { u8 i,k; u16 n; colours(C_RACE); wide(rsky_m,16); rows(); for (k=0;k<2;++k) { at(k?0x27C0:0x23C0); for (i=0;i<64;++i) P(0x2007)=i>=40?0xAA:i>=32?0xA0:0; }
	{ u8 c0=(EX+16)>>1; for (i=0;i<6;++i) for (k=3;k<6;++k) { /* the squares of the eye */ u8 c=c0+i; u16 a=((c&16)?0x27C0:0x23C0)+((k>>1)<<3)+((c&15)>>1); u8 v; at(a); v=P(0x2007); v=P(0x2007); v|=1<<((k&1)<<2|(c&1)<<1); at(a); P(0x2007)=v; } }
	lines(); bank_top[0]=B_t_race; bank_top[1]=B_t_race+2; bank_top[2]=B_rsky; bank_top[3]=B_rsky+1; sixteen(stripe,16);
	foot_=0; nact=CARS+TEETH; for (i=0;i<nact;++i) { if (i<CARS) { xx[i]=(rnd()&63)-32; yy[i]=i*(128/CARS); tattr[i]=(i&1)+1; tbase[i]=CAR32; } else { xx[i]=(i&1)?99+(rnd()&15):-99-(rnd()&15); yy[i]=(i-CARS)*(128/TEETH); tattr[i]=3|(i&1)<<6; tbase[i]=TOOTH32; } lift[i]=0; vx[i]=0; timer[i]=rnd(); hit[i]=0; } }
static F1 void race(void) { u8 i,k,d; s8 x,e; static s16 mx; static u8 blink; if (!pic) { mx=0; pos=0; mid_=128; } ++pos; k=p1; while (k>=CARS) k-=CARS;
	for (i=0;i<CARS;++i) { timer[i]+=2+(i&3); if (timer[i]&128) { timer[i]&=127; ++yy[i]; } x=xx[i]; if (i!=k) { d=(u8)(yy[k]-yy[i]+6)&127; if (d<12) { e=(s8)xx[k]-x; if (e>-26&&e<26) { x+=e>0?-2:2; if (!hit[i]) { hit[i]=30; bang=2; } } } } if (x>40) x=40; if (x<-40) x=-40; xx[i]=x; if (hit[i]) hit[i]--; }
	k=pos; l_mx=(const u8*)(0xA000+((u16)(k&31)<<8)); l_mp=l_mx+88; hk_x=l_mx-144; hk_p=l_mp-144; hk_next=BANK_ROAD+(k>>5); hk_b=PIC_OF((u8)(pos>>1)&15)-144; rp8=pos>>1;
	things(); bar(R_BAR0,0); d=129-(sn(p3)>>3); { s16 m=mid_-128; mx+=(m-mx)>>3; x=(sn(p3)>>3)+mx; }
	many(112+x,198-(p1>>1&1),4,2,ME0,0); many(116+x+(sn((u8)(p1*5))>>6),192-(p1>>1&1)+(sn((u8)(p1*9))>>6),3,1,ME1,1); many(120+x+(sn((u8)(p1*5-40))>>5),183+(sn((u8)(p1*9-50))>>6),2,1,ME2,2); sprite(124+x+(sn((u8)(p1*5-80))>>4),176+(sn((u8)(p1*9-90))>>5),ME3,0);
	far(hk_next,road_things); if (!(p1&7)) burst(p1&8?116+x:140+x,226,2); sparks(R_SPARK0,0); things_end();
	k=sky_x[(u8)pos]; x_top[1]=k; e=(s8)(k-x_top[0]); d=e>1?0:e==1?1:e<-1?4:e?3:2; ++blink; if (blink>=150) { d=blink<154?5:blink<160?6:blink<164?7:d; if (blink>=164) blink=0; } bank_top[4]=B_eye+(d<<1); bank_top[5]=B_eye+(d<<1)+1; }

/* CROWD: the microphone tells jokes, its stand is the comedian, and one cat is the whole audience */
static const u8 O2 C_CROWD[32]={0x0F,0x07,0x16,0x27, 0x0F,0x03,0x13,0x28, 0x0F,0x00,0x10,0x30, 0x0F,0x15,0x25,0x30, 0x0F,0x15,0x25,0x30, 0x0F,0x19,0x29,0x38, 0x0F,0x0F,0x28,0x30, 0x0F,0x0F,0x10,0x30};
#define SEATS 40 /* 18 far, 12 in the middle, 10 near */
#define PUFFS 14
static u8 syaw[SEATS] LOW,swait[SEATS] LOW,sup[SEATS] LOW,scol[SEATS] LOW,sis[SEATS] LOW,sv[SEATS] LOW; static u8 px_[PUFFS],py_[PUFFS],pl_[PUFFS]; static s8 pv_[PUFFS],pw_[PUFFS]; static u8 pat,shake,open_,next_seat,lx,lt;
static const u8 O2 HOP[16]={0,1,2,2,3,3,3,3,3,2,2,1,1,0,0,0};
static F2 void crowd_in(void) { u8 i,k,x,y; u16 n; colours(C_CROWD); put(0x2000,club_m,18*32); put(0x2400,club_m,18*32); rows(); fill(0x2400+18*32,12*32,63); fill(0x2000+18*32,12*32,63);
	for (k=0;k<2;++k) { at(k?0x27C0:0x23C0); for (i=0;i<64;++i) P(0x2007)=i<32?club_a[i]:i<40?club_a[i]&15|0x50:0x55; }
	lines(); for (k=0;k<88;++k) line_b[k]=B_seats+(k>>3); bank_top[0]=B_t_crowd; bank_top[1]=B_t_crowd+2; bank_top[2]=B_club; bank_top[3]=B_club+1; bank_top[4]=B_club+2; bank_top[5]=B_mic;
	nact=SEATS; for (i=0;i<SEATS;++i) { syaw[i]=(u8)(i*7)&3; swait[i]=rnd()&63; sup[i]=0; sis[i]=255; scol[i]=i<18?i<<1:i<30?(i<28?1+(i-18)*3:33+(i-28)*3):(i-30)<<2; } for (i=0;i<PUFFS;++i) pl_[i]=0; pat=shake=next_seat=0; lx=250; lt=0; 
	/* everybody sits down before the picture comes */ for (i=0;i<SEATS;++i) { u8 w=i<18?2:i<30?3:4,h=i<18?2:i<30?3:6,r=i<18?18:i<30?20:23,v=i<30?syaw[i]:syaw[i]; for (y=0;y<h;++y) { at((scol[i]&32?0x2400:0x2000)+((u16)(r+y)<<5)+(scol[i]&31)); for (x=0;x<w;++x) P(0x2007)=v*w+x; } sis[i]=sv[i]=v; } fill(0x2000+29*32,32,63); fill(0x2400+29*32,32,63); }
static F2 void crowd(void) { u8 i,k,n,o,room=QUOTA; ++pos; o=mouth_[pic>>1]; k=pic>470; 
	if (o>90&&open_<=90) { shake=7; bang=0; k=rnd(); for (i=0;i<SEATS;++i) { k+=93; if (k&64&&!sup[i]) sup[i]=15; } k=pic>470; } if (shake&&!(p1&3)) --shake; if (o>90&&shake<3) shake=3; open_=o;
	/* the audience: looks at the microphone, at each other, at the end at you */
	for (i=0;i<SEATS;++i) { u8 v,u=0; if (!--swait[i]) { u8 r=rnd(); swait[i]=20+(r&63); if (k) syaw[i]=scol[i]<16?2:1; else if (r&64) syaw[i]=scol[i]<14?3:scol[i]<18?2:0; else syaw[i]=r&3; if (!(r&48)) syaw[i]|=4; if (r>250&&!sup[i]) sup[i]=15; u=1; } if (sup[i]) { --sup[i]; u=1; }
		if (u) { u=HOP[sup[i]]; v=syaw[i]; if (i<18) v=(v&3)+(u<<2)+(v&4?16:0); else if (i<30) v=v&4&&!u?16+(v&3):(v&3)+(u<<2); else { if (u>2) u=2; v=v&4&&!u?12+(v&3):(v&3)+(u<<2); } sv[i]=v; } }
	i=next_seat; for (n=SEATS;n;--n) { u8 v=sv[i];
		if (v!=sis[i]) { u8 c,w=i<18?1:i<30?2:4; if (room<w) break; room-=w; sis[i]=v; k=q_n; c=scol[i]; q_hi[k]=(c&32?0x24:0x20)+(i<18?2:2); q_lo[k]=(c&31)+(i<18?64:i<30?128:224); q_w[k]=i<18?2:i<30?3:4; q_h[k]=i<18?2:i<30?3:6; q_t[k]=i<18?v<<1:i<30?(u8)(v<<1)+v:v<<2; q_n=k+1; } if (++i==SEATS) i=0; } next_seat=i;
	{ const u8* w=ripple+(u16)shake*120+(p1&31); l_x=w; l_add=(sn(p1)>>4)-8; row_lines(15,16); l_add=(sn((u8)(p1+90))>>4)-8; row_lines(39,24); l_add=(sn((u8)(p1+180))>>3)-8; row_lines(87,48); turn(); }
	things(); bar(C_BAR0,2);
	/* what comes out of the microphone */ if (o>70&&!(p1&3)) { i=pat; if (++pat==PUFFS) pat=0; px_[i]=120; py_[i]=70; pl_[i]=95; pv_[i]=(s8)rnd()>>2; pw_[i]=-(s8)(rnd()&31)+6; if (o>150) burst(128,76,2); }
	for (i=0;i<PUFFS;++i) { u8 l=pl_[i],s; s8 v; if (!l) continue; pl_[i]=l-1; v=pv_[i]; px_[i]+=(s8)(v+(p1+i<<1&7))>>3; if (px_[i]>244) { pl_[i]=0; continue; } py_[i]+=(s8)(pw_[i]+(p1+i<<1&7))>>3; if (!(l&7)) { pw_[i]+=2; } if (l>84) sprite(px_[i]+4,py_[i],PUFF3,1); else if (l>72||l<10) sprite(px_[i]+4,py_[i],PUFF2,1); else if (l>58||l<22) two(px_[i],py_[i],PUFF1,1); else two(px_[i],py_[i],PUFF0,1); }
	/* the laughter comes late */ if (pic>130) { if (lx>176) { if (p1&1) { --lx; ++lt; } many(lx,170,4,2,LAUGH0+((lt>>2&3)<<4),0); } else many(lx,172-(shake?(p1&4)>>1:0),4,2,LAUGH0+(shake?p1&16:0),0); }
	sparks(C_SPARK0,2); things_end(); bank_top[5]=B_mic+(o>>5); x_top[1]=shake>4?p1&1:0; }

/* BATTLE: the band plays at its own funeral, and everybody on the strings was somebody */
static const u8 O3 C_BATTLE[32]={0x0F,0x00,0x10,0x30, 0x0F,0x15,0x30,0x1B, 0x0F,0x07,0x27,0x30, 0x0F,0x07,0x28,0x30, 0x0F,0x0F,0x27,0x37, 0x0F,0x0F,0x10,0x30, 0x0F,0x0F,0x25,0x35, 0x0F,0x16,0x28,0x30};
static const s8 O3 LANE[7]={-77,-51,-25,0,25,51,77};
static F3 void battle_in(void) { u8 i,k; u16 n; colours(C_BATTLE); for (k=0;k<2;++k) { at(k?0x2400:0x2000); for (n=0;n<18*32;++n) P(0x2007)=band_m[n]; } rows(); for (k=0;k<2;++k) { at(k?0x27C0:0x23C0); for (i=0;i<64;++i) P(0x2007)=i<32?band_a[i]:i<40?band_a[i]&15|0xF0:0xFF; }
	lines(); bank_top[0]=B_t_battle; bank_top[1]=B_t_battle+2; sixteen(fret,16); foot_=2; nact=KITTENS; for (i=0;i<nact;++i) { yy[i]=i*(128/KITTENS); kind[i]=i%7; xx[i]=LANE[i%7]; timer[i]=0; hit[i]=0; vy[i]=0; vx[i]=1+(i&1); lift[i]=0; tbase[i]=KIT32; } }
static F3 void battle(void) { u8 i,k,p8,f=since>>6; pos+=2; p8=pos>>1;
	for (i=0;i<nact;++i) { if (p1&i&1) ++yy[i]; if (timer[i]||vy[i]) { s8 v=vy[i]; timer[i]+=(v+(p1&1))>>1; vy[i]=v-=1; if (timer[i]>200||!timer[i]) { timer[i]=0; vy[i]=0; } } else if (!(rnd()&63)) { vy[i]=9; timer[i]=1; if (!(i&3)) bang=3; }
		/* it jumps to the next string */ if (timer[i]>4) { s8 a=LANE[kind[i]],x=xx[i]; if (x<a-1) x+=2; else if (x>a+1) x-=2; xx[i]=x; } else if (hit[i]) --hit[i]; else { k=i+1; if (k==nact) k=0; if (kind[k]==kind[i]) { u8 d=(u8)(yy[k]-yy[i])&127; if (d<24||d>104) { kind[i]=kind[i]==6?5:kind[i]==0?1:kind[i]+(rnd()&1?1:-1); hit[i]=40; vy[i]=8; timer[i]=1; } } }
		lift[i]=timer[i]; tattr[i]=i%3|((timer[i]>>3)&1)<<6; }
	{ static u16 a; a=(u16)(p1&31)*88; l_x=(const u8*)0xA000+a; a=(u16)((u8)(p1+(p1>>1))&31)*88; l_p=(const u8*)0xA000+32*88+a; hk_b=PIC_OF(p8&15)-144; l_mx=line_x+(set_?256:0); l_mp=line_p; rp8=p8; } far(BANK_ROAD+8,neck_lines); turn();
	things(); bar(BAR0B,3); road_things();
	if (!(beat&3)&&since<34) burst(beat&4?56:200,96,6); if (!(p1&15)) burst(rnd(),200,3); sparks(SPARK0B,3); things_end();
	if (f==0&&beat&1) f=1; f=B_band+(f<<2); bank_top[2]=f; bank_top[3]=f+1; bank_top[4]=f+2; bank_top[5]=f+3; x_top[1]=0; }

/* ---- pages with letters: a line is 12 points high, every second one stands half in one row and half in the next */
static F4 void row_of(u8 x,u8 y,const char* t,u8 first) { at(0x2000+((u16)y<<5)+x); while (*t) P(0x2007)=*t++-32+first; }
static F4 void text(u8 x,u8 y,const char* t) { u8 k=(u8)(y*3)>>1; if (y&1) { row_of(x,k,t,64); row_of(x,k+1,t,128); } else row_of(x,k,t,0); }
static F4 void number(u8 x,u8 y,u16 v,u8 point) { /* ends at x */ char b[8]; u8 n=7,k=0; b[7]=0; do { b[--n]='0'+(u8)(v%10); v/=10; if (++k==point) b[--n]='.'; } while (v||k<=point); text(x-(7-n),y,b+n); }
static F4 void hex(u8 x,u8 y,u32 v) { char b[9]; u8 i=8,d; b[8]=0; while (i) { d=(u8)v&15; b[--i]=d<10?'0'+d:'A'+d-10; v>>=4; } text(x,y,b); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static const u8 O4 C_TITLE[32]={0x0F,0x28,0x27,0x17, 0x0F,0x07,0x27,0x37, 0x0F,0x30,0x04,0x00, 0x0F,0x28,0x07,0x27, 0x0F,0x15,0x25,0x35, 0x0F,0x0F,0x1B,0x30, 0x0F,0x0F,0x1B,0x30, 0x0F,0x0F,0x1B,0x30}; static const u8 O4 C_RESULT[32]={0x0F,0x37,0x37,0x37, 0x0F,0x28,0x28,0x28, 0x0F,0x13,0x13,0x13, 0x0F,0x25,0x15,0x30, 0x0F,0x0F,0x0F,0x0F, 0x0F,0x0F,0x0F,0x0F, 0x0F,0x0F,0x0F,0x0F, 0x0F,0x0F,0x0F,0x0F};
static u32 check; static u16 fps[4]; static u8 low[4]; static u16 due;
#ifdef TIME
static u16 load[4];
#endif
static F4 void title(void) { u8 k; blank(); fill(0x2000,0x800,0); colours(C_TITLE); put(0x2000,logo_m,8*32); put(0x2000+10*32,cat_m,16*32); put(0x23C0,title_a,64); /* the head moves a little to both sides, so it stands in the page beside this one too */ put(0x2400+10*32,cat_m,16*32); put(0x27C0,title_a,64); hide();
	row_of(6,8,"EMULATION BENCHMARKS",0); row_of(5,26,"YOU ARE BEING MEASURED",0); row_of(2,28,"NES",0); row_of(21,28,"VERSION",0); at(0x2000+28*32+29); P(0x2007)='0'+VERSION-32;
	bank_top[0]=B_t_title; bank_top[1]=B_t_title+2; bank_top[2]=B_font; bank_top[3]=B_logo; bank_top[4]=B_logo+1; bank_top[5]=B_dark; for (k=0;k<4;++k) sp_b[k]=B_cat+k; sp_b[4]=B_font; for (k=1;k<4;++k) sp_b[4+k]=B_logo; sp_latch[0]=74; sp_latch[1]=205-74-1; latch=74; evt=ev_split; sp_x[1]=0; x_top[1]=0;
	/* the sample channel goes to its middle slowly, else it knocks */ for (k=0;k<64;k+=2) { frame(); P(0x4011)=k; } P(0x4011)=64; frame(); music_on(); due=now()+(PART<0?240:12);
	for (p1=0;(s16)(now()-due)<0;++p1) { s8 s=sn(p1)>>5,l=sn((u8)(p1*2+30))>>5; u8 y=16; things(); many(EYE_L-12+s+l,EYE_Y+y,3,1,IRIS,1); many(EYE_R-12+s+(sn((u8)(p1*2-20))>>5),EYE_Y+y,3,1,IRIS,1); two(120+s,NOSE_Y+y,NOSE,0); things_end(); sp_x[0]=-s; ready=1; off_=0; wait_(); } }
static F4 void result(void) { u8 i; u32 c=check; blank(); fill(0x2000,0x800,0); colours(C_RESULT); put(0x2000,mouth_m,960); put(0x23C0,result_a,64); hide(); for (i=0;i<3;++i) bank_top[2+i]=B_font+i; bank_top[5]=B_mouth; x_top[1]=0; latch=250; evt=ev_none;
	text(5,2,"YOU HAVE BEEN MEASURED"); text(4,3,"SCENE   NES FPS  LOWEST"); for (i=0;i<4;++i) { text(4,5+i,NAME[i]); number(19,5+i,fps[i],1); number(27,5+i,low[i],0); }
	text(4,10,"FULL SPEED SECONDS"); text(23,10,"41.9"); text(4,11,"YOUR SPEED"); text(15,11,"4193 / SECONDS");
	text(4,13,"SAME RUN CHECK"); hex(19,13,c); text(4,14,c==EXPECT?"AS IT SHOULD BE":"NOT AS IT SHOULD BE"); text(6,15,"THAT IS ALL OF YOU."); text(3,17,"NES"); text(20,17,"VERSION"); number(29,17,VERSION,0);
#ifdef TIME
	for (i=0;i<4;++i) number(10+i*5,16,load[i],0);
#endif
	show(); for (;;) frame(); }
static COLD void scene(u8 n) { u16 start=due,t,from,f; u8 i=0,worst=60; blank(); prg(BANK_O+n); sc=n; rs=n*7919+1; pic=pos=0; x_top[1]=0; set_=0; beat_=0; for (i=0;i<SPARKS;++i) kl[i]=0; i=done=done_=0; hide(); fill(0x2000,0x800,0); if (n==0) flight_in(); else if (n==1) race_in(); else if (n==2) crowd_in(); else battle_in();
	while ((s16)(now()-start)<SETUP); if (PART>=0) start=now()-SETUP; idle[0]=idle[1]=idle[2]=0; ready=0; 
	for (;pic<=PICS;++pic) { if (pic) wait_();
		/* the picture before is on the screen now */ if (pic==2) from=t=shown; else if (pic>2) { if (++i==60) { i=0; f=shown-from; from+=f; f=f>60?3600/f:60; if (f<worst) worst=f; } } if (pic==PICS) break;
		p1=pic; p3=p1+(u8)(p1<<1); beat_+=34; beat=beat_>>8; since=beat_; if (n==0) flight(); else if (n==1) race(); else if (n==2) crowd(); else battle(); ready=1; if (!pic) off_=0; }
	t=shown-t; { u32 q=(u32)(PICS-2)*600/t; fps[n]=q>=599?600:q; } low[n]=worst;
#ifdef TIME
	load[n]=100-((u32)idle[0]|(u32)idle[1]<<8|(u32)idle[2]<<16)/8121;
#endif
	for (i=0;i<nact;++i) { if (n==2) { check=(check<<5|check>>27)^syaw[i]; check=check*31+swait[i]+sup[i]; } else { check=(check<<5|check>>27)^xx[i]; check=check*31+yy[i]; check=(check<<7|check>>25)+(u8)vx[i]+timer[i]; } } for (i=0;i<SPARKS;++i) check=(check<<3|check>>29)+kx[i]+ky[i]; check+=pos; check^=(u32)rs<<16;
	due=start+SLOT; if (PART<0) while ((s16)(now()-due)<0); else due=now()+1; }
int main(void) { u8 k; P(0x4015)=15; off_=1; P(0x2000)=0xA0; prg(BANK_O+4); title(); check=0; if (PART>=0) for (;;) scene(PART); for (k=0;k<4;++k) scene(k); blank(); prg(BANK_O+4); result(); }
