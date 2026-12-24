/* NES Benchmark: four scenes that always play the same, for the Nintendo Entertainment System with the MMC3 chip in the cartridge. It uses the hardware only, no library.
   FLIGHT and RACE move every line of the picture by itself (start.s counts the time from line to line), BATTLE looks for the walls of a maze with one ray for each column. */
#ifndef PART
#define PART -1
#endif
#define VERSION 1
#ifndef LEVEL
#define LEVEL 1
#endif
#define COLD __attribute__((noinline,minsize)) /* runs before or after a scene: short instead of fast */
typedef unsigned char u8; typedef signed char s8; typedef unsigned u16; typedef int s16; typedef unsigned long u32;
#define P(a) (*(volatile u8*)(a))
#include "assets.h"
static const u32 EXPECT[2]={0xDB4F3913,0x7AABB96A};
#define SLOT 630
#define SETUP 28
/* start.s */
extern u8 oam[256]; extern u8 line_x[512],line_p[512],line_b[512],walls[512];
#define Z extern volatile u8 __attribute__((section(".zp.bss")))
extern volatile u16 __attribute__((section(".zp.bss"))) tick,shown; Z hold,every,ready,set_,ctrl,ctrl_top,x_top[2],bank_top[6],mode,latch,latch2,line0,line1,x_mid[2],p_mid,bank_mid[3],off_,bar_at,bar_hi,bar_t,send_n,send_from,send_col,idle[3],song,bang;
extern void (*volatile __attribute__((section(".zp.bss"))) evt)(void); void ev_lines(void),ev_half(void),ev_status(void),ev_crowd(void); u16 mulw(u8 a,u8 b); void wait_(void); void land_lines(void),road_lines(void),road_pairs(void); extern volatile u16 __attribute__((section(".zp.bss"))) r_h,r_g; Z r_o[3],r_s,r_b[2],r_p; extern u8 deep[88]; extern u8 __attribute__((section(".zp.bss"))) c_sx[2],c_sz[2],c_dx[2],c_dz[2]; void part_x(u8 f),part_z(u8 f); extern u8 __attribute__((section(".zp.bss"))) c_ix,c_iz,c_cell; u8 ray(void);
#define FAST __attribute__((section(".zp.bss")))
#define LOW __attribute__((section(".fast")))
#define sn(a) (sine[(u8)(a)])
#define cs(a) (sine[(u8)((a)+64)])
static inline u8 mulh(u8 a,u8 b) { return mulw(a,b)>>8; }
static s8 smul(s8 a,u8 b) { /* a*b/128 */ u8 q; if (a<0) { q=mulh((u8)-a<<1,b); return -(s8)q; } return mulh((u8)a<<1,b); }
static s16 smulw(s8 a,u8 b) { if (a<0) return -(s16)mulw(-a,b); return mulw(a,b); }
static u16 rs FAST; static __attribute__((noinline)) u8 rnd(void) { rs^=rs<<7; rs^=rs>>9; rs^=rs<<8; return (u8)rs; }
static COLD u16 now(void) { u16 t; do t=tick; while (t!=tick); return t; }
static u8 lev,sc; static u16 pic FAST; static u8 p1 FAST,p3 FAST; /* the picture, and three times that */

/* ---- the memory of the picture */
static COLD void frame(void) { u8 t=tick; while ((u8)tick==t); }
static COLD void blank(void) { frame(); off_=1; P(0x2001)=0; P(0xE000)=0; ctrl=ctrl_top=0xA0; P(0x2000)=0xA0; bar_at=0; send_n=0; ready=0; hold=0; every=1; }
static COLD void at(u16 a) { (void)P(0x2002); P(0x2006)=a>>8; P(0x2006)=a; }
static COLD void fill(u16 a,u16 n,u8 v) { at(a); while (n--) P(0x2007)=v; }
static COLD void colours(const u8* p) { u8 i; at(0x3F00); for (i=0;i<32;++i) P(0x2007)=p[i&3?i:0]; }
static COLD void hide(void) { u8 i=0; do oam[i]=0xF8; while (i+=4); }
static COLD void show(void) { off_=0; ready=1; wait_(); }

/* ---- things in front: 64 sprites of 8 by 16. Where the list starts changes with each picture, so that not always the same ones are missing in a full line */
static u8 oat FAST,oleft FAST;
static void things(void) { oat=(u8)(p1<<6)+(u8)(p1<<2); oleft=64; }
static __attribute__((noinline)) void sprite(u8 x,u8 y,u8 t,u8 a) { u8 o=oat; if (!oleft) return; --oleft; oam[o]=y-1; oam[o+1]=t|1; oam[o+2]=a; oam[o+3]=x; oat=o+4; }
static void things_end(void) { u8 o=oat,n=oleft; while (n) { oam[o]=0xF8; o+=4; --n; } }
static void two(u8 x,u8 y,u8 t,u8 a) { if (a&64) { sprite(x,y,t+2,a); sprite(x+8,y,t,a); } else { sprite(x,y,t,a); sprite(x+8,y,t+2,a); } }
/* the usual case first: all of it can be seen */
static void many(s16 x,u8 y,u8 cols,u8 rows,u8 t,u8 a) { u8 c,k,q,o,h=(u16)x>>8; s8 d=2; if (h==255&&(u8)x<232) return; if (a&64) { d=-2; t+=(u8)(cols<<1)-2; } --y; t|=1; o=oat;
	for (;rows;--rows,y+=16) { q=x; k=t; if (!h&&q<224) { for (c=cols;c&&oleft;--c) { oam[o]=y; oam[o+1]=k; oam[o+2]=a; oam[o+3]=q; o+=4; --oleft; q+=8; k+=d; } } else { u8 e=h; for (c=cols;c&&oleft;--c) { if (!e&&q<249) { oam[o]=y; oam[o+1]=k; oam[o+2]=a; oam[o+3]=q; o+=4; --oleft; } if (q>=248) ++e; q+=8; k+=d; } } t+=(u8)(cols<<1); } oat=o; }
/* a thing in one of six sizes: 32 24 16 12 8 5 points, its box in columns and rows, and where it starts on the sheet */
static const u8 COLS[6]={4,3,2,2,1,1},ROWS[6]={2,2,1,1,1,1},FROM[6]={0,16,28,32,36,38};
static void sized(u8 s,u8 sheet,s16 x,u8 foot,u8 a) { u8 c=COLS[s],r=ROWS[s]; many(x-(c<<2),foot-(r<<4),c,r,sheet+FROM[s],a); }

/* ---- the line at the bottom: name of the scene and how far it is */
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"}; static const u16 PICS[2][4]={{600,600,600,150},{600,300,600,120}}; static const u8 TICKS[2][4]={{1,1,1,4},{1,2,1,5}};
static u8 bar_n; static u16 bar_e;
static COLD void status(void) { u8 k,i; const char* s; for (k=0;k<2;++k) { at((k?0x2400:0x2000)+27*32+2); s=NAME[sc]; while (*s) P(0x2007)=*s++-32; at((k?0x2400:0x2000)+27*32+16); for (i=0;i<12;++i) P(0x2007)=bar_tiles[0]; } bar_n=0; bar_e=0; }
static void bar(void) { u16 n=PICS[lev][sc]; bar_e+=96; if (bar_e>=n&&bar_n<96) { bar_e-=n; bar_hi=0x23; bar_t=bar_tiles[(bar_n&7)+1]; bar_at=0x60+16+(bar_n>>3); ++bar_n; } }

/* ---- who moves */
#define MAX 40
static s16 ax[MAX] LOW,ay[MAX] LOW; static s8 vx[MAX] LOW,vy[MAX] LOW; static u8 xx[MAX] LOW,yy[MAX] LOW; /* the places in the first three scenes, one byte each */ static u8 kind[MAX] LOW,timer[MAX] LOW,hit[MAX] LOW; static u8 nact FAST; static u16 pos FAST,px FAST,pz FAST,yaw FAST; static u8 heading;
static COLD void attributes(u8 edge,u8 land) { /* colours: sky, from the middle of this line of areas on the land, writing below */ u8 k,i; for (k=0;k<2;++k) { at(k?0x27C0:0x23C0); for (i=0;i<8;++i) { u8 n=8,v=i<edge?0:i==edge?land&0xF0:i<6?land:i==6?0xF0|land&15:0xFF; do P(0x2007)=v; while (--n); } } }
static COLD void sky(u8 row) { u8 k,x,y; const u8* p; for (k=0;k<2;++k) for (y=0;y<14;++y) { at((k?0x2400:0x2000)+((u16)(row+y)<<5)); p=sky_m+((u16)y<<6)+(k<<5); for (x=0;x<32;++x) P(0x2007)=p[x]; } for (x=0;x<4;++x) bank_top[2+x]=B_sky+x; }
static COLD void lines(u8 from,u8 to) { u8 k; line0=from; line1=to+1; latch=from-1; evt=ev_lines; mode=0x80; for (k=0;k<2;++k) { u16 o=k?256:0; line_x[o+to]=0; line_p[o+to]=(to&0xC0)>>6; line_b[o+to]=B_status; } }
/* the 64 pieces of a row stand side by side over both pages */
static COLD void rows(u8 from,u8 to) { u8 k,x; for (k=0;k<2;++k) for (;;) { u8 y; for (y=from;y<=to;++y) { at((k?0x2400:0x2000)+((u16)y<<5)); for (x=0;x<32;++x) P(0x2007)=x+(k?32:0); } break; } }
#define PAGE(y) (((y)&0xC0)>>6)

/* FLIGHT: land from here to the hills, ten to fourteen others in the air, snow */
static const u8 C_FLIGHT[32]={0x21,0x30,0x1A,0x19, 0x12,0x29,0x1A,0x38, 0x21,0x11,0x1A,0x30, 0x0F,0x0F,0x30,0x16, 0x21,0x01,0x10,0x16, 0x21,0x02,0x31,0x27, 0x21,0x04,0x25,0x30, 0x21,0x30,0x30,0x30};
static const s8 wave_[16]={0,0,1,1,1,1,1,0,0,-1,-1,-1,-1,-1,-1,0}; static u8 top_; static u8 sx_[64],sy_[64];
static COLD void flight_in(void) { u8 i,y,r; top_=lev?112:144; colours(C_FLIGHT); sky(lev?0:4); rows(lev?14:18,lev?24:25); attributes(lev?3:4,0x55); lines(top_,lev?200:208); bank_top[0]=B_t_flight; bank_top[1]=B_t_flight+2; for (r=0;r<2;++r) for (y=top_;y<line1-1;++y) line_p[y+(r?256:0)]=PAGE(y)|0; heading=0; nact=lev?14:9; for (i=0;i<64;++i) { sx_[i]=rnd(); sy_[i]=16+(rnd()&127); }
	for (i=0;i<nact;++i) { xx[i]=rnd(); yy[i]=20+(rnd()&127); vx[i]=(s8)rnd()>>6; if (!vx[i]) vx[i]=1; vy[i]=(s8)rnd()>>6; kind[i]=rnd(); timer[i]=rnd(); hit[i]=0; } }
static void flight(void) { u8 i,k,b,y,n; u16 a,st; s8 c; heading=sn(p1)>>1; pos+=heading>>2;
	for (i=0;i<nact;++i) { u8 q=timer[i]+=2; s8 v=vx[i]; xx[i]+=v+wave_[q>>4]; y=yy[i]; if (!(q&2)) y+=vy[i]; if (y<16) vy[i]=1; if (y>160) vy[i]=-1; yy[i]=y; if (hit[i]) { --hit[i]; continue; } k=i+1; if (k==nact) k=0; b=xx[i]-xx[k]+14; if (b<28) { b=y-yy[k]+12; if (b<24) { vx[i]=vx[k]; vx[k]=v; hit[i]=16; if (!(rnd()&3)) bang=1; } } }
	things(); { u8 t=sn(p3); s8 f=(s8)t>>5; k=(u8)(f+4)>>1; if (k>4) k=4; many(112+((s8)t>>2),128+(sn((u8)(p1<<1))>>4),4,2,SHIP0+(k<<4),hit[0]&2?1:0); }
	for (i=0;i<nact;++i) { u8 h=hit[i]&2?2:kind[i]&1; if (kind[i]&2) two(xx[i],yy[i],UFO,h); else { k=timer[i]>>4; two(xx[i],yy[i],FOE0+(u8)(((k&7)>4?8-(k&7):k&7)<<2),h|((k&7)>4?64:0)); } }
	{ static const u8 VX[4]={1,2,3,4}; for (i=0;oleft;++i) { u8 a=sx_[i]-VX[i&3],o=oat; sx_[i]=a; oam[o+3]=a; a=sy_[i]; if ((u8)(p1+i)&1) a+=1+(i&3); if (a>200) a=16; sy_[i]=a; oam[o]=a; oam[o+1]=FLAKE|1; oam[o+2]=3|32; oat=o+4; --oleft; } }
	things_end();
	/* the land: x = 128 + c * (line + B) / DIV */ c=(s8)(pos>>1); k=c<0?-c:c; if (lev) { st=(u16)k*2+mulh(k,(u8)(65536/LAND_DIV2)); a=st<<3; } else { st=(u16)k*3+mulh(k,(u8)(65536/LAND_DIV1)); a=(st<<4)-(st<<1); } if (c<0) { st=-st; a=-a; } r_h=a+0x8000; r_g=st; k=(u8)(p1>>1)&7; b=(u8)(k<<3); if (lev) b+=(u8)(k<<1)+k+B_land2; else b+=B_land1; r_b[0]=b; land_lines();
	x_top[1]=(pic>>2)+(pos>>4); }

/* RACE: a road that bends, every line new */
static const u8 C_RACE[32]={0x21,0x30,0x19,0x18, 0x30,0x19,0x29,0x00, 0x21,0x11,0x1A,0x30, 0x0F,0x0F,0x30,0x16, 0x21,0x07,0x16,0x20, 0x21,0x01,0x11,0x30, 0x21,0x0B,0x27,0x30, 0x21,0x07,0x1A,0x2A};
static s16 bend;
static COLD void race_in(void) { u8 i; colours(C_RACE); sky(0); rows(14,24); attributes(3,0x55); lines(112,200); bank_top[0]=B_t_race; bank_top[1]=B_t_race+2; pos=0; for (i=0;i<88;++i) deep[i]=lev?deep2[i]:deep1[i];
	nact=lev?30:15; for (i=0;i<nact;++i) { if (i<(lev?12:7)) { kind[i]=0; xx[i]=(rnd()&63)-32; yy[i]=i*(lev?21:36); vy[i]=1; } else { kind[i]=1; xx[i]=(i&1)?76+(rnd()&31):-76-(rnd()&31); yy[i]=i*(lev?14:23); vy[i]=0; } vx[i]=0; timer[i]=rnd(); hit[i]=0; } }
/* places on the road: 0 to 255 in steps of 4 */
static void race_move(void) { u8 i,k,d,n=lev?12:7; s8 x,e; pos+=3; bend=(s16)sn(pos>>4)+(sn(pos>>3)>>1); k=(u8)pic%n; for (i=0;i<n;++i) { timer[i]+=2+(i&3); if (timer[i]&64) { timer[i]&=63; ++yy[i]; } x=xx[i]; if (i!=k) { d=yy[k]-yy[i]+6; if (d<12) { e=(s8)xx[k]-x; if (e>-26&&e<26) { x+=e>0?-2:2; if (!hit[i]) { hit[i]=30; bang=2; } } } } if (x>40) x=40; if (x<-40) x=-40; xx[i]=x; if (hit[i]) hit[i]--; } }
static void race(void) { u8 i,k,s,z,p8=pos>>2,p2=pos>>1; s16 x; const u8 *xl=line_x+(set_?0:256),*pl=line_p+(set_?0:256); race_move(); if (lev) race_move();
	r_h=0; r_g=lev?bend>>2:bend; r_s=bend<0?255:0; r_o[0]=r_o[2]=0; r_o[1]=128; r_b[0]=B_road+10; r_b[1]=B_road+21; r_p=p2; if (lev) road_lines(); else road_pairs();
	things(); sized(0,CAR32,128+(sn(p3)>>3),198,0);
	{ static u8 head[8],next[MAX]; for (k=0;k<8;++k) head[k]=255; for (i=0;i<nact;++i) { z=yy[i]-p8; if (z<5) continue; k=z>>5; next[i]=head[k]; head[k]=i; }
	for (k=0;k<8;++k) for (i=head[k];i<128;i=next[i]) { u8 q,w,r,o; z=yy[i]-p8; if (lev) { r=row2[z]; w=wide2[z]; } else { r=row1[z]; w=wide1[z]; } if (!r) continue; o=r+112; x=smulw(xx[i],w); x=(x<<2)>>8; if (kind[i]) x+=x>>2; x-=xl[o]; /* the picture of the road starts at 0 to 511, more than 383 means left of 0 */ if (!(pl[o]&4)) x+=256; else if (xl[o]>=128) x+=512;
		if (x<-16||x>271) continue; q=w>92?0:w>66?1:w>44?2:w>32?3:w>18?4:5; sized(q,kind[i]?TREE32:CAR32,x,o,kind[i]?3|(i&2)<<5:i&1?1:2); } }
	things_end(); x_top[1]=(pos>>5)+(xl[112]>>2); }

/* CROWD: figures on four floors, water that moves in waves */
static const u8 C_CROWD[32]={0x11,0x30,0x21,0x19, 0x11,0x2A,0x17,0x27, 0x11,0x30,0x21,0x02, 0x0F,0x0F,0x30,0x16, 0x11,0x07,0x27,0x30, 0x11,0x0C,0x2A,0x30, 0x11,0x04,0x25,0x30, 0x11,0x11,0x31,0x30};
static COLD void crowd_in(void) { u8 i,k,x,y; colours(C_CROWD); sky(0); for (k=0;k<2;++k) { fill((k?0x2400:0x2000)+6*32,18*32,0); at((k?0x2400:0x2000)+6*32); for (y=0;y<16;++y) for (x=0;x<32;++x) P(0x2007)=floors_m[((u16)y<<5)+x]; for (y=0;y<4;++y) { at((k?0x2400:0x2000)+((u16)(22+y)<<5)); for (x=0;x<32;++x) P(0x2007)=y*4+(x&3); } } attributes(1,0x55); for (k=0;k<2;++k) { at((k?0x27C0:0x23C0)+40); for (i=0;i<8;++i) P(0x2007)=0xA5; for (i=0;i<8;++i) P(0x2007)=0xFA; }
	lines(176,208); for (k=176;k<208;++k) line_p[k]=line_p[k+256]=PAGE(k); latch=47; latch2=127; evt=ev_crowd; bank_mid[0]=B_floors; bank_top[0]=B_t_crowd; bank_top[1]=B_t_crowd+2; pos=0; p_mid=PAGE(48);
	nact=lev?28:20; for (i=0;i<nact;++i) { xx[i]=rnd(); yy[i]=16+(rnd()&63); vx[i]=(s8)rnd()>>6; if (!vx[i]) vx[i]=2; vy[i]=0; kind[i]=i&3; timer[i]=rnd(); hit[i]=0; } }
static const u8 FLOOR[4]={82,114,146,178}; static const u8 PART_[4]={0,4,2,6}; /* speed up and down in eighths of a point */
static void crowd(void) { u8 i,k,l,y,q,b; s16 d; ++pos; things();
	{ u8 e=PART_[p1&3],near=(u8)((p1&7)<<2); for (i=0;i<nact;++i) { s8 v=vy[i]; xx[i]+=vx[i]; if (v<60) vy[i]=v+=2; y=yy[i]+(s8)(v+e>>3); l=FLOOR[kind[i]]; if (y>l&&y<220) { y=l; vy[i]=-(s8)(18+(rnd()&31)); } yy[i]=y; ++timer[i]; if (hit[i]) { hit[i]--; continue; } k=i+4+near; while (k>=nact) k-=nact; for (l=lev?2:1;l;--l) { if (k!=i&&!hit[k]) { q=xx[k]-xx[i]+12; if (q<24) { q=yy[k]-y+12; if (q<24) { s8 t=vx[i]; vx[i]=vx[k]; vx[k]=t; hit[i]=hit[k]=15; if (!(k&7)) bang=3; break; } } } if (++k==nact) k=0; } } }
	for (i=0;i<nact;++i) { l=hit[i]>8?1:timer[i]>>2&3; two(xx[i],yy[i]-15,CRIT0+(u8)(l<<2),(i&3?i&3:0)|(vx[i]<0?64:0)); }
	q=0; b=pos; for (i=0;oleft&&i<12;++i,q+=20,b+=21) sprite(b,24+(sn((u8)(p3+q))>>3)+(i&3)*6,CRYS0+((u8)(p1+i)>>1&6),3);
	things_end();
	{ u8* x=line_x+(set_?0:256); u8* o=line_b+(set_?0:256); u8 b=B_water+((u8)pos>>3&3),q=(u8)(pos<<1)+(u8)pos; for (y=176;y<208;++y) { x[y]=(u8)pos+(sn(q)>>5); o[y]=b; q+=14; } }
	x_top[1]=pos>>2; }

/* BATTLE: through a maze, one ray for each column of 8 points (level 1) or 4 (level 2) */
static const u8 C_BATTLE[32]={0x0F,0x27,0x17,0x00, 0x0F,0x27,0x17,0x00, 0x0F,0x27,0x17,0x00, 0x0F,0x0F,0x30,0x16, 0x0F,0x00,0x10,0x27, 0x0F,0x06,0x16,0x30, 0x0F,0x11,0x31,0x30, 0x0F,0x16,0x27,0x30};
static s8 fan[56]; static u8 flat[56]; static u8 turn,buf; static u8 hh[56],sh[56]; static u16 seen;
#define wall(x,y) maze[(u8)((y)<<4|(x))]
static COLD void battle_in(void) { u8 k,x,y; colours(C_BATTLE); attributes(0,0); mode=0; bank_top[0]=B_wall_up; bank_top[1]=B_wall_up+2; for (k=0;k<4;++k) bank_top[2+k]=B_t_battle+k; bank_mid[0]=B_wall_low; bank_mid[1]=B_wall_low+2; bank_mid[2]=B_status; latch=95; latch2=112; evt=ev_half; x_top[0]=x_top[1]=0;
	px=0x180; pz=0x180; yaw=0; turn=0; buf=0; seen=0; for (k=0;k<56;++k) { fan[k]=lev?fan2[k]:k<28?fan1[k]:0; flat[k]=lev?flat2[k]:k<28?flat1[k]:0; } nact=lev?18:15; for (k=0;k<nact;++k) { hit[k]=0; timer[k]=0; vx[k]=vy[k]=0; kind[k]=0; ax[k]=ay[k]=0; if (k<(lev?12:9)) { do { x=1+(rnd()&7); y=1+(rnd()&7); } while (wall(x,y)||x+y<5); /* where the way goes */ ax[k]=x<<8|128; ay[k]=y<<8|128; timer[k]=rnd()&0xC0; } } }
static u8 go(u16* x,u16* y,u8 a,u8 s) { s16 m=70; s16 dx=cs(a)>>s,dy=sn(a)>>s; u16 n; u8 t=0; n=*x+dx+(dx>2?m:dx<-2?-m:0); if (wall(n>>8,*y>>8)) t=1; else *x+=dx; n=*y+dy+(dy>2?m:dy<-2?-m:0); if (wall(*x>>8,n>>8)) t=1; else *y+=dy; return t; }
static __attribute__((noinline)) void battle(void) { u8 i,k,a=yaw>>1,n=lev?12:9; s16 d; if (turn) { --turn; yaw=yaw+16&511; } else if (go(&px,&pz,a,1)) { yaw=yaw+16&0x180; a=yaw>>1; turn=wall((px+sn(a)*3)>>8,(pz-cs(a)*3)>>8)?8:24; if (wall((px-sn(a)*3)>>8,(pz+cs(a)*3)>>8)==0) turn=8; }
	for (i=0;i<nact;++i) { if (i<n) { if (go((u16*)&ax[i],(u16*)&ay[i],timer[i],3)) timer[i]=rnd()&0xC0; if (hit[i]) { hit[i]--; continue; } d=ax[i]-px; if (d>700||d<-700) continue; d=ay[i]-pz; if (d>700||d<-700) continue; hit[i]=16; bang=4; for (k=n;k<nact;++k) if (!timer[k]) { ax[k]=ax[i]; ay[k]=ay[i]; vx[k]=(s8)rnd()>>2; vy[k]=(s8)rnd()>>2; timer[k]=8+(rnd()&7); kind[k]=rnd()&63; if (rnd()<30) break; } } else if (timer[i]) { timer[i]--; ax[i]+=vx[i]; ay[i]+=vy[i]; } } }
static u8 ci FAST,cn FAST,cfx FAST,cfz FAST,cc0 FAST,clast FAST,cl FAST,ch FAST,cm FAST,cq FAST; /* one byte at a time: the compiler's code for 16 bits is slow here */
static __attribute__((noinline)) void cast(void) { cn=lev?56:28; cc0=(u8)((pz>>8)<<4)|(u8)(px>>8); cfx=px; cfz=pz; clast=9;
	for (ci=0;ci!=cn;++ci) { u8 l,j,h,a; { u16 q=yaw+fan[ci]; cl=q; ch=q>>8&1; } l=cl; if (l>128) l=-l; c_dx[0]=delta_l[l]; c_dx[1]=delta_h[l]; l=128-l; c_dz[0]=delta_l[l]; c_dz[1]=delta_h[l]; c_cell=cc0;
		if (ch?(cl&128):!(cl&128)) { c_ix=1; if (cfx) part_x(-cfx); else { c_sx[0]=c_dx[0]; c_sx[1]=c_dx[1]; } } else { c_ix=-1; if (cfx) part_x(cfx); else c_sx[0]=c_sx[1]=0; }
		if (!ch) { c_iz=16; if (cfz) part_z(-cfz); else { c_sz[0]=c_dz[0]; c_sz[1]=c_dz[1]; } } else { c_iz=-16; if (cfz) part_z(cfz); else c_sz[0]=c_sz[1]=0; }
		cm=ray(); a=cl>>1; if (ch) a|=128; if (cm) { l=c_sz[0]; h=c_sz[1]; a+=64; cq=cfx; } else { l=c_sx[0]; h=c_sx[1]; cq=cfz; } ch=a&128; a=((u8*)sine)[a]; if (ch) a=-a;
		/* where on the wall: a joint between two stones at every quarter */ if (h<4) { cl=l=(u8)(h<<6)|l>>2; j=(u8)(mulh(l,a)<<3); l=log_[l]; if (h) l-=80; else { l=log_[cm?c_sz[0]:c_sx[0]]; l=l<128?0:l-128; } } else { cl=l=(u8)(h<<4)|l>>4; j=(u8)(mulh(l,a)<<5); l=h<16?log_[l]-32:160; }
		if (ch) j=cq-j; else j+=cq; j&=0xC0; h=flat[ci]; l=l>h?l-h:0; l=high[l]; hh[ci]=l; h=cm<<1; if (j!=clast&&l>7) ++h; sh[ci]=h; clast=j; seen=(seen<<1)+l+j; } }
static const u8 FAR_[8]={3,3,2,2,2,1,1,0};
static __attribute__((noinline)) void draw(void) { u8 i,r,o=0; for (i=0;i<28;++i) { u8 l,m,s,t,q,e,g; const u8 *p,*b; if (lev) { l=hh[i*2]; m=hh[i*2+1]; s=sh[i*2]; t=sh[i*2+1]; } else { l=m=hh[i]; s=sh[i]; t=s&2; } p=level_of+((u16)l<<3); b=level_of+((u16)m<<3); q=4+s*4+t; e=36+((s>>1)|(t&2))*25; u8* w=walls+(buf?256:0);
		if (l==m) { for (r=0;r<8;++r) { u8 x=p[r]; w[o]=x==4?(r&1?q+16:q):x?e+(u8)(x<<2)+(u8)(x<<1):FAR_[r]; ++o; } } else
		for (r=0;r<8;++r) { u8 x=p[r],y=b[r]; if (x==4&&y==4) g=r&1?q+16:q; else if (!(x|y)) g=FAR_[r]; else g=e+(x<<2)+x+y; w[o]=g; ++o; } } }
static __attribute__((noinline)) void seen_things(void) { u8 i,j,n=0,s,f; s16 x,y,z,l; static u8 ord[MAX]; static s16 dz[MAX],dl[MAX]; s8 c=cs(yaw>>1),e=sn(yaw>>1); things();
	for (i=0;i<nact;++i) { if (i>=(lev?12:9)&&!timer[i]) continue; x=(ax[i]-(s16)px)>>4; y=(ay[i]-(s16)pz)>>4; if (x>120||x<-120||y>120||y<-120) continue; { u8 xa=x<0?-x:x,ya=y<0?-y:y; s16 u=smulw(c,xa),v=smulw(e,ya); z=((x<0?-u:u)+(y<0?-v:v))>>7; if (z<10) continue; u=smulw(e,xa); v=smulw(c,ya); l=((y<0?-v:v)-(x<0?-u:u))>>4; } dz[i]=z; dl[i]=l; for (j=n;j&&dz[ord[j-1]]>z;--j) ord[j]=ord[j-1]; ord[j]=i; ++n; }
	for (j=0;j<n;++j) { u16 q; i=ord[j]; z=dz[i]; l=dl[i]; q=l<0?-l:l; if (q>z*8) continue; q=(u8)((mulw(q,side_[(u8)z])<<1)>>8); if (q>111) continue; x=l<0?128-(s16)q:128+(s16)q; f=(u8)(x-16)>>3; if (lev) f=(u8)(x-16)>>2; q=high_[(u8)z]; if (q+3<hh[f]) continue; f=q>62?62:q; if (i<(lev?12:9)) { s=z<22?0:z<32?1:z<48?2:z<66?3:z<92?4:5; sized(s,ROBOT32,x,96+f,hit[i]>10&&hit[i]&1?1:0); } else { y=mulh(kind[i],up_[(u8)z]); if (y>f) y=f; y=96+f-y; if (z<40) two(x-8,y-16,SPARK16,3); else sprite(x-4,y-16,SPARK8,3); } }
	things_end(); }

/* ---- pages with letters: a line is 12 points high, every second one stands half in one row and half in the next */
static COLD void row_of(u8 x,u8 y,const char* t,u8 first) { at(0x2000+((u16)y<<5)+x); while (*t) P(0x2007)=*t++-32+first; }
static COLD void text(u8 x,u8 y,const char* t) { u8 k=(u8)(y*3)>>1; if (y&1) { row_of(x,k,t,64); row_of(x,k+1,t,128); } else row_of(x,k,t,0); }
static COLD void number(u8 x,u8 y,u16 v,u8 point) { /* ends at x */ char b[8]; u8 n=7,k=0; b[7]=0; do { b[--n]='0'+(u8)(v%10); v/=10; if (++k==point) b[--n]='.'; } while (v||k<=point); text(x-(7-n),y,b+n); }
static COLD void hex(u8 x,u8 y,u32 v) { char b[9]; u8 i=8,d; b[8]=0; while (i) { d=(u8)v&15; b[--i]=d<10?'0'+d:'A'+d-10; v>>=4; } text(x,y,b); }
static COLD void big(u8 x,u8 y,u8 from,u8 n) { for (;n;--n,++from,x+=2) { u8 t=193+from*4; u16 a=0x2000+((u16)y<<5)+x; at(a); P(0x2007)=t; P(0x2007)=t+1; at(a+32); P(0x2007)=t+2; P(0x2007)=t+3; } }
static const u8 C_PAGE[32]={0x0C,0x30,0x30,0x30, 0x0C,0x28,0x28,0x28, 0x0C,0x2B,0x2B,0x2B, 0x0C,0x21,0x21,0x21};
static COLD void page(const u8* a) { u8 k; blank(); fill(0x2000,0x800,0); colours(C_PAGE); at(0x23C0); for (k=0;k<64;++k) P(0x2007)=a[k>>2&14]*0x05|a[k>>2&14|1]*0x50; hide(); mode=0x80; bank_top[0]=bank_top[1]=B_t_crowd; for (k=0;k<4;++k) bank_top[2+k]=B_font+k; x_top[0]=x_top[1]=0; latch=250; evt=ev_status; }
static COLD u8 pad(void) { u8 i,v=0; P(0x4016)=1; P(0x4016)=0; for (i=0;i<8;++i) v=v<<1|(P(0x4016)&3?1:0); return v; } /* A B SELECT START UP DOWN LEFT RIGHT */
static u8 pad_old; static COLD u8 pressed(void) { u8 v=pad(),n=v&~pad_old; pad_old=v; return n; }
static u32 check; static u16 fps[4]; static u8 low[4];
#ifdef TIME
static u16 load[4];
#endif
static COLD void scene(u8 n) { u16 start=now(),t,from,f; u8 i=0,worst=60,per=60/TICKS[lev][n]; blank(); sc=n; rs=n*7919+1; pic=0; pos=px=pz=seen=0; x_top[1]=0; set_=0; song=0; hide(); fill(0x2000,0x800,0); if (n==0) flight_in(); else if (n==1) race_in(); else if (n==2) crowd_in(); else battle_in(); status(); song=n>1?2:1;
	while (now()-start<SETUP); if (PART>=0) start=now()-SETUP; idle[0]=idle[1]=idle[2]=0; every=TICKS[lev][n]; if (n==3) every+=3; /* until the second picture is ready too */ off_=0;
	for (;pic<=PICS[lev][n];++pic) { u8 later=n==3&&pic; if (!later) wait_(); else { battle(); cast(); draw(); /* the last picture is sent and shown in the meantime */ wait_(); }
		/* the picture before is on the screen now */ if (pic==1) every=TICKS[lev][n]; else if (pic==2) from=t=shown; else if (pic) { if (++i==per) { i=0; f=shown-from; from+=f; f=f>60?3600/f:60; if (f<worst) worst=f; } } if (pic==PICS[lev][n]) break;
		bar(); p1=pic; p3=p1+(u8)(p1<<1); if (n==0) flight(); else if (n==1) race(); else if (n==2) crowd(); else { if (!pic) { battle(); cast(); draw(); } ctrl_top=ctrl^1; send_from=buf; send_col=0; send_n=28; buf^=1; seen_things(); } ready=1; }
	t=shown-t; { u32 q=(u32)(PICS[lev][n]-2)*600/t; fps[n]=q>=per*10-1?per*10:q; } worst=(u16)worst*per/60; low[n]=worst>per?per:worst;
#ifdef TIME
	load[n]=100-((u32)idle[0]|(u32)idle[1]<<8|(u32)idle[2]<<16)/8121;
#endif
	for (i=0;i<nact;++i) { check=(check<<5|check>>27)^(n<3?xx[i]:(u16)ax[i]); check=check*31+(n<3?yy[i]:(u16)ay[i]); check=(check<<7|check>>25)+(u8)vx[i]+timer[i]; } check+=px; check^=(u32)pz<<8; check+=pos; check+=(u32)seen<<16;
	song=0; while (now()-start<SLOT); }
static COLD void title(void) { static const u8 A[16]={0,1,1,0,0,0,3,3,3,1,1,2,2,2,0,0}; u8 p; u16 t; page(A); big(13,2,0,3); big(7,4,3,9); text(2,5,"FOUR SCENES OF 10 SECONDS."); text(2,6,"IT PLAYS BY ITSELF, NOTHING"); text(2,7,"TO PRESS."); text(2,9,"TAKE THE TIME WITH A WATCH"); text(2,10,"FROM THE FIRST SCENE TO THE"); text(2,11,"RESULTS."); text(12,12,"LEVEL"); number(19,12,lev+1,0); text(4,13,"LEFT AND RIGHT CHANGE IT"); text(2,15,"VERSION"); number(11,15,VERSION,0); show(); pad_old=0xFF;
	for (t=now();now()-t<(PART<0?240:10);) { frame(); p=pressed(); if (p&3) { lev^=1; bar_hi=0x22; bar_at=0x40+18; bar_t='1'-32+lev; ready=1; wait_(); bar_at=0; } } }
static COLD void result(void) { static const u8 A[16]={1,1,2,0,0,0,0,0,0,1,1,2,2,2,0,0}; u8 i; page(A); text(2,1,"NES BENCHMARK: LEVEL"); number(24,1,lev+1,0); text(2,3,"SCENE    CONSOLE FPS  LOWEST"); for (i=0;i<4;++i) { text(2,4+i,NAME[i]); number(22,4+i,fps[i],1); number(30,4+i,low[i],0); } text(2,9,"AT FULL SPEED: 41.9 SECONDS."); text(2,10,"YOUR SPEED IN PER CENT ="); text(2,11,"4193 / SECONDS BY WATCH");
	if (lev) { text(2,12,"THE HARDEST LEVEL. LESS FPS"); text(2,13,"THAN 60 30 60 12 IS THE"); text(2,14,"CONSOLE'S OWN LIMIT."); } else { text(2,12,"90 PER CENT IS UP TO 46.6"); text(2,13,"SECONDS. THEN PRESS START"); text(2,14,"FOR LEVEL 2, IT IS HARDER."); }
	text(2,15,"SAME RUN CHECK"); hex(17,15,check); text(2,16,check==EXPECT[lev]?"AS IT SHOULD BE":"DIFFERENT FROM VERSION 1!");
#ifdef TIME
	for (i=0;i<4;++i) number(8+i*6,17,load[i],0);
#endif
	show(); pad_old=0xFF; do frame(); while (!(pressed()&0x10)); lev^=1; }
int main(void) { u8 k; P(0x4015)=15; lev=LEVEL-1; off_=1; P(0x2000)=0xA0; if (PART>=0) { title(); for (;;) scene(PART); } title(); for (;;) { check=0; for (k=0;k<4;++k) scene(k); result(); } }
