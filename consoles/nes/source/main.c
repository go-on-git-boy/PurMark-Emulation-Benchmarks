/* PurMark for the Nintendo Entertainment System with the MMC3 chip in the cartridge: four scenes that always play the same. It uses the hardware only, no library.
   The lower part of every scene is made of 88 lines that each have their own place and pictures (start.s counts the time from line to line), and the recording plays all the time. */
#ifndef PART
#define PART -1
#endif
#define VERSION 5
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
extern u8 oam[256]; extern u8 line_x[512],line_p[256],line_b[256],pics[512];
#define FAST __attribute__((section(".zp.bss")))
#define Z extern volatile u8 FAST
extern volatile u16 FAST tick,shown; Z ready,set_,ctrl,ctrl_top,x_top[2],bank_top[6],latch,line0,line1,off_,idle[3],song,bang,sp_latch[2],sp_x[2],sp_b[8],sp_n[4],l_add,up_n,up_b;
extern volatile u16 FAST up_s,up_d; extern const u8 *volatile FAST hk_x,*volatile FAST hk_p,*volatile FAST hk_b; Z hk_next; extern u16 FAST tx; extern u8 FAST ty,tt,ta,oat,oleft,shape_; extern void (*volatile FAST evt)(void); extern const u8* volatile FAST l_x;
void thing(u8 shape),sparks(u8 sheet,u8 a);
void ev_mouth(void),ev_lines(void),ev_split(void),ev_two(void),ev_none(void),wait_(void),land_lines(void),row_lines(u8 last,u8 n),music_on(void),prg(u8 bank); u16 mulw(u8 a,u8 b); extern volatile u16 FAST r_h,r_g;
#define LOW __attribute__((section(".fast")))
#define sn(a) (sine[(u8)(a)])
#define cs(a) (sine[(u8)((a)+64)])
static inline u8 mulh(u8 a,u8 b) { return mulw(a,b)>>8; }
static s16 smulw(s8 a,u8 b) { if (a<0) return -(s16)mulw(-a,b); return mulw(a,b); }
static u16 rs FAST; static __attribute__((noinline)) u8 rnd(void) { rs^=rs<<7; rs^=rs>>9; rs^=rs<<8; return (u8)rs; }
static COLD u16 now(void) { u16 t; do t=tick; while (t!=tick); return t; }
static u8 sc; static u16 pic FAST; static u8 p1 FAST,p3 FAST; /* the picture, and three times that */

/* ---- the memory of the picture */
static COLD void frame(void) { u8 t=tick; while ((u8)tick==t); }
static COLD void blank(void) { frame(); off_=1; P(0x2001)=0; P(0xE000)=0; ctrl=ctrl_top=0xA0; P(0x2000)=0xA0; ready=0; up_n=0; }
static COLD void at(u16 a) { (void)P(0x2002); P(0x2006)=a>>8; P(0x2006)=a; }
static COLD void fill(u16 a,u16 n,u8 v) { at(a); while (n--) P(0x2007)=v; }
static COLD void put(u16 a,const u8* p,u16 n) { at(a); while (n--) P(0x2007)=*p++; }
static COLD void colours(const u8* p) { u8 i; at(0x3F00); for (i=0;i<32;++i) P(0x2007)=p[i&3?i:0]; }
static COLD void hide(void) { u8 i=0; do oam[i]=0xF8; while (i+=4); }
static COLD void show(void) { off_=0; ready=1; wait_(); }
/* the 64 pieces of a row stand side by side over both pages, from row y on */
static COLD void rows(u8 y0) { u8 k,x,y; for (k=0;k<2;++k) { at((k?0x2400:0x2000)+((u16)y0<<5)); for (y=y0;y<30;++y) for (x=0;x<32;++x) P(0x2007)=x+(k?32:0); } }
#define PAGE(y) (((y)&0xC0)>>6)
/* from line y on every line has its own place, page and bank. line_x: two sets; line_p: the second one shows the page beside */
static COLD void lines(u8 y) { u8 k=y; line0=y; line1=232; latch=y-1; evt=ev_lines; do { line_p[k-y]=PAGE(k); line_p[k-y+112]=PAGE(k)|4; } while (++k<232); k=0; do line_x[k]=line_x[k+256]=0; while (++k); hk_x=line_x-y; hk_p=line_p-y; hk_b=line_b-y; hk_next=BANK_O; }
static void turn(void) { hk_x=line_x-line0+(set_?256:0); set_^=1; } /* the lines are written: show them with this picture, and write into the others next */
/* the upper part has 512 pieces: from line y on other banks */
static COLD void second(u8 y,const u8* b) { u8 k; sp_latch[0]=latch=y-1; sp_latch[1]=143-y; evt=ev_two; for (k=0;k<4;++k) sp_b[k]=sp_n[k]=b[k]; }
static HIGH void far(u8 b,void (*f)(void)) { prg(b); f(); prg(BANK_O+sc); }

/* ---- things in front: 64 sprites of 8 by 16. Where the list starts changes with each picture, so that not always the same ones are missing in a full line */
static void things(void) { oat=(u8)(p1<<6)+(u8)(p1<<2); oleft=64; }
static __attribute__((noinline)) void sprite(u8 x,u8 y,u8 t,u8 a) { u8 o=oat; if (!oleft) return; --oleft; oam[o]=y-1; oam[o+1]=t|1; oam[o+2]=a; oam[o+3]=x; oat=o+4; }
static void things_end(void) { u8 o=oat,n=oleft; while (n) { oam[o]=0xF8; o+=4; --n; } }
/* the small bar at the top: how far the scene is */
static u8 done FAST,done_ FAST;
static __attribute__((noinline)) void bar(u8 sheet,u8 a) { u8 d=done,x; if (++done_==19) { done_=0; done=d+1; } for (x=212;x!=244;x+=8) { u8 n=d>8?8:d; d-=n; sprite(x,12,sheet+(n<<1),a); } }
/* start.s has the fast way for things of which all can be seen; this is for those at the edge, and for large ones: tx, ty, tt, ta, shape_ */
static const u8 COLS[7]={4,3,2,1,3,5,5},ROWS[7]={2,2,1,1,1,3,2};
void many_slow(void) { u8 c,cols=COLS[shape_],rows=ROWS[shape_],k=tt,q,o=oat,h; s8 d=2; if (ta&64) { d=-2; k+=(u8)(cols<<1)-2; }
	for (;rows;--rows,ty+=16) { u8 t=k; q=tx; h=tx>>8; for (c=cols;c&&oleft;--c) { if (!h&&q<249) { oam[o]=ty; oam[o+1]=t; oam[o+2]=ta; oam[o+3]=q; o+=4; --oleft; } if (q>=248) ++h; q+=8; t+=d; } k+=(u8)(cols<<1); if (ty>=224) break; } oat=o; }
#define many(x,y,c,r,t,a) (tx=(x),ty=(y)-1,tt=(t)|1,ta=(a),thing((c)==4?0:(c)==1?3:(c)==2?2:(r)==2?1:4))
static void large(u8 s) { shape_=s; many_slow(); } /* 5: 40 by 48, 6: 40 by 32 */
#define two(x,y,t,a) many(x,y,2,1,t,a)
/* sparks that fly up and fall; the space that is left in the list is theirs */
u8 kx[SPARKS] LOW,ky[SPARKS] LOW,kl[SPARKS] LOW; s8 kv[SPARKS] LOW,kw[SPARKS] LOW; static u8 kat;
static __attribute__((noinline)) void burst(u8 x,u8 y,u8 n) { u8 k=kat; do { if (++k>=SPARKS) k=0; kx[k]=x; ky[k]=y; kv[k]=(s8)rnd()>>5; kw[k]=-(s8)(8+(rnd()&31)); kl[k]=24+(rnd()&15); } while (--n); kat=k; }

/* ---- what happens is added up for the check number at the end */
static u16 a55 FAST,a68 FAST,a142 FAST; /* grow by so much with each picture; the high byte is used */
#define HI(v) ((u8)((v)>>8))
static u16 ck FAST; static u16 pos FAST; static u8 frame_ FAST;
#define MIX(v) (ck=((ck<<1)|(ck>>15))+(u16)(v))

/* FLIGHT: the chain of cats is a film: its map is written into the page that isn't shown, 48 cells in each picture. The loudspeakers come nearer */
static const u8 O0 C_FLIGHT[32]={BG_FLIGHT, 0x0F,0x0F,0x00,0x10, 0x0F,0x05,0x25,0x35, 0x0F,0x0F,0x1B,0x30, 0x0F,0x07,0x28,0x30};
static u8 fph,fto; static u16 fat; static u8 near_;
static HIGH void film(u8 ph,u8 page) { u8 b=0; const u8* s; u16 n; while (ph>=10) { ph-=10; ++b; } s=(const u8*)0xA000+(u16)ph*816; prg(BANK_FILM+b); at((page?0x2400:0x2000)+32); for (n=0;n<768;++n) P(0x2007)=*s++; at(page?0x27C0:0x23C0); for (n=0;n<48;++n) P(0x2007)=*s++; prg(BANK_O); }
static F0 void next_film(void) { u8 p=fph+1,b=BANK_FILM; if (p>=NCH) return; up_d=(p&1?0x2400:0x2000)+32; while (p>=10) { p-=10; ++b; } up_s=0xA000+(u16)p*816; up_b=b; up_n=17; }
static F0 void film_banks(void) { u8 b=B_ch0+(u8)(fph<<1)+fph; bank_top[3]=b; bank_top[4]=b+1; bank_top[5]=b+2; }
static F0 void flight_in(void) { u8 i,k; colours(C_FLIGHT); rows(24); fill(0x23F0,16,0xAA); fill(0x27F0,16,0xAA); film(0,0); film(1,1); fph=0; fat=0; near_=0; lines(192); bank_top[0]=B_t_flight; bank_top[1]=B_t_flight+2; bank_top[2]=B_sky; film_banks(); hk_next=BANK_O; }
static const u8 O0 AWX[7]={20,16,12,8,8,4,4},AH[7]={48,32,32,16,16,16,16},AT_[7]={AMP0|1,AMP1|1,AMP2|1,AMP3|1,AMP4|1,AMP5|1,AMP6|1},ASH[7]={5,0,1,2,2,3,3};
static u8 ai FAST,ak FAST,af FAST,ao FAST,ay FAST,aq FAST,an FAST,cam_ FAST,tr_ FAST; static u16 mid_ FAST;
static F0 void amps(void) { an=11; for (ai=near_;ai<NAMP;++ai) { u8 v,neg; s8 x;
	{ u8 l=amp_zl[ai],h=amp_zh[ai]; ak=l-tr_; if (l<tr_) { if (!h) goto gone; } else if (h) return; } if (ak<44) { gone: if (ai==near_) ++near_; continue; }
	x=amp_x[ai]; if (x<0) { ao=(u8)-x; ao+=cam_; neg=1; } else { ao=(u8)x-cam_; neg=0; if ((u8)x<cam_) { ao=-ao; neg=1; } }
	{ u16 z=mulw(ao,far_k[ak]); v=z>>8; if (v>42) continue; ao=(u8)(v<<2)|(u8)z>>6; } if (!an--) return;
	af=far_w[ak]; aq=SIZE_[mulh(amp_s[ai],af)]; ay=far_y[ak]; v=amp_h[ai]; if (v&128) ay+=mulh((u8)(-v)<<1,af); else ay-=mulh((u8)(v<<1),af); if (ak<124&&amp_c[ai]&1) ay+=mulh((u8)((124-ak)<<1),af);
	v=AH[aq]; ay-=v; if ((u8)(ay-90)>=224-90) continue; ty=ay-1; ck+=ay; if (neg) tx=mid_-ao; else tx=mid_+ao; tx-=AWX[aq]; tt=AT_[aq]; ta=amp_c[ai]&64; if (!aq) large(5); else thing(ASH[aq]); MIX(tx); } }
static F0 void flight(void) { u8 i,n,k,w,q,h; u16 z;  s16 d,y,cam; u8 look; u8 tr=HI(a68); s8 sw=sn(HI(a55)); s16 mid; cam=12+((s16)(sw*12)>>7); mid=156+((s16)(sw*13)>>7);
	fat+=NCH*32; if (fat>=19200) { fat-=19200; if (fph<NCH-1) { ++fph; film_banks(); ctrl_top=0xA0|(fph&1); next_film(); } } else if (pic==1) next_film(); /* page 1 has the next one already the first time */
	things(); bar(F_BAR0,3); { u16 ex=mid-16+3*(60-cam)/4; u8 ey=74+(sn(HI(a142))>>5); look=pic>>1; k=look>=31&&look<35||look>=161&&look<165; if (!k) two(ex+8+(sn(p1-(p1>>2))>>5),ey+8,EYEI,2); many(ex,ey,4,2,EYE0+(k<<4),1); }
	mid_=mid; cam_=cam; tr_=tr; amps();
	if (!(p1&31)) burst(rnd(),150,1); sparks(F_SPARK0,3); things_end();
	/* the land: x = 128 + c * (line + 51), so that it moves with the loudspeakers */ r_g=(u16)((s16)(sw*11)>>4); r_h=(u16)(0x6400+(s16)sw*9); hk_b=band_b_+((u16)(tr&15)<<6)-192; land_lines(); turn(); }

/* RACE: the road is a tongue between teeth, and every car is driven by a smaller car */
static const u8 O1 C_RACE[32]={BG_RACE, 0x0F,0x0F,0x16,0x10, 0x0F,0x0F,0x28,0x10, 0x0F,0x0F,0x1A,0x10, 0x0F,0x07,0x28,0x30};
static u8 phase_[NCAR] LOW;
static F1 void race_in(void) { u16 i; colours(C_RACE); put(0x2000,rtop_m,15*32); put(0x2400,rtop_m,32); fill(0x2420,14*32,rtop_m[32]); for (i=1;i<15;++i) { u8 x; at(0x2400+(i<<5)); for (x=0;x<32;++x) P(0x2007)=rtop_m[(i<<5)+(x<16?x&7:24+(x&7))]; } rows(15); put(0x23C0,race_a0,64); put(0x27C0,race_a1,64); lines(120);
	for (i=0;i<112;++i) { pics[i]=road_b[i]; pics[i+112]=road_b[i+112]; pics[i+256]=road_b[i+224]; } bank_top[0]=B_t_race; bank_top[1]=B_t_race+2; for (i=0;i<4;++i) bank_top[2+i]=rtop_b[i]; for (i=0;i<NCAR;++i) phase_[i]=i*51; }
static F1 void race(void) { u8 i,k,t,s,c,y,w; s16 x; pos+=38; s=64+(sn(HI(a142))>>1); { u16 pg=0xA000+((u16)(s&31)<<8); hk_x=(const u8*)pg-120; hk_p=(const u8*)pg+112-120; hk_next=BANK_ROAD+(s>>5); }
	i=(u8)pos; k=i<86?0:i<171?1:2; hk_b=pics-120+(k==0?0:k==1?112:256); x_top[1]=sway_x[s]; if (x_top[1]>200) ctrl_top=0xA1; else ctrl_top=0xA0;
	t=pic>>1; k=t>=32&&t<38||t>=163&&t<169?3:t<20?0:t<80?1:t<100?0:t<150?2:t<190?0:t<240?1:0; bank_top[5]=rtop_b[(k<<2)+3];
	things(); bar(R_BAR0,3); t=pic>>3; { const u8 *cx_=car_x+t,*cy_=car_y+t; static u8 px[6],py[6]; for (i=0;i<6;++i) { px[i]=*cx_; py[i]=*cy_; cx_+=76; cy_+=76; } w=(u8)(sn((u8)(p1*5))>>6);
	for (c=0;c<NCAR;++c) { u8 h; i=car_i[c]; h=hop_[car_h[c]|(u8)(phase_[c]+=car_f[c])>>4]; x=(s16)px[i]-car_dx[c]; if (car_h[c]>=32) x+=(s8)w; tx=x; ty=py[i]-car_dy[c]-h; tt=car_t[c]; ta=car_c[c]; ck+=ty; k=car_n[c]; if (k==6) large(6); else thing(k); MIX(h); } }
	if (!(p1&15)) burst(rnd(),216,1); sparks(R_SPARK0,3); things_end(); }

/* CROWD: the microphone tells jokes, its stand is the comedian; the cats are seen from behind until all of them look back */
static const u8 O2 C_CROWD[32]={BG_CROWD, 0x0F,0x05,0x36,0x0F, 0x0F,0x0F,0x1B,0x36, 0x0F,0x0F,0x28,0x30, 0x0F,0x07,0x28,0x30};
static u8 shake,open_; static const u8 O2 late_[14]={0,2,4,6,9,11,13,16,18,20,22,25,27,29};
static F2 void crowd_in(void) { u16 i; u8 k; colours(C_CROWD); put(0x2000,club_m,18*32); put(0x2400,club_m,18*32); rows(18); put(0x23C0,club_a,64); put(0x27C0,club_a,64); lines(144); for (k=0;k<3;++k) for (i=0;i<88;++i) pics[(k==2?256:k?112:0)+i]=B_cats+(k==0?0:k==1?11:22)+(i>>3); bank_top[0]=B_t_crowd; bank_top[1]=B_t_crowd+2; for (k=0;k<4;++k) bank_top[2+k]=club_b[k]; second(88,clublow_b); shake=open_=0; }
static F2 void crowd(void) { u8 i,k,o,f; o=mouth_[pic>>1]; pos+=o; if (o>90&&open_<=90) shake=7; if (shake&&!(p1&3)) --shake; if (o>90&&shake<3) shake=3; open_=o;
	/* they laugh from 3.2 to 3.9 seconds and from 9.2 on; from 7.9 on they look at you */ f=pic>=192&&pic<234||pic>=552?1+(((u8)(pic>>2)&3)==1||((u8)(pic>>2)&3)==2):0; if (f==1&&((pic>>2)&3)==3) f=0; if (pic>=474) f+=3; hk_b=pics-144+(f<2?0:f<4?112:256); hk_p=line_p-144+(f&1?112:0);
	{ const u8* w=ripple+(u16)shake*120+(p1&31); l_x=w; l_add=(sn(p1)>>6)-22; row_lines(23,24); l_add=(sn((u8)(p1+90))>>6)-22; row_lines(47,24); l_add=(sn((u8)(p1+180))>>6)-22; row_lines(87,40); turn(); }
	things(); bar(C_BAR0,3); /* the laughter walks in between 3 and 8 seconds */ if (pic>=180) { u16 n=pic-180; s8 v; k=pic<480?(u8)((pic*27)>>8)&3:(u8)(pic>>4)&2; if (n>300) n=300; v=sn((u8)((pic*7))); if (v<0) v=-v; tx=291-16-(mulw((u8)(n>>1),137)>>8); ty=99+8-1-(v>>(pic<480?5:7)); tt=(LAUGH0+k*24)|1; ta=0; shape_=0; { u8 y0=ty; u16 x0=tx; tt=(LAUGH0+k*24)|1; thing(0); tx=x0; ty=y0+32; tt=(LAUGH0+k*24+16)|1; two(tx,(u8)(ty+1),LAUGH0+k*24+16,0); tx=x0+16; two(tx,(u8)(y0+33),LAUGH0+k*24+20,0); } MIX(tx+pic); }
	/* and little eyes fly out of it */ if (pic>=198&&pic<300||pic>=552) for (i=0;i<14;++i) { u8 t=HI(a68)+late_[i]&31; u16 n=(u16)i*32+t; sprite(lit_x[n]-4,lit_y[n]-8,t<10?LIT0:t<21?LIT1:LIT2,1); MIX(lit_x[n]); }
	if (!(p1&7)) burst(rnd(),130,1); sparks(C_SPARK0,3); things_end(); bank_top[5]=club_b[((o>>4)&12)+3]; }

/* BATTLE: the band plays at its own funeral, the strings of the guitar hold seven small cats */
static const u8 O3 C_BATTLE[32]={BG_BATTLE, 0x0F,0x0F,0x17,0x27, 0x0F,0x0F,0x00,0x10, 0x0F,0x0F,0x10,0x36, 0x0F,0x07,0x28,0x30};
static const u8 O3 KPAL[7]={0,1,2,1,0,2,1};
static F3 void battle_in(void) { u16 i; u8 k; colours(C_BATTLE); put(0x2000,band_m,18*32); put(0x2400,band_m,18*32); rows(18); put(0x23C0,band_a,64); put(0x27C0,band_a,64); lines(144); for (k=0;k<2;++k) for (i=0;i<88;++i) pics[(k?112:0)+i]=B_deck+(k?11:0)+(i>>3); bank_top[0]=B_t_battle; bank_top[1]=B_t_battle+2; for (k=0;k<4;++k) bank_top[2+k]=band_b[k]; second(64,bandlow_b); }
static F3 void battle(void) { u8 i,t,j,f=(u8)((pic*34)>>8)&3; const u8* b=bandlow_b+(f<<2); pos+=f; hk_b=pics-144+(f&2?112:0); hk_p=line_p-144+(f&1?112:0); for (i=0;i<4;++i) sp_n[i]=b[i]; { u8* l=line_x+(set_?256:0)+60; u8 v=(sn((u8)(p1<<1))>>5)+4; for (i=0;i<28;++i) l[i]=v; } turn();
	things(); bar(BAR0B,3); t=pic>>3; for (i=0;i<7;++i) { u16 n=(u16)i*76+t; j=sn((u8)(p1*3+i*77))<0; many(kit_x[n]-12,kit_y[n]-16,3,2,KIT0_0+(u8)(i*24)+(j?12:0),KPAL[i]); MIX(tx+ty); }
	if (!(p1&7)) burst(p1&8?(p1&16?90:166):(p1&16?100:156),150,2); sparks(SPARK0B,3); things_end(); }

/* ---- pages with letters: a line is 12 points high, every second one stands half in one row and half in the next */
static F4 void row_of(u8 x,u8 y,const char* t,u8 first) { at(0x2000+((u16)y<<5)+x); while (*t) P(0x2007)=*t++-32+first; }
static F4 void text(u8 x,u8 y,const char* t) { u8 k=(u8)(y*3)>>1; if (y&1) { row_of(x,k,t,64); row_of(x,k+1,t,128); } else row_of(x,k,t,0); }
static F4 void number(u8 x,u8 y,u16 v,u8 point) { /* ends at x */ char b[8]; u8 n=7,k=0; b[7]=0; do { b[--n]='0'+(u8)(v%10); v/=10; if (++k==point) b[--n]='.'; } while (v||k<=point); text(x-(7-n),y,b+n); }
static F4 void hex(u8 x,u8 y,u32 v) { char b[9]; u8 i=8,d; b[8]=0; while (i) { d=(u8)v&15; b[--i]=d<10?'0'+d:'A'+d-10; v>>=4; } text(x,y,b); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static const u8 O4 C_TITLE[32]={0x0F,0x30,0x10,0x00,0x0F,0x07,0x17,0x27,0x0F,0x28,0x27,0x17,0x0F,0x25,0x27,0x17,0x0F,0x0F,0x1B,0x37,0x0F,0x0F,0x1B,0x37,0x0F,0x0F,0x1B,0x37,0x0F,0x0F,0x1B,0x37}; static const u8 O4 C_RESULT[32]={0x0F,0x37,0x37,0x37,0x0F,0x28,0x28,0x28,0x0F,0x25,0x25,0x25,0x0F,0x05,0x16,0x37,0x0F,0x0F,0x0F,0x0F,0x0F,0x0F,0x0F,0x0F,0x0F,0x0F,0x0F,0x0F,0x0F,0x0F,0x0F,0x0F};
static u32 check; static u16 fps[4]; static u8 low[4]; static u16 due;
#ifdef TIME
static u16 load[4];
#endif
static F4 void title(void) { u8 k; blank(); fill(0x2000,0x800,0); colours(C_TITLE); /* the head moves a little to both sides, so it stands in the page beside this one too */ for (k=0;k<2;++k) { u16 a=k?0x2400:0x2000; if (!k) put(a+32,logo_m+32,4*32); put(a+8*32,cat_m,17*32); put(a+0x3C0,title_a,64); } hide();
	row_of(6,6,"EMULATION BENCHMARKS",0); row_of(5,26,"YOU ARE BEING MEASURED",128); row_of(5,27,"YOU ARE BEING MEASURED",192); row_of(2,28,"VERSION",64); at(0x2000+28*32+10); P(0x2007)='0'+VERSION-32+64;
	bank_top[0]=B_t_title; bank_top[1]=B_t_title+2; bank_top[2]=B_font; bank_top[5]=B_logo; for (k=0;k<4;++k) sp_b[k]=sp_n[k]=B_cat+k; sp_b[4]=B_logo; for (k=0;k<3;++k) sp_b[5+k]=B_font+k; sp_latch[0]=58; sp_latch[1]=199-58-1; latch=58; evt=ev_split; sp_x[1]=0; x_top[1]=0;
	/* the sample channel goes to its middle slowly, else it knocks */ for (k=0;k<64;k+=2) { frame(); P(0x4011)=k; } P(0x4011)=64; frame(); music_on(); due=now()+(PART<0?240:12);
	for (p1=0;(s16)(now()-due)<0;++p1) { s8 s=sn(p1)>>5; things(); many(EYE_L+s,EYE_Y-1,3,1,LOOK_L,0); many(EYE_R+s,EYE_Y-1,3,1,LOOK_R,0); many(116,199,3,1,SYSTEM,0); things_end(); sp_x[0]=-s; ready=1; off_=0; wait_(); } }
static F4 void result(void) { u8 i,k,n,w; const u8* p=mouth_go; u32 c=check; blank(); fill(0x2000,0x800,0); colours(C_RESULT); put(0x2000,mouth_m,960); put(0x23C0,result_a,64); hide(); for (i=0;i<3;++i) bank_top[2+i]=B_font+i; bank_top[5]=B_mouth; sp_n[0]=B_mouth+1; sp_n[1]=B_mouth+2; x_top[1]=0; latch=78; sp_latch[1]=79; evt=ev_mouth;
	text(5,2,"YOU HAVE BEEN MEASURED"); text(4,3,"SCENE   NES FPS  LOWEST"); for (i=0;i<4;++i) { text(4,5+i,NAME[i]); number(19,5+i,fps[i],1); number(27,5+i,low[i],0); }
	text(4,10,"FULL SPEED SECONDS"); text(23,10,"41.9"); text(4,11,"SPEED % = 4193 / SECONDS");
	text(4,13,"SAME RUN CHECK"); hex(19,13,c); text(4,14,c==EXPECT?"AS IT SHOULD BE":"NOT AS IT SHOULD BE"); text(6,15,"THAT IS ALL OF YOU."); text(4,16,"NES"); text(18,16,"VERSION"); number(27,16,VERSION,0);
#ifdef TIME
	for (i=0;i<4;++i) number(10+i*5,12,load[i],0);
#endif
	show(); /* the teeth close in three steps, two rows in each picture */
	for (k=0;k<3;++k) { for (i=0;i<30;++i) frame(); while ((n=*p)) { frame(); P(0x2006)=p[2]; P(0x2006)=p[1]; p+=3; do P(0x2007)=*p++; while (--n); P(0x2006)=0; P(0x2006)=0; P(0x2005)=0; P(0x2005)=0; P(0x2000)=0xA0; } ++p; }
	for (;;) frame(); }
static COLD void scene(u8 n) { u16 start=due,t,from,f; u8 i=0,worst=60; blank(); prg(BANK_O+n); sc=n; rs=n*7919+1; pic=pos=0; x_top[1]=0; set_=0; ck=0; kat=0; a55=a68=a142=0; for (i=0;i<SPARKS;++i) kl[i]=0; i=done=done_=0; hide(); fill(0x2000,0x800,0); if (n==0) flight_in(); else if (n==1) race_in(); else if (n==2) crowd_in(); else battle_in();
	while ((s16)(now()-start)<SETUP); if (PART>=0) start=now()-SETUP; idle[0]=idle[1]=idle[2]=0; ready=0; 
	for (;pic<=PICS;++pic) { if (pic) wait_();
		/* the picture before is on the screen now */ if (pic==2) from=t=shown; else if (pic>2) { if (++i==60) { i=0; f=shown-from; from+=f; f=f>60?3600/f:60; if (f<worst) worst=f; } } if (pic==PICS) break;
		p1=pic; p3=p1+(u8)(p1<<1); a55+=55; a68+=68; a142+=142; if (n==0) flight(); else if (n==1) race(); else if (n==2) crowd(); else battle(); ready=1; if (!pic) off_=0; }
	t=shown-t; { u32 q=(u32)(PICS-2)*600/t; fps[n]=q>=599?600:q; } low[n]=worst;
#ifdef TIME
	load[n]=100-((u32)idle[0]|(u32)idle[1]<<8|(u32)idle[2]<<16)/8121;
#endif
	check=(check<<9|check>>23)^ck; check=check*31+ck; for (i=0;i<SPARKS;++i) check=(check<<3|check>>29)+kx[i]+ky[i]; check+=pos; check^=(u32)rs<<16;
	due=start+SLOT; if (PART<0) while ((s16)(now()-due)<0); else due=now()+1; }
int main(void) { u8 k; P(0x4015)=15; off_=1; P(0x2000)=0xA0; prg(BANK_O+4); title(); check=VERSION; if (PART>=0) for (;;) scene(PART); for (k=0;k<4;++k) scene(k); blank(); prg(BANK_O+4); result(); }
