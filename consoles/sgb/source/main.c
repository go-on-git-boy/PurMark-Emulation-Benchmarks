/* Super Game Boy Benchmark: the scenes of the Game Boy Benchmark with what a Super Game Boy adds: a picture round the screen and colours for each part of a scene.
   Four scenes that always play the same. It uses the hardware only, no library.
   FLIGHT, RACE and CROWD move lines of the picture by themselves and swap their shades (start.s), BATTLE looks for the walls of a maze with one ray for each column. */
#ifndef PART
#define PART -1
#endif
#define VERSION 1
#ifndef HEAVY
#define HEAVY 1 /* 0: as heavy as version 1 was, only for comparing */
#endif
typedef unsigned char u8; typedef signed char s8; typedef unsigned u16; typedef int s16; typedef unsigned long u32;
#define P(a) (*(volatile u8*)(a))
#include "assets.h"
static const u32 EXPECT=0x25293BC3;
#define SLOT 650
#define SETUP 48
/* start.s */
#define HI(a,n) __sfr __at(0xFF00+a) n
HI(0x90,tick_l); HI(0x91,tick_h); HI(0x92,shown_l); HI(0x93,shown_h); HI(0x94,hold); HI(0x95,every); HI(0x96,ready); HI(0x97,page_); HI(0x99,x_top); HI(0x98,x_top_now); HI(0x9B,x_mid); HI(0x9C,bgp_top); HI(0x9D,lcdc_now); HI(0x9E,lcdc); HI(0x9F,line0); HI(0xA0,mid); HI(0xA1,bar_lo); HI(0xA2,bar_hi); HI(0xA3,bar_t); HI(0xA4,send_n); HI(0xA5,send_from); HI(0xA6,idle0); HI(0xA7,idle1); HI(0xA8,idle2); HI(0xA9,song); HI(0xAA,bang);
HI(0xB0,sx_l); HI(0xB1,sx_h); HI(0xB2,sz_l); HI(0xB3,sz_h); HI(0xB4,dx_l); HI(0xB5,dx_h); HI(0xB6,dz_l); HI(0xB7,dz_h); HI(0xB8,c_ix); HI(0xB9,c_iz); HI(0xBA,c_cell);
HI(0xBC,rh_l); HI(0xBD,rh_h); HI(0xBE,rg_l); HI(0xBF,rg_h); HI(0xC0,r_p); HI(0xC1,r_n); HI(0xC2,shade0); HI(0xC3,shade1);
/* the game's own, also in the quick memory */
HI(0xC8,oat); HI(0xC9,oleft); HI(0xCA,p1); HI(0xCB,p3); HI(0xCC,ci); HI(0xCD,cn); HI(0xCE,cfx); HI(0xCF,cfz); HI(0xD0,clast); HI(0xD1,cl); HI(0xD2,ch); HI(0xD3,cq);
HI(0xD8,m_x); HI(0xDA,m_y); HI(0xDB,m_c); HI(0xDC,m_r); HI(0xDD,m_t); HI(0xDE,m_a);
HI(0xE0,d_q); HI(0xE1,d_e); HI(0xE2,d_h); HI(0xE3,d_l); HI(0xE4,d_m); HI(0xE5,t_p); HI(0xE6,t_row); HI(0xE7,t_wide); HI(0xE8,t_base); HI(0xE9,t_far); HI(0xEA,t_n);
HI(0x47,BGP); HI(0x48,OBP0); HI(0x49,OBP1); HI(0x00,JOY);
void wait_(void); void many_(void); void column(u8 place); void things_end(void); void road_things(void); void crowd_move(void); extern const u8 row1[256],row2[256],wide1[256],wide2[256]; void snow(u8 n); u16 mulw(u8 a,u8 b); u8 mulh(u8 a,u8 b); void copy8(const u8* from,u8* to); u8 ray(void); void part_x(u8 f); void part_z(u8 f); void land_lines(const u8* deep); void road_lines(const u8* deep);
extern const u8 maze[256],hill[256],hill2[256];
#define lines ((u8*)0xC000)
#define oam ((u8*)0xC400)
#define walls ((u8*)0xC500)
#define FLIP 32
#define DARK 16
#define sn(a) (sine[(u8)(a)])
#define cs(a) (sine[(u8)((a)+64)])
static s16 smulw(s8 a,u8 b) { if (a<0) return -(s16)mulw(-a,b); return mulw(a,b); }
static u16 rs; u8 rnd(void) { u16 r=rs; r^=r<<7; r^=r>>9; r^=r<<8; rs=r; return (u8)r; }
static u16 now(void) { u8 h,l; do { h=tick_h; l=tick_l; } while (h!=tick_h); return (u16)h<<8|l; }
static u16 shown(void) { return (u16)shown_h<<8|shown_l; }
enum { lev=HEAVY }; static u8 sc; static u16 pic; /* the picture; p1 and p3: its low byte, and three times that */

/* ---- the memory of the picture */
static void frame(void) { u8 t=tick_l; while (tick_l==t); }
static void load(u8 b,const u8* from,u16 n,u8* to) { P(0x2000)=b; while (n) { copy8(from,to); from+=8; to+=8; n-=8; } P(0x2000)=1; /* the second half of the program is back */ }
#define TILES(i) ((u8*)((i)<128?0x9000+(i)*16:0x8000+(i)*16))
static void load_tiles(u8 b,const u8* from,u16 n) { if (n>2048) { load(b,from,2048,(u8*)0x9000); load(b,from+2048,n-2048,(u8*)0x8800); } else load(b,from,n,(u8*)0x9000); }
static u8 eight[8];
static void fill(u8* a,u16 n,u8 v) { u8 i; for (i=0;i<8;++i) eight[i]=v; while (n) { copy8(eight,a); a+=8; n-=8; } }
static void put(u8* a,u8 v) { bar_lo=(u8)a; bar_hi=(u16)a>>8; bar_t=v; ready=1; wait_(); bar_lo=0; }
static void hide(void) { u8 i=160; u8* o=oam; do *o++=0; while (--i); }
static void flat_lines(u8 pal) { u8 i=0; do { lines[i]=0; lines[i+512]=0; lines[i+256]=pal; lines[i+768]=pal; } while (++i); }
static void blank(void) { bar_lo=0; send_n=0; hold=0; every=1; mid=0; line0=200; x_top=0; bgp_top=0; OBP0=OBP1=0; hide(); lcdc=0x87; ready=1; wait_(); flat_lines(0xE4); fill((u8*)0x9800,0x800,0); }

/* ---- what goes to the Super Game Boy: packets of 16 bytes over the wires of the buttons, and two pictures that it takes from the screen */
static void packet(const u8* d) { u8 i,k,b; for (i=0;i<5;++i) frame(); __asm__("di"); JOY=0x00; __asm__("nop\nnop"); JOY=0x30; for (i=0;i<16;++i) { b=*d++; for (k=0;k<8;++k) { JOY=b&1?0x10:0x20; __asm__("nop\nnop"); JOY=0x30; b>>=1; } } JOY=0x20; __asm__("nop\nnop"); JOY=0x30; __asm__("ei"); }
static void short_(u8 a,u8 b) { static u8 p[16]; p[0]=a; p[1]=b; packet(p); }
static void transfer(u8 b,const u8* from,u16 n,u8 cmd,u8 arg) { u8 y,x,t=0,i; u8* m=(u8*)0x9800; blank(); P(0xFF42)=0; fill((u8*)0x8000,4096,0); load(b,from,n,(u8*)0x8000); static u8 row[24]; for (x=0;x<24;++x) row[x]=0; for (y=0;y<13;++y) { for (x=0;x<20;++x) row[x]=t++; for (i=0;i<24;i+=8) copy8(row+i,m+i); m+=32; } lcdc=0x91; bgp_top=0xE4; ready=1; wait_(); for (i=0;i<4;++i) frame(); short_(cmd,arg); for (i=0;i<8;++i) frame(); }
static void border(void) { short_(0xB9,1); transfer(BORDER_T,0x99,0); transfer(BORDER_M,0xA1,0); short_(0xB9,0); }
#define C(r,g,b) (u8)((r)|(g)<<5),(u8)(((g)>>3)|(b)<<2)
#define PAL(n,a,b,c,d,e,f,g) {n<<3|1,a,b,c,d,e,f,g,0}
static const u8 COLOURS[5][2][16]={ /* colour 0 of all, 1 to 3 of the first and of the second palette; then the same for the third and fourth */
 {PAL(0,C(28,31,31),C(14,24,31),C(6,13,26),C(2,3,12),C(16,28,10),C(5,18,7),C(1,7,4)),PAL(1,C(28,31,31),C(31,24,8),C(24,9,4),C(5,2,8),C(31,31,31),C(18,18,18),C(3,3,6))},
 {PAL(0,C(31,30,26),C(31,21,12),C(22,9,14),C(8,3,12),C(20,25,10),C(13,14,13),C(4,4,6)),PAL(1,C(31,30,26),C(31,24,8),C(24,9,4),C(5,2,8),C(31,31,31),C(18,18,18),C(3,3,6))},
 {PAL(0,C(31,31,24),C(29,20,10),C(17,9,6),C(6,3,3),C(12,24,31),C(4,12,26),C(1,4,12)),PAL(1,C(31,31,24),C(25,13,28),C(13,6,20),C(5,2,8),C(31,31,31),C(18,18,18),C(3,3,6))},
 {PAL(0,C(31,28,22),C(28,17,9),C(17,8,5),C(5,2,3),C(22,20,16),C(12,11,10),C(4,3,4)),PAL(1,C(31,28,22),C(25,13,28),C(13,6,20),C(5,2,8),C(31,31,31),C(18,18,18),C(3,3,6))},
 {PAL(0,C(31,31,31),C(16,22,31),C(5,9,22),C(2,3,10),C(31,20,8),C(24,9,4),C(5,2,8)),PAL(1,C(31,31,31),C(31,24,8),C(24,9,4),C(5,2,8),C(31,31,31),C(18,18,18),C(3,3,6))}};
/* which part of the screen has which palette: command, how many, then for each: what to colour, the palettes, left, top, right, bottom */
#define BLK(...) {0x21,2,__VA_ARGS__,0}
static const u8 PARTS[5][16]={BLK(7,0x05,0,7,19,16,3,0x0A,0,17,19,17),BLK(7,0x05,0,7,19,16,3,0x0A,0,17,19,17),BLK(7,0x05,0,14,19,16,3,0x0A,0,17,19,17),BLK(7,0x05,0,9,19,16,3,0x0A,0,17,19,17),BLK(7,0x05,0,0,19,4,3,0x00,0,17,19,17)};
static void colours(u8 n) { packet(COLOURS[n][0]); packet(COLOURS[n][1]); packet(PARTS[n]); }

/* ---- things in front: 40 pieces of 8 by 16. Where the list starts changes with each picture, so that not always the same ones are missing in a full line */
static u8 first_; static void things(void) { u8 a=first_+36; if (a>=160) a-=160; first_=oat=a; oleft=40; }
static void sprite(u8 x,u8 y,u8 t,u8 a) { u8* o; if (!oleft) return; --oleft; o=oam+oat; *o++=y+16; *o++=x+8; *o++=t; *o++=a; a=(u8)o; if (a==160) a=0; oat=a; }
/* columns by rows of them; x is from -128 on */
static void many(s16 x,u8 y,u8 cols,u8 rows,u8 t,u8 a) { m_x=x; m_y=y; m_c=cols; m_r=rows; m_t=t; m_a=a; many_(); }
#define two(x,y,t,a) (m_x=(x),m_y=(y),m_c=2,m_r=1,m_t=(t),m_a=(a),many_())
/* a thing in one of six sizes: 32 24 16 12 8 5 points, its box in columns and rows, and where it starts on the sheet */
static const u8 COLS[6]={4,3,2,2,1,1},ROWS[6]={2,2,1,1,1,1},FROM[6]={0,16,28,32,36,38};
static void sized(u8 s,u8 sheet,u8 x,u8 foot,u8 a) { u8 c=COLS[s]; m_c=c; m_x=(u8)x-(u8)(c<<2); c=ROWS[s]; m_r=c; m_y=foot-(u8)(c<<4); m_t=sheet+FROM[s]; m_a=a; many_(); }

/* ---- the line at the bottom: name of the scene and how far it is */
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"}; static const u16 PICS[2][4]={{600,600,600,150},{600,300,600,120}}; static const u8 TICKS[2][4]={{1,1,1,4},{1,2,1,5}};
static u8 bar_n; static u16 bar_e,bar_all;
#define BLACK_T 240
#define NAME_T 241
#define BAR_T 247
static void status(void) { static u8 row[24]; u8 i; if (sc==0) load(NAME0,TILES(NAME_T)); else if (sc==1) load(NAME1,TILES(NAME_T)); else if (sc==2) load(NAME2,TILES(NAME_T)); else load(NAME3,TILES(NAME_T)); load(BAR,TILES(BAR_T)); load(BLACK,TILES(BLACK_T)); for (i=0;i<24;++i) row[i]=i<6?NAME_T+i:i<7||i>18?BLACK_T:BAR_T; for (i=0;i<24;i+=8) copy8(row+i,(u8*)0x9C00+i); bar_n=0; bar_e=0; bar_all=PICS[lev][sc]; }
static void bar(void) { bar_e+=96; if (bar_e>=bar_all&&bar_n<96) { bar_e-=bar_all; bar_hi=0x9C; bar_t=BAR_T+1+(bar_n&7); bar_lo=7+(bar_n>>3); ++bar_n; } }

/* ---- who moves */
#define MAX 32
static s16 ax[MAX],ay[MAX]; static __at(0xC760) s8 vx[MAX]; static __at(0xC780) s8 vy[MAX]; static __at(0xC700) u8 xx[MAX]; static __at(0xC720) u8 yy[MAX]; /* the places in the first three scenes, one byte each */ static __at(0xC740) u8 kind[MAX]; static __at(0xC7A0) u8 timer[MAX]; static __at(0xC7C0) u8 hit[MAX]; static u8 nact; static u16 pos,px,pz,yaw; static s8 heading; static u8 line_,mid_;

/* FLIGHT: land from here to the hills, others in the air, snow */
static const s8 wave_[16]={0,0,1,1,1,1,1,0,0,-1,-1,-1,-1,-1,-1,0}; 
#define sx_ ((u8*)0xC500)
#define sy_ ((u8*)0xC600)
static void flight_in(void) { u8 i; if (lev) { load_tiles(FLIGHT2_T); load(FLIGHT2_M,(u8*)0x9800); } else { load_tiles(FLIGHT1_T); load(FLIGHT1_M,(u8*)0x9800); } load(T_FLIGHT,(u8*)0x8000); r_n=lev?80:64; line_=134-r_n; mid_=0; shade0=0xE4; shade1=0xD8; heading=0; nact=lev?11:9; for (i=0;i<40;++i) { sx_[i]=rnd(); sy_[i]=8+(rnd()&127); }
	for (i=0;i<nact;++i) { xx[i]=rnd(); yy[i]=8+(rnd()&63); vx[i]=(s8)rnd()>>6; if (!vx[i]) vx[i]=1; vy[i]=(s8)rnd()>>6; kind[i]=rnd(); timer[i]=rnd(); hit[i]=0; } }
static void flight(void) { u8 i,k,b,y; heading=sn(p1)>>1; pos+=heading>>2;
	for (i=0;i<nact;++i) { u8 q=timer[i]+=2; s8 v=vx[i]; b=xx[i]+=v+wave_[q>>4]; y=yy[i]; if (!(q&2)) y+=vy[i]; if (y<4) vy[i]=1; if (y>104) vy[i]=-1; yy[i]=y; if (hit[i]) { --hit[i]; continue; } k=i+1; if (k==nact) k=0; b=b-xx[k]+14; if (b<28) { b=y-yy[k]+12; if (b<24) { vx[i]=vx[k]; vx[k]=v; hit[i]=16; if (!(rnd()&3)) bang=1; } } }
	things(); { s8 t=sn(p3),f=t>>5; k=(u8)(f+4)>>1; if (k>4) k=4; many(64+(t>>2),88+(sn((u8)(p1<<1))>>4),4,2,SHIP0+(k<<4),hit[0]&2?DARK:0); }
	for (i=0;i<nact;++i) { u8 h=hit[i]&2?DARK:0; if (xx[i]>159&&xx[i]<240) continue; if (kind[i]&2) two(xx[i],yy[i],UFO,h); else { k=timer[i]>>4&7; two(xx[i],yy[i],FOE0+((k>4?8-k:k)<<2),k>4?h|FLIP:h); } }
	snow(lev?40:24);
	things_end();
	/* the land: x = 48 + c * (line + B) / DIV; half a square further to the side is the same land with its shades swapped */
	{ u8 w=pos>>2,m=lev?31:63,h=lev?16:32,q; s8 c=(w&m)-h; q=c<0?-c:c; r_p=(u8)(p1<<1)+(w&(m+1)?16:0); q=lev?q*(65536/LAND_DIV2>>8)+mulh(q,65536/LAND_DIV2&255):q*(65536/LAND_DIV1>>8)+mulh(q,65536/LAND_DIV1&255);
	{ u16 a=mulw(q,lev?LAND_B2:LAND_B1),st=q; if (c<0) { a=-a; st=-st; } a+=0x3080; rh_l=a; rh_h=a>>8; rg_l=st; rg_h=st>>8; } }
	land_lines(lev?deep2:deep1); x_top=(u8)(pic>>2)+(u8)(pos>>4); }

/* RACE: a road that bends, every line new */
static s16 bend; static u8 turn_;
static void race_in(void) { u8 i; t_far=lev?255:140; t_row=(u16)(lev?row2:row1)>>8; t_wide=(u16)(lev?wide2:wide1)>>8; t_base=lev?56:72; turn_=0; if (lev) { load_tiles(RACE2_T); load(RACE2_M,(u8*)0x9800); } else { load_tiles(RACE1_T); load(RACE1_M,(u8*)0x9800); } load(T_RACE,(u8*)0x8000); r_n=lev?80:64; line_=134-r_n; mid_=0; shade0=0x21; shade1=0xA4;
	nact=lev?26:14; for (i=0;i<nact;++i) { if (i<(lev?10:6)) { kind[i]=0; xx[i]=(rnd()&63)-32; yy[i]=i*(lev?25:42); vy[i]=1; } else { kind[i]=1; xx[i]=(i&1)?90+(rnd()&31):-90-(rnd()&31); yy[i]=i*(lev?16:31); vy[i]=0; } vx[i]=0; timer[i]=rnd(); hit[i]=0; } t_n=nact; }
/* places on the road: 0 to 255 in steps of 4 */
static void race_move(void) { u8 i,k,d,n=lev?10:6; s8 x,e; pos+=3; bend=(s16)sn(pos>>4)+(sn(pos>>3)>>1); k=turn_; if (++k==n) k=0; turn_=k; for (i=0;i<n;++i) { d=timer[i]+2+(i&3); if (d&64) { d&=63; ++yy[i]; } timer[i]=d; x=xx[i]; if (i!=k) { d=yy[k]-yy[i]+6; if (d<12) { e=(s8)xx[k]-x; if (e>-26&&e<26) { x+=e>0?-2:2; if (!hit[i]) { hit[i]=30; bang=2; } } } } if (x>40) x=40; if (x<-40) x=-40; xx[i]=x; if (hit[i]) hit[i]--; } }
static void race(void) { u8 p8=pos>>2; const u8* xl=lines+((u16)(page_^2)<<8)-0xC000; race_move(); if (lev) race_move();
	rg_l=bend>>3; rg_h=bend<0?255:0; r_p=pos>>1; road_lines(lev?deep2:deep1);
	things(); sized(0,CAR32,80+(sn(p3)>>4),134,0);
	t_p=p8; road_things();
	things_end(); x_top=(u8)(pos>>5)+(xl[line0+1]>>2); }

/* CROWD: figures on four floors, water that moves in waves */
static const u8 FLOOR[4]={49,73,97,121};
static void crowd_in(void) { u8 i; load_tiles(CROWD_T); load(CROWD_M,(u8*)0x9800); load(T_CROWD,(u8*)0x8000); mid_=33; line_=110;
	t_n=nact=lev?20:16; t_far=lev?4:2; for (i=0;i<nact;++i) { xx[i]=rnd(); yy[i]=16+(rnd()&31); vx[i]=(s8)rnd()>>6; if (!vx[i]) vx[i]=2; vy[i]=0; kind[i]=FLOOR[i&3]; timer[i]=rnd(); hit[i]=0; } }
static const u8 PART_[4]={0,4,2,6}; /* speed up and down in eighths of a point */
static void crowd(void) { u8 i,l,y,q,b; ++pos; things();
	t_p=PART_[p1&3]; t_row=4+((p1&3)<<2); crowd_move();
	for (i=0;i<nact;++i) { if (xx[i]>159&&xx[i]<240) continue; l=hit[i]>8?1:timer[i]>>2&3; two(xx[i],yy[i]-15,CRIT0+(l<<2),(i&1?DARK:0)|(vx[i]<0?FLIP:0)); }
	q=0; b=pos; for (i=0;oleft&&i<12;++i,q+=20,b+=21) if (b<160) sprite(b,12+(sn((u8)(p3+q))>>4)+(i&3)*4,CRYS0+((u8)(p1+i)>>1&6),0);
	things_end();
	{ u8 *x=lines+((u16)(page_^2)<<8)-0xC000+111; const u8* h=hill+(u8)((u8)pos<<1); q=pos; for (y=24;y;--y) { *x++=q+*h; h+=5; if ((u16)h>=(u16)hill+256) h-=256; } *x=0; }
	x_mid=pos; x_top=pos>>2; }

/* BATTLE: through a maze, one ray for each column of 8 points (version 1) or 4 */
static s8 fan[40]; static u8 flat[40]; static u8 turn,buf; static u8 hh[40],sh[40]; static u16 seen;
#define wall(x,y) maze[(u8)((y)<<4|(x))]
static void battle_in(void) { u8 k,x,y; load_tiles(BATTLE_T); load(T_BATTLE,(u8*)0x8000); fill((u8*)0x9800+17*32,32,2); fill((u8*)0x9C00+17*32,32,2); line_=200; mid_=0; P(0xFF42)=8;
	px=0x180; pz=0x180; yaw=0; turn=0; buf=0; seen=0; for (k=0;k<40;++k) { fan[k]=lev?fan2[k]:k<20?fan1[k]:0; flat[k]=lev?flat2[k]:k<20?flat1[k]:0; } nact=13; for (k=0;k<nact;++k) { hit[k]=0; timer[k]=0; vx[k]=vy[k]=0; kind[k]=0; ax[k]=ay[k]=0; if (k<(8)) { do { x=1+(rnd()&7); y=1+(rnd()&7); } while (wall(x,y)||x+y<5); /* where the way goes */ ax[k]=x<<8|128; ay[k]=y<<8|128; timer[k]=rnd()&0xC0; } } }
static u8 go(u16* x,u16* y,u8 a,u8 s) { s16 dx=cs(a)>>s,dy=sn(a)>>s; u16 n; u8 t=0; n=*x+dx+(dx>2?70:dx<-2?-70:0); if (wall(n>>8,*y>>8)) t=1; else *x+=dx; n=*y+dy+(dy>2?70:dy<-2?-70:0); if (wall(*x>>8,n>>8)) t=1; else *y+=dy; return t; }
static void battle(void) { u8 i,k,a=yaw>>1,n=8; s16 d; if (turn) { --turn; yaw=yaw+16&511; } else if (go(&px,&pz,a,1)) { yaw=yaw+16&0x180; a=yaw>>1; turn=wall((px+sn(a)*3)>>8,(pz-cs(a)*3)>>8)?8:24; if (wall((px-sn(a)*3)>>8,(pz+cs(a)*3)>>8)==0) turn=8; }
	for (i=0;i<nact;++i) { if (i<n) { if (go((u16*)&ax[i],(u16*)&ay[i],timer[i],3)) timer[i]=rnd()&0xC0; if (hit[i]) { hit[i]--; continue; } d=ax[i]-px; if (d>700||d<-700) continue; d=ay[i]-pz; if (d>700||d<-700) continue; hit[i]=16; bang=4; for (k=n;k<nact;++k) if (!timer[k]) { ax[k]=ax[i]; ay[k]=ay[i]; vx[k]=(s8)rnd()>>2; vy[k]=(s8)rnd()>>2; timer[k]=8+(rnd()&7); kind[k]=rnd()&63; if (rnd()<30) break; } } else if (timer[i]) { timer[i]--; ax[i]+=vx[i]; ay[i]+=vy[i]; } } }
static void cast(void) { cn=lev?40:20; c_cell=(u8)((pz>>8)<<4)|(u8)(px>>8); cfx=px; cfz=pz; clast=9;
	for (ci=0;ci!=cn;++ci) { u8 l,j,h,a,m; { u16 q=yaw+fan[ci]; cl=q; ch=q>>8&1; } l=cl; if (l>128) l=-l; dx_l=delta_l[l]; dx_h=delta_h[l]; l=128-l; dz_l=delta_l[l]; dz_h=delta_h[l];
		if (ch?(cl&128):!(cl&128)) { c_ix=1; if (cfx) part_x(-cfx); else { sx_l=dx_l; sx_h=dx_h; } } else { c_ix=255; if (cfx) part_x(cfx); else { sx_l=0; sx_h=0; } }
		if (!ch) { c_iz=16; if (cfz) part_z(-cfz); else { sz_l=dz_l; sz_h=dz_h; } } else { c_iz=240; if (cfz) part_z(cfz); else { sz_l=0; sz_h=0; } }
		m=ray(); a=cl>>1; if (ch) a|=128; if (m) { l=sz_l; h=sz_h; a+=64; cq=cfx; } else { l=sx_l; h=sx_h; cq=cfz; } ch=a&128; a=sine[a]; if (ch) a=-a;
		/* where on the wall: a joint between two stones at every quarter */ if (h<4) { cl=l; l=(u8)(h<<6)|l>>2; j=mulh(l,a)<<3; l=log_[l]; if (h) l-=80; else { l=log_[cl]; l=l<128?0:l-128; } } else { l=(u8)(h<<4)|l>>4; j=mulh(l,a)<<5; l=h<16?log_[l]-32:160; }
		if (ch) j=cq-j; else j+=cq; j&=0xC0; h=flat[ci]; l=l>h?l-h:0; l=high[l]; hh[ci]=l; h=m<<1; if (j!=clast&&l>7) ++h; sh[ci]=h; clast=j; seen=(seen<<1)+l+j; } }
static void draw(void) { u8 i; const u8 *ho=hh,*so=sh; d_h=buf?0xC6:0xC5; for (i=0;i<20;++i) { u8 s,t=*ho++; d_l=t; if (lev) { d_m=*ho++; s=*so++; t=*so++; } else { d_m=t; s=*so++; t=s&2; } d_q=4+s*4+t; d_e=(t&2?86:36)+(s&2?25:0); column(i); } }
static u8 ord[MAX]; static u8 dz[MAX]; static s16 dl[MAX];
static void seen_things(void) { u8 i,j,n=0,s,f; s16 x,y,z,l; s8 c=cs(yaw>>1),e=sn(yaw>>1); things();
	for (i=0;i<nact;++i) { if (i>=(8)&&!timer[i]) continue; x=(ax[i]-(s16)px)>>4; y=(ay[i]-(s16)pz)>>4; if (x>120||x<-120||y>120||y<-120) continue; z=(smulw(c,x<0?-x:x)>>7); if (x<0) z=-z; l=smulw(e,y<0?-y:y)>>7; if (y<0) l=-l; z+=l; if (z<10) continue; { s16 u=smulw(e,x<0?-x:x)>>4,v=smulw(c,y<0?-y:y)>>4; if (x<0) u=-u; if (y<0) v=-v; l=v-u; } dz[i]=z; dl[i]=l; for (j=n;j&&dz[ord[j-1]]>(u8)z;--j) ord[j]=ord[j-1]; ord[j]=i; ++n; }
	for (j=0;j<n;++j) { u16 q; u8 d; i=ord[j]; d=dz[i]; l=dl[i]; q=l<0?-l:l; if (q>(u16)d<<3) continue; { u8 k=q>>3,a=side_[d]; q=mulw(k,a)>>4; } if (q>79) continue; f=q; x=l<0?80-f:80+f; f=(u8)x>>3; if (lev) f=(u8)x>>2; f=hh[f]; s=high_[d]; if ((u8)(s+3)<f) continue; f=s>62?62:s; if (i<(8)) { s=d<22?0:d<32?1:d<48?2:d<66?3:d<92?4:5; sized(s,ROBOT32,x,64+f,hit[i]>10&&hit[i]&1?DARK:0); } else { u8 h=mulh(kind[i],up_[d]); if (h>f) h=f; h=64+f-h; if (d<40) two(x-8,h-16,SPARK16,0); else sprite(x-4,h-16,SPARK8,0); } }
	things_end(); }

/* ---- pages with letters: a line is 12 points high, every second one stands half in one row and half in the next */
static u8 textmap[32*18+16];
static void row_of(u8 x,u8 y,const char* t,u8 first) { u8* o=textmap+((u16)y<<5)+x; while (*t) *o++=*t++-32+first; }
static void text(u8 x,u8 y,const char* t) { u8 k=(u8)(y*3)>>1; if (y&1) { row_of(x,k,t,64); row_of(x,k+1,t,128); } else row_of(x,k,t,0); }
static void number(u8 x,u8 y,u16 v,u8 point) { /* ends at x */ static char b[8]; u8 n=7,k=0; b[7]=0; do { b[--n]='0'+(u8)(v%10); v/=10; if (++k==point) b[--n]='.'; } while (v||k<=point); text(x-(7-n),y,b+n); }
static void hex(u8 x,u8 y,u32 v) { static char b[9]; u8 i=8,d; b[8]=0; while (i) { d=(u8)v&15; b[--i]=d<10?'0'+d:'A'+d-10; v>>=4; } text(x,y,b); }
static void big(u8 x,u8 y,const u8* s,u8 n) { u8* o=textmap+((u16)y<<5)+x; for (;n;--n,o+=2) { u8 t=192+(*s++<<2); o[0]=t; o[1]=t+1; o[32]=t+2; o[33]=t+3; } }
static void page(void) { u16 i; blank(); P(0xFF42)=254; load_tiles(LETTERS); load(LARGE,(u8*)0x8C00); for (i=0;i<sizeof textmap;++i) textmap[i]=0; }
static void page_show(void) { u8 i; for (i=0;i<72;++i) copy8(textmap+((u16)i<<3),(u8*)0x9800+((u16)i<<3)); lcdc=0x81; bgp_top=0xE4; ready=1; wait_(); }
static u32 check; static u16 fps[4]; static u8 low[4];
#ifdef TIME
static u16 load_[4];
#endif
static void scene(u8 n) { u16 start=now(),t=0,from=0,f,all=PICS[lev][n]; u8 i=0,worst=60,per=60/TICKS[lev][n]; song=0; blank(); colours(n); sc=n; rs=n*7919+1; first_=0; pic=0; pos=px=pz=seen=0; P(0xFF42)=0; if (n==0) flight_in(); else if (n==1) race_in(); else if (n==2) crowd_in(); else battle_in(); status(); song=n>1?2:1;
	while (now()-start<SETUP); if (PART>=0) start=now()-SETUP; idle0=idle1=idle2=0; every=TICKS[lev][n]; if (n==3) every+=3; /* until the second picture is ready too */ lcdc=0xE7; if (n<3) { line0=line_; mid=mid_; bgp_top=0xE4; OBP0=n?0x1C:0x8C; OBP1=n==1?0x8C:n==3?0xE0:0x2C; }
	for (;pic<=all;++pic) { u8 later=n==3&&pic; if (!later) wait_(); else { battle(); cast(); draw(); /* the last picture is sent and shown in the meantime */ wait_(); }
		/* the picture before is on the screen now */ if (pic==1) { every=TICKS[lev][n]; bgp_top=0xE4; OBP0=n?0x1C:0x8C; OBP1=n==1?0x8C:n==3?0xE0:0x2C; } else if (pic==2) from=t=shown(); else if (pic) { if (++i==per) { i=0; f=shown()-from; from+=f; f=f>60?3600/f:60; if (f<worst) worst=f; } } if (pic==all) break;
		bar(); p1=pic; p3=p1+(u8)(p1<<1); if (n==0) flight(); else if (n==1) race(); else if (n==2) crowd(); else { if (!pic) { battle(); cast(); draw(); } lcdc=lcdc_now^8; if (!pic) lcdc=0xEF; send_from=buf?0xC6:0xC5; send_n=16; buf^=1; seen_things(); } ready=1; }
	t=shown()-t; { u32 q=(u32)(all-2)*600/t; fps[n]=q>=per*10-1?per*10:q; } worst=(u16)worst*per/60; low[n]=worst>per?per:worst;
#ifdef TIME
	load_[n]=100-((u32)idle0|(u32)idle1<<8|(u32)idle2<<16)/6584;
#endif
	for (i=0;i<nact;++i) { check=(check<<5|check>>27)^(n<3?xx[i]:(u16)ax[i]); check=(check<<5)-check+(n<3?yy[i]:(u16)ay[i]); check=(check<<7|check>>25)+(u8)vx[i]+timer[i]; } check+=px; check^=(u32)pz<<8; check+=pos; check+=(u32)seen<<16;
	song=0; while (now()-start<SLOT); }
static void title(void) { u16 t; border(); page(); colours(4); text(7,0,"SUPER"); big(2,1,large_gb,4); big(11,1,large_gb+4,3); big(1,3,large_b,9); text(0,5,"FOUR SCENES, EACH"); text(0,6,"10 SECONDS. IT PLAYS"); text(0,7,"BY ITSELF. TAKE THE"); text(0,8,"TIME FROM THE FIRST"); text(0,9,"SCENE TO THE RESULTS"); text(0,11,"VERSION"); number(9,11,VERSION,0); page_show();
	for (t=now();now()-t<(PART<0?240:10);) frame(); }
static void result(void) { u8 i; page(); colours(4); text(0,0,"SUPER GAME BOY"); text(0,1,"SCENE    FPS  LOWEST"); for (i=0;i<4;++i) { text(0,2+i,NAME[i]); number(13,2+i,fps[i],1); number(19,2+i,low[i],0); } text(0,6,"42.8 SECONDS = 100 %");
	text(0,7,"FULL SPEED SHOWS"); text(0,8,"60 30 60 12");
	text(0,9,"CHECK"); hex(7,9,check); text(0,10,check==EXPECT?"AS IT SHOULD BE":"NOT AS IN VERSION 1!"); text(0,11,"VERSION"); number(9,11,VERSION,0);
#ifdef TIME
	for (i=0;i<4;++i) number(4+i*4,11,load_[i],0);
#endif
	page_show(); for (;;) frame(); }
void main(void) { u8 k; pic=0; if (PART>=0) { title(); for (;;) scene(PART); } title(); check=0; for (k=0;k<4;++k) scene(k); result(); }
