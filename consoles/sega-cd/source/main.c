/* PurMark Emulation Benchmarks, "You are being measured", for the Genesis / Mega Drive. Four scenes that always play the same. It uses the hardware only, no library.
   Every scene is 600 steps, 60 a second, and every step is a new picture. The strings are calculated and drawn point by point by the processor. */
#ifndef PART
#define PART -1
#endif
#define VERSION 2
#include "game.h"
#include "load.h"
#include "assets.h"
#include "jokes.h"
#include "cdunit.h"
static const u32 EXPECT=0x958CE090;
#define STEPS 600
#define SLOT 630
#define SETUP 28
#define PLANE_A 0xC000
#define NOTHING 0xD000 /* an empty plane */
#define PLANE_B 0xE000
#define THINGS 0xF800
#define SHIFT 0xFC00
volatile u16 tick,hint_lines; volatile u32 hint_what; const u16* volatile road_; void hint_in(void);
/* before every line from FIRST_ on another line of a plane is chosen: at which line it begins (a multiple of 8), and for which plane */
#define LINES_FROM(y,plane) hint_lines=0x8A00|((y)/2-1); hint_what=0x23FC4000+(plane)*2; hint_in()
void* memset(void* d,int c,unsigned long n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,unsigned long n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }
static void reg(int r,int v) { VDP=0x8000|r<<8|v; }
#define TO_TILES 0x40000080
#define TO_COLOURS 0xC0000080
#define TO_SCROLL 0x40000090
static inline void copy(u32 kind,u16 to,const void* from,u16 n) { register u32 a __asm__("d0")=(u32)from; register u32 b __asm__("d1")=n; register u32 c __asm__("d2")=to; register u32 k __asm__("d3")=kind; __asm__ volatile("jsr copy_":"+d"(a),"+d"(b),"+d"(c),"+d"(k)::"d4","a0","cc","memory"); }
#define SQUARES(n,what) copy(TO_TILES,(n)*32,what,what##_SIZE)
static void colours(const void* p) { copy(TO_COLOURS,0,p,128); }
static void wipe(u16 to,u16 n) { VDPL=0x40000000|(u32)(to&0x3FFF)<<16|to>>14; for (n>>=2;n;--n) *(volatile u32*)0xC00000=0; }
static void frame(void) { u16 t=tick; while (tick==t); } static void until(u16 t) { while ((s16)(tick-t)<0); }
static u32 rs; static u16 rnd(void) { rs=rs*1103515245u+12345u; return rs>>16&0x7FFF; } static u16 below(u16 n) { return (u16)rnd()%n; }
static inline s16 sn(u16 a) { return sine[a&1023]; } static inline s16 cs(u16 a) { return sine[(a&1023)+256]; } /* 16384 is 1 */
static inline s32 mul_(s16 a,s16 b) { s32 r=a; __asm__("muls.w %1,%0":"+d"(r):"d"(b)); return r; }
#define MUL(a,b) mul_(a,b) /* the compiler would call its product of 32 bits */
static inline u16 quotient(u32 a,u16 b) { __asm__("divu.w %1,%0":"+d"(a):"d"(b)); return a; }
static inline s16 high(s32 v) { __asm__("swap %0":"+d"(v)); return v; }
static inline s16 wave(u16 a,s16 k) { return high(MUL(sn(a),k)<<2); } /* sine * k */

#ifdef TIME /* where the time goes: lines of the picture, added up */
static u32 part_time[8]; static u16 then_; static u16 now_(void) { u16 t,v; do { t=tick; v=*(volatile u8*)0xC00008; } while (t!=tick); return t*262+(v>=224?v-224:v+38); }
#define T(k) { u16 n_=now_(); part_time[k]+=(u16)(n_-then_); then_=n_; }
#else
#define T(k)
#endif
/* ---- the CD unit: its processor plays the music from the disc and gives the unit's chips work (sub.c) */
#define CD8(a) (*(volatile u8*)(0xA12000+(a)))
#define CD16(a) (*(volatile u16*)(0xA12000+(a)))
static u16 orders_;
static int cd_there(void) { u32 v=*(volatile u32*)0x400100; return v==0x53454741||v==0x45534147; } /* "SEGA": the unit's own memory answers; PicoDrive without system files has it with every two letters turned round */
static void cd(u16 what,u16 part) { CD16(0x12)=part; CD16(0x10)=++orders_<<8|what; }
static void cd_copy(u32 to,const u8* a,const u8* end) { volatile u32* o=(volatile u32*)(0x420000+to); for (const u32* p=(const u32*)a;p<(const u32*)end;) *o++=*p++; }
static void cd_start(void) { /* the sound processor is not used: it stays stopped, and the small tone chip is made silent */
	*(volatile u16*)0xA11100=0x100; *(volatile u16*)0xA11200=0x100; *(volatile u8*)0xC00011=0x9F; *(volatile u8*)0xC00011=0xBF; *(volatile u8*)0xC00011=0xDF; *(volatile u8*)0xC00011=0xFF;
	CD16(2)=0xFF00; CD8(1)=3; CD8(1)=2; CD8(1)=0; for (volatile u16 i=0;i<2000;++i); do CD8(1)=CD8(1)&1|2; while (!(CD8(1)&2));
	CD16(2)=0; cd_copy(0,sub_,sub_end);
	u32 n=fart_end-fart_; for (u16 k=1;n;++k) { u32 m=n<0x20000?n:0x20000; CD16(2)=k<<6; cd_copy(0,fart_+(k-1)*0x20000UL,fart_+(k-1)*0x20000UL+m); n-=m; }
	CD16(2)=0; CD16(0x10)=0; CD16(0x20)=0; do CD8(1)=1; while (!(CD8(1)&1)); while (CD16(0x20)!=0x1234);
	do CD8(3)=2; while (!(CD8(3)&2)); /* the shared memory goes to the CD unit, which draws in it: without this its processor would wait for it for good */ }

/* ---- the 80 things in front, and what goes to the picture memory between two pictures */
typedef struct { u16 y; u8 size,next; u16 what,x; } Thing; Thing thing_[80+32],*free_; static u16 step,sc;
#define FRONT 0x8000
#define PAL_(n) ((n)<<13)
#define MIRROR 0x800
static inline void put(const Img* i,u16 what,s16 x,s16 y) { register const Img* a __asm__("a0")=i; register s16 b __asm__("d0")=x; register s16 c __asm__("d1")=y; register u16 d __asm__("d2")=what; __asm__ volatile("jsr put_":"+a"(a),"+d"(b),"+d"(c),"+d"(d)::"d3","d4","a1","cc","memory"); }
/* one that is a single piece, and surely not at the left edge of the screen (x -128 would hide others) */
static inline void put1(const Pc* p,u16 what,s16 x,s16 y) { Thing* t=free_; t->y=y+128+p->y; t->size=p->size; *(s32*)&t->what=((u32)what<<16)+(s32)(s16)(x+128)+p->what_x; free_=t+1; }
static void send_things(void) { u16 n=free_-thing_; if (!n) { thing_[0].y=0; thing_[0].x=0; n=1; } if (n>80) n=80; thing_[n-1].next=0; copy(TO_TILES,THINGS,thing_,n*8); if (n<80) thing_[n-1].next=n; }
static struct { const void* from; u16 to,n; } order[24]; static u16 orders,room; /* room: bytes that still fit into this gap */
static int send(const void* from,u16 to,u16 n) { if (n+90>room||orders>=24) return 0; room-=n+90; order[orders].from=from; order[orders].to=to; order[orders].n=n; ++orders; return 1; }
typedef struct { const Img* now; u16 at; } Place; /* squares that always hold the picture that is shown just now */
static const Img* show_in(Place* p,const Img* i) { if (p->now!=i&&(send(i->data,p->at*32,i->squares*32)||!p->now)) p->now=i; return p->now; }
/* a large one takes several pictures to send: it goes to a second place while the first is shown */
typedef struct { const Img *now,*next; u16 at,size,half,sent; } Large; static void large_show(Large* p,const Img* i,u16 most,u16 early) { /* early: get it now, but do not show it yet */ if (!p->next) { if (p->now==i) return; p->next=i; p->sent=0; } u16 n=p->next->squares*32-p->sent; if (n>most) n=most; if (n+90>room) n=room>350?room-90&~31:0; if (!n&&(early||p->sent<p->next->squares*32)) return; if (n&&!send(p->next->data+p->sent,(p->at+(p->half?0:p->size))*32+p->sent,n)) return; p->sent+=n; if (p->sent>=p->next->squares*32&&!(early&&p->next==i)) { p->now=p->next; p->next=0; p->half^=1; } }
static inline u16 large_at(const Large* p) { return p->at+(p->half?p->size:0); }

/* ---- the strings */
/* ---- the strings: strings.py draws them, 8 points at a time, into squares that are taken when a string enters them */
void hint_columns(const void*); extern u32 slots[(WIRES+1)*16]; u16 squares[36*64],free_list[WIRES],free_squares,named[800],*names_,live[WIRES*2+4],*live_end; static u16 wire_at,used,wire_plane,wire_look; u8 wire_turn;
enum { STEEL,THICK,GOLD,CABLE_ };
void whisk_(const s8* table,int x,int y,int angle,int kind); void bent_(int x0,int y0,int x1,int y1,int x2,int y2,int kind,int fine); void straight_(int x0,int y0,int x1,int y1,int kind); int wires_end_(void);
static const u16* under_; static u16 under_end; /* what stands there when no string does */
static void wires_on(u16 at,u16 plane,u16 many,u16 look) { wire_at=at; wire_plane=plane; wire_look=look; used=0; under_=0; memset(squares,0,sizeof squares); wire_turn=0; memset(slots,0,sizeof slots); for (u16 y=0;y<36;++y) for (u16 x=0;x<64;++x) if (y<4||y>=32||x<8||x>=48) squares[y*64+x]=32; for (u16 i=0;i<many-1;++i) free_list[i]=(many-i)*32; free_squares=(many-1)*2; live_end=live; names_=named; }
static void wires_begin(void) { if (used) wipe_buf(slots+8,used); }
static void wires_end(void) { u16 last=wires_end_(); used=last>1?last-1:0; if (used) { order[orders].from=slots+8; order[orders].to=wire_at*32; order[orders].n=used*32; ++orders; u16 n=used*32+90; room=room>n?room-n:0; if (sc==3&&room>1700&&step) room=1700; } }
static void wires_send(void) { u16 base=wire_plane-4*128-16,a=wire_look+wire_at-2; for (const u16* p=named;p<names_;p+=2) { u16 t=base+p[0]; *(volatile u16*)0xC00004=0x4000|t&0x3FFF; *(volatile u16*)0xC00004=t>>14; DATA=p[1]?a+(p[1]>>5):under_&&p[0]<under_end?under_[p[0]-4*128-16>>1]:0; } names_=named; }

/* ---- the bar at the top: how far the scene is */
#define HUD 2004
#define FONT 1344
static const u16 ROOM[4]={5300,4700,4300,4300}; /* in 38 lines between two pictures fit 7,790 bytes; the start of every order costs about 90 */
static u16 bar_n; static u32 bars[64]; static u8 bar_new; static const Pc bar_p[2]={PC(0,0x0C,0,0),PC(0,0x0C,4,32)}; static const Img bar_i={2,8,0,bar_p,bar_p}; static const u8 BAR[4][2]={{7,8},{7,8},{1,2},{4,7}};
static void hud(void) { put(&bar_i,FRONT|PAL_(3)|HUD,250,11); u16 n=1+quotient((u32)step*56,STEPS); if (n==bar_n) return; bar_n=n; bar_new=1; u32 c=BAR[sc][0],d=BAR[sc][1]; for (u16 t=0;t<8;++t) { u32 v=0; for (u16 x=0;x<8;++x) v=v<<4|(t*8+x>57?0:t*8+x&&t*8+x<=n?c:d); u32* p=bars+t*8; p[0]=p[7]=p[6]=0; for (u16 y=2;y<5;++y) p[y]=v; v=0; for (u16 x=0;x<8;++x) v=v<<4|(t*8+x>57?0:d); p[1]=p[5]=v; } }

/* ---- what all scenes share */
typedef struct { s16 x,y,vx,vy; u16 timer,hit; s16 a,b; } Act; static Act act[32]; static s16 nact; static s16 shift[448]; static u32 hash;
#define same(p,n,v) fill_(p,v,n)
static u16 beat(void) { return step&15; } /* the music has 180 beats a minute: 20 steps; the picture moves with 15 to 16 */

/* the master's camera, step by step. One place in the world, in 64ths, becomes a point of the screen in 16ths; deep: how far away, 256 is one. 0: behind the camera */
typedef struct { s16 a[9],none; s32 x,y,d; } Cam; static const Cam* cam_; static s16 px_,py_; static u16 deep_;
static inline int project(s16 x,s16 y,s16 z) { const Cam* c=cam_; s32 d=c->d+MUL(c->a[6],x)+MUL(c->a[7],y)+MUL(c->a[8],z); if (d<3<<20) return 0; u16 D=d>>12; deep_=D; s32 n=c->x+MUL(c->a[0],x)+MUL(c->a[1],y)+MUL(c->a[2],z); s32 m=c->y+MUL(c->a[3],x)+MUL(c->a[4],y)+MUL(c->a[5],z); __asm__("divs.w %1,%0":"+d"(n):"d"(D)); __asm__("divs.w %1,%0":"+d"(m):"d"(D)); px_=n; py_=m; return 1; }

/* FLIGHT: a cat falls upward out of its own mouth, over a land of loudspeakers. People are the mountains. */
#define F_MAX 90
static Large big; static u16 load(const Img* i,u16 at) { copy(TO_TILES,at*32,i->data,i->squares*32); return at+i->squares; }
static u16 base_; static const Cam* const flight_cams=(const Cam*)flight_cam; static u16 land_[2][36]; static u8 flip; static Place board;
static void flight_in(void) { SQUARES(1,flight_t); SQUARES(LAND,flight_land); SQUARES(SKY_AT,sky_t); copy(TO_TILES,FILM*32,flight_film,8*1280); copy(TO_TILES,PLANE_B,flight_m,4096); wipe(PLANE_A,4096); copy(TO_TILES,PLANE_A,sky_m,sky_m_SIZE); colours(pal_flight); wires_on(FLIGHT_AT,PLANE_A,F_MAX,FRONT|PAL_(3)); under_=(const u16*)sky_m; under_end=4*128+16+sky_m_SIZE;
	big=(Large){&chain_[0],0,FLIGHT_CHAIN,CHAIN_MOST,0,0}; load(&chain_[0],FLIGHT_CHAIN); for (u16 i=0;i<6;++i) load(&speak_[i],speak_at[i]); board=(Place){0,FLIGHT_EYE}; base_=99; memset(shift,0,sizeof shift); LINES_FROM(192,1);
	nact=SPARKS; for (u16 i=0;i<nact;++i) act[i].timer=0; }
/* sparks: they rise, slow down and fall */
static void flight(void) { u16 born=!(step&3); for (Act* a=act;a<act+nact;++a) { if (!a->timer) { if (!born) continue; born=0; a->timer=118; a->x=((s16)(rnd()&2047)-1024)+192; a->y=192+(rnd()&511)+(rnd()&127); a->a=((s16)(rnd()&2047)-1024)+384; a->vx=(s16)(rnd()&7)-4; a->vy=26; a->b=(s16)(rnd()&7)-4; } a->timer--; a->x+=a->vx; a->a+=a->b; a->vy-=1; a->y+=a->vy>>3; if (a->y<6) { a->y=6; a->vy=-a->vy>>1; } hash=(hash<<1|hash>>31)+a->y; } }
static s16 wh_[HEADS][42]; static void whiskers(const s16* h,s16* o) { /* seven, wound like the strings of a guitar, the low one gold. h: how the head's own x, y, z lie on the screen; o: 3 points of each, seen from its middle */
	const s16* w=whisker; h+=2; for (u16 i=21;i;--i,w+=3) { *o++=(MUL(h[0],w[0])+MUL(h[1],w[1])+MUL(h[2],w[2]))>>11; *o++=(MUL(h[3],w[0])+MUL(h[4],w[1])+MUL(h[5],w[2]))>>11; } }
typedef struct { const Img* i; u16 what; s16 x,y; } Box_; static Box_ box_[8][9]; static u8 boxes[8]; /* rows, by their number in the world */
/* one row of loudspeakers: which can be seen, where, how large */
static void row_in(u16 j,s16 tr,s16 cx) { const s16* e=(const s16*)speakers+(base_+j)*52; Box_* o=box_[base_+j&7]; for (u16 i=13;i;--i,e+=4) { s16 x=e[0],dx=x-cx; if (dx>38*64) break; if (dx<-38*64) continue; s16 z=e[2]-tr; if (z>18*64||z<-7*64||x<384&&x>-384) continue; s16 w=z+20*64; if (dx>w||dx<-w) continue; s16 y=e[1]; if (z<14*64&&x<14*64&&x>-14*64) y-=MUL(14*64-z,27)>>6; if (!project(x,y,z)) continue; s16 s=e[3],m=s<0; if (m) s=-s; w=z+17*64>>2; if (dx>w) m=1; else if (dx<-w) m=0; u16 h=quotient((u32)(u16)s<<8,deep_); if ((py_>>4)-(s16)h>=224) continue; if (h>127) h=127; u16 q=speak_size[h]; o->i=&speak_[q]; o->what=FRONT|PAL_(2)|(m?MIRROR:0)|speak_at[q]; o->x=px_>>4; o->y=py_>>4; ++o; } boxes[base_+j&7]=o-box_[base_+j&7]; }
static void flight_out(void) { cam_=flight_cams+step; hud(); /* strings in one step, loudspeakers in the other: neither moves by a whole point in one step */
	if (!(step&1)||!step) { const s16* h=(const s16*)heads_at+step*24; wires_begin(); for (u16 n=0;n<HEADS;++n,h+=8) { if (!step) whiskers(h,wh_[n]); s16 X=h[0]>>4,Y=h[1]>>4; if (Y<-30||Y>240) continue; const s16* p=wh_[n]; for (u16 i=0;i<7;++i,p+=6) bent_(X+p[0],Y+p[1],X+p[2],Y+p[3],X+p[4],Y+p[5],i==6?GOLD:STEEL,0); } wires_end(); } else { u16 n=step>>1&3; const s16* h=(const s16*)heads_at+step*24; for (u16 i=0;i<HEADS;++i) if (h[24+i*8+1]<h[i*8+1-24]-256) n=i,h+=24; /* another head is in the picture from the next step on */ if (n<HEADS) whiskers(h+n*8,wh_[n]); } T(1)
	/* the land with everything on it that is far away: one row of squares in every step */ { u16 r=quotient(step,10),k=step-r*10; if (k<8&&r<60) send(flight_film+(((u32)r*8+k)*1280),(FILM+k*40)*32,1280); }
	/* the chain */ { u16 r=quotient(step,CHAIN_STEPS),k=step-r*CHAIN_STEPS; if (!k&&step&&r<CHAINS) { big.now=&chain_[r]; big.next=0; big.half^=1; } else if (r+1<CHAINS) large_show(&big,&chain_[r+1],k>7?3000:step&1?2300:900,1); put(big.now,FRONT|large_at(&big),160,0); } T(2)
	/* the loudspeakers, near ones first. The far rows take turns, they hardly move in one step */ { s16 tr=quotient((u32)step*64,15),cx=192+(high(MUL(sn(quotient((u32)step*128,150)),192)<<2)); u16 b=quotient(tr,384); u16 all=!step,new_=b!=base_; base_=b; for (u16 j=0;j<6;++j) { if (all||new_&&j==5||(step&1)&&(j<2||((step>>1)+j&1))) row_in(j,tr,cx); for (Box_ *o=box_[b+j&7],*e=o+boxes[b+j&7];o<e;++o) { if (o->i->n==1) put1(o->what&MIRROR?o->i->q:o->i->p,o->what,o->x,o->y); else put(o->i,o->what,o->x,o->y); } } }
	T(3) /* the eye in the sky */ { static const u8 L[8]={0,1,1,0,0,2,2,0}; static s16 X,Y; u16 k=step&127,e=k>118?(k<121||k>124?3:4):L[step>>6&7]; const Img* i=show_in(&board,&feye_[e]); if (!step||(step&3)==1) project(15*64,15*64+(sn(quotient(step*17,8))>>8),34*64),X=px_>>4,Y=py_>>4; put(i,FRONT|PAL_(2)|board.at,X,Y); }
	{ static s16 at[SPARKS][2]; for (u16 i=0;i<SPARKS;++i) { Act* a=act+i; if (!a->timer) continue; if (step&1||a->timer>116) { if (project(a->x,a->y,a->a)&&px_>0&&px_<320*16&&py_>0&&py_<224*16) at[i][0]=px_>>4,at[i][1]=py_>>4; else at[i][0]=0; } if (at[i][0]) put1(spark_[a->timer<40].p,FRONT|PAL_(3)|SPARK_AT+(a->timer<40),at[i][0],at[i][1]); } }
	T(4) /* the clouds drift; the strings sway, most in their middle */ if (step&1) { u32* o=(u32*)shift; s32 c=-((s32)step*2700),dc=-(c>>5); s16 v=0,d=sn(step*9)>>8,e=-d>>4; for (u16 y=0;y<128;y+=4) { v+=d; d+=e; u32 k=(u32)(u16)(v>>6)<<16|(u16)high(c); *o++=k; *o++=k; *o++=k; *o++=k; c+=dc; } }
	/* the land in front */ { u16* o=land_[flip]; u16 t=quotient((u32)step*1024,100); const u16* p=land_at; for (u16 i=0;i<32;++i) *o++=((*p++)+t>>4&63)-i&255; o[0]=o[1]=o[-1]; } }
static void flight_show(void) { if (step&1) copy(TO_TILES,SHIFT,shift,512); VDPL=0x40000010; *(volatile u32*)0xC00000=0; road_=land_[flip]; flip^=1; }

/* RACE: a road made of tongue between teeth. Every car is driven by a smaller car. The finish line apologizes and walks backwards */
static u16 stripe[2][ROAD_LINES+2]; static const u16* sway_; static inline void memcpy_(void* d,const void* s,u16 n) { u32* o=d; const u32* p=s; for (n>>=4;n;--n) { *o++=*p++; *o++=*p++; *o++=*p++; *o++=*p++; } } static Large tower[6],gate,wall;
static const Img* const TOWER[6]={tower0_,tower1_,tower2_,tower3_,tower4_,tower5_}; static const u8 TOWERS[6]=TOWERS_N;
static void race_in(void) { SQUARES(1,race_t); SQUARES(ROAD_AT,road_t); reg(16,0x11); wipe(PLANE_A,8192); copy(TO_TILES,PLANE_B,race_m,4096); copy(TO_TILES,PLANE_A+(FIRST>>3)*128,road_m,ROAD_ROWS*128); copy(TO_TILES,PLANE_A+32*128,road_m+ROAD_ROWS*128,ROAD_ROWS*128);
	for (u16 i=0;i<TOOTH_KINDS;++i) load(&tooth_[i],tooth_at[i]); for (u16 i=0;i<6;++i) tower[i]=(Large){TOWER[i],0,tower_place[i][0],tower_place[i][1],0,0},load(TOWER[i],tower_place[i][0]); gate=(Large){fin_,0,FIN_AT,FIN_MOST,0,0}; load(fin_,FIN_AT); wall=(Large){far_,0,FAR_AT,FAR_MOST,0,0}; load(far_,FAR_AT); board=(Place){0,RACE_EYE};
	colours(pal_race); reg(7,0); LINES_FROM(FIRST,0); nact=SPARKS; for (u16 i=0;i<nact;++i) act[i].timer=0; memset(shift,0,sizeof shift); }
/* sparks: from under the wheels */
static void race(void) { u16 born=!(step&1); for (Act* a=act;a<act+nact;++a) { if (!a->timer) { if (!born) continue; born=0; a->timer=40+(rnd()&31); a->x=(rnd()&1?192:-192)+(s16)(rnd()&63)-32; a->y=102; a->a=(s16)below(1280)-128; a->vx=(s16)(rnd()&15)-8; a->vy=10+(rnd()&7); a->b=-12; } a->timer--; a->x+=a->vx>>1; a->a+=a->b; a->vy-=1; a->y+=a->vy>>1; if (a->y<70) { a->y=70; a->vy=-a->vy>>1; } hash=(hash<<1|hash>>31)+a->y; } }
/* a film: the next picture is sent while this one is shown */
static void film(Large* p,const Img* first,u16 now,u16 next,u16 most) { const Img* i=first+now; if (p->next==i&&p->sent>=i->squares*32) p->now=i,p->next=0,p->half^=1; else if (p->now!=i) large_show(p,i,1664,0); if (p->now==i) large_show(p,first+next,most,1); }
static void race_out(void) { cam_=(const Cam*)race_cam+step; hud();
	{ static const u8 L[8]={0,1,1,0,0,2,2,0}; u16 k=step&127,e=k>118?(k<121||k>124?3:4):L[step>>6&7]; const Img* i=show_in(&board,&reye_[e]); project(eye_xyz[0],eye_xyz[1],eye_xyz[2]); put(i,FRONT|PAL_(2)|board.at,px_>>4,py_>>4); }
	/* what is sent */ { u16 k=quotient((u32)step,41); k=step-k*41; if (step&1) k=k?k-1:40; u16 n=k+2; if (n>40) n-=41; film(&wall,far_,k,n,2592); for (u16 i=0;i<6;++i) { u16 e=tower_steps[i],q=quotient(step,e); film(&tower[i],TOWER[i],q,q+1<TOWERS[i]?q+1:q,i?448:960); } u16 q=quotient(step,10); if (q>59) q=59; film(&gate,fin_,q,q<59?q+1:q,320); } T(1)
	/* the road: which of the two pictures of it every line takes, and how far it lies aside */ { s16 w=16+(wave(quotient(step*20,9),16)); sway_=(const u16*)road_sway+w*(ROAD_LINES*2); u16 t=step-quotient(step,1530)*1530; t=quotient(MUL(t,20)>>0,3); t-=quotient(t,51)*51; memcpy_(stripe[flip],(const u16*)road_stripe+t*ROAD_LINES,ROAD_LINES*2); stripe[flip][ROAD_LINES]=0; } T(2)
	/* near things first */ { s16 tr=quotient(step*88,15); u16 f=quotient(tr,160); s16 z=-12*64-(tr-f*160); const s16* tw=(const s16*)towers+step*18; s16 zt=0;
		for (;z<4*64-26;z+=160) { if (zt==0&&z>tw[2]) { zt=1; if (project(tw[0],tw[1],tw[2])) put(tower[0].now,FRONT|PAL_(2)|large_at(&tower[0]),px_>>4,py_>>4); } if (zt==1&&z>tw[5]) zt=2,project(tw[3],tw[4],tw[5]),put(tower[1].now,FRONT|PAL_(2)|large_at(&tower[1]),px_>>4,py_>>4);
			u16 k=z+14*64>>3; s16 x=road_x[k],y=road_y[k]; for (s16 q=-550;q<=550;q+=1100) if (project(x+q,y,z)) { s16 X=px_>>4; if (X<-64||X>384) continue; u16 d=deep_>>6; u16 j=tooth_size[d>95?95:d]; put(&tooth_[j],FRONT|tooth_at[j]|(q>0?MIRROR:0),X,py_>>4); } }
		if (zt<1&&project(tw[0],tw[1],tw[2])) put(tower[0].now,FRONT|PAL_(2)|large_at(&tower[0]),px_>>4,py_>>4); if (zt<2&&project(tw[3],tw[4],tw[5])) put(tower[1].now,FRONT|PAL_(2)|large_at(&tower[1]),px_>>4,py_>>4);
		const s16* g=(const s16*)finish+step*3; u16 done=0; tw+=6; for (u16 i=2;i<6;++i,tw+=3) { if (!done&&g[2]<tw[2]) { done=1; if (project(g[0],g[1],g[2])) put(gate.now,FRONT|PAL_(2)|large_at(&gate),px_>>4,py_>>4); } if (project(tw[0],tw[1],tw[2])) put(tower[i].now,FRONT|PAL_(2)|large_at(&tower[i]),px_>>4,py_>>4); } if (!done&&project(g[0],g[1],g[2])) put(gate.now,FRONT|PAL_(2)|large_at(&gate),px_>>4,py_>>4); }
	put(wall.now,FRONT|large_at(&wall),160-(wave(quotient(step*20,9),12)),0); T(3)
	for (u16 i=0;i<SPARKS;++i) { Act* a=act+i; if (!a->timer||a->a<-12*64) continue; s16 k=a->a+14*64>>3; if (k<0||k>399) continue; if (project(a->x+road_x[k],a->y+road_y[k],a->a)&&px_>0&&px_<320*16&&py_>0&&py_<224*16) put1(spark_[a->timer<20].p,FRONT|PAL_(3)|SPARK_AT+(a->timer<20),px_>>4,py_>>4); } T(4) }
static void race_show(void) { copy(TO_TILES,SHIFT+FIRST*4,sway_,ROAD_LINES*4); VDPL=0x40000010; *(volatile u32*)0xC00000=0; road_=stripe[flip]; flip^=1; }

/* CROWD: the microphone tells the jokes, the cat is only its stand. The laughter comes late, on its own legs */
static Large stand,voice,laugh; static u16 fold[10]; static s16 side_; static s16 cats_v[20]; static u16 turned;
static void crowd_in(void) { SQUARES(1,crowd_t); SQUARES(CATS_AT,cats_t); copy(TO_TILES,PLANE_B,crowd_m,4096); wipe(PLANE_A,4096); copy(TO_TILES,PLANE_A+(CATS_LINE>>3)*128,cats_m,cats_m_SIZE); stand=(Large){stand_,0,STAND_AT,STAND_MOST,0,0}; load(stand_,STAND_AT); voice=(Large){voice_,0,VOICE_AT,VOICE_MOST,0,0}; load(voice_,VOICE_AT); laugh=(Large){laugh_,0,LAUGH_AT,LAUGH_MOST,0,0}; load(laugh_,LAUGH_AT); load(&light_[2],load(&light_[1],load(&light_[0],LIGHT_AT))); load(fly_,FLY_AT); colours(pal_crowd); reg(12,0x89); reg(11,7); reg(7,0); turned=0; memset(shift,0,sizeof shift); nact=SPARKS; for (u16 i=0;i<nact;++i) act[i].timer=0; }
/* dust in the light: it sinks */
static void crowd(void) { u16 born=!(step&7); for (Act* a=act;a<act+nact;++a) { if (!a->timer) { if (!born) continue; born=0; a->timer=118; a->x=(s16)(rnd()&1023)-512; a->y=320+(rnd()&511); a->a=256+(s16)(rnd()&511)-256; a->vx=(s16)(rnd()&7)-4; a->vy=0; a->b=(s16)(rnd()&7)-4; } a->timer--; a->x+=a->vx>>1; a->a+=a->b>>1; if (step&1) a->vy-=1; a->y+=a->vy>>4; if (a->y<6) a->y=6; hash=(hash<<1|hash>>31)+a->y+a->x; } }
#define OVER (FRONT|PAL_(3)|LIGHT_AT) /* its colour makes brighter what lies behind it */
static void crowd_out(void) { cam_=(const Cam*)crowd_cam+step; hud(); u16 t=step; const s16* w=(const s16*)crowd_at+MUL(step,3);
	{ u16 q=quotient(t,3); film(&voice,voice_,q,q+1<VOICE_N?q+1:q,1100); q=t>>3; film(&stand,stand_,q,q+1<STAND_N?q+1:q,512); if (t>=170) { s16 k=t<180?0:quotient(t-180,5); film(&laugh,laugh_,k,k+1<LAUGH_N?k+1:k,512); } } T(1)
	/* what flies in front */ if (t>=FLY_A&&(t<=FLY_B||t>=FLY_C)) { const s16* f=(const s16*)flying+MUL(t<=FLY_B?t-FLY_A:t-FLY_C+FLY_B-FLY_A+1,28); for (u16 i=14;i;--i,f+=2) if ((u16)(f[0]+8)<336&&(u16)(f[1]+8)<240) put1(fly_[0].p,FRONT|PAL_(3)|FLY_AT,f[0],f[1]); }
	/* the smoke lies over it all, the beam turns */ { s16 a=wave(quotient(t*17,5),20); const Img* i=&light_[1]; u16 first=OVER+light_[0].squares; for (u16 k=0;k<6;++k) { static const s16 X[6]={20,300,215,40,285,120}; static const u8 Y[6]={92,90,104,134,136,128}; put(i+(k&1),first+(k&1?light_[1].squares:0),X[k]+(k&1?a:-a),Y[k]+(sn(t*3+k*170)>>13)); }
		s16 x=wave(quotient(t*17,10),70); s32 X=165L<<16,d=(s32)(x)*(65536/9); for (u16 y=0;y<144;y+=16,X+=d) put(&light_[0],OVER,high(X)-12,y); }
	if (project(w[0],w[1],7*64+38)) { put(voice.now,FRONT|PAL_(3)|large_at(&voice),px_>>4,py_>>4); put(stand.now,FRONT|PAL_(3)|large_at(&stand),px_>>4,py_>>4); }
	if (t>=180&&project(w[2],83,346)&&px_<370*16) put(laugh.now,FRONT|PAL_(3)|large_at(&laugh),px_>>4,py_>>4); T(2)
	for (u16 i=0;i<SPARKS;++i) { Act* a=act+i; if (a->timer&&project(a->x,a->y,a->a)&&px_>0&&px_<320*16&&py_>0&&py_<200*16) put1(spark_[1].p,FRONT|PAL_(3)|SPARK_AT+1,px_>>4,py_>>4); }
	/* the camera goes to one side: every line of the cats by as much as its distance asks for. Each column of them laughs for itself */ { side_=sn(quotient((u32)t*1024,1000)); s16 up=cats_up[t]; const s16* m=cats_side+16+up; u32* s=(u32*)shift+CATS_LINE; s16 k=side_>>1; s16 b=wall_side[t]-96; for (u16 y=224-CATS_LINE;y;--y) { s16 v=high(MUL(*m++,k)>>3)-96; *s++=(u32)(u16)v<<16|(u16)b; } fill_(shift,(u32)(u16)-96<<16|(u16)b,CATS_LINE/8*8);
		u16 on=(t>192&&t<234)||t>552; u16 p=quotient((u32)t*2253,60); for (u16 i=0;i<20;++i,p+=397) { s16 h=0; if (on) { h=sn(p)>>12; if (h<0) h=-h; } else h=sn(t*3+p)>13000; cats_v[i]=-up+h; } } T(3)
	if (!(t&3)) { u16 k=t>>3; k=quotient((u32)t*72,600); while (k>=60) k-=60; memcpy(fold,(const u16*)folds+k*10,20); } if (t>=474&&!turned&&send(cats_m2,PLANE_A+(CATS_LINE>>3)*128,cats_m2_SIZE)) turned=1; }
static void crowd_show(void) { copy(TO_TILES,SHIFT,shift,896); VDPL=0x40000010; s16 b=-wall_up[step]; for (u16 i=0;i<20;++i) *(volatile u32*)0xC00000=(u32)(u16)cats_v[i]<<16|(u16)b; VDPL=0xC0220000; for (u16 i=0;i<10;++i) DATA=fold[i]; }

/* BATTLE: the band plays at its own funeral. What hangs on the strings of the guitar was somebody */
static Place man[4],kit[7]; static const Img* const KIT[7]={kit0_,kit1_,kit2_,kit3_,kit4_,kit5_,kit6_}; static u32 cols_[20],cols2[20]; static struct { s16 x,y; u16 what; const Img* i; } beam[12];
static void battle_in(void) { SQUARES(1,battle_t); SQUARES(FRAME_AT,frame_t); SQUARES(PIT_AT,pit_t); copy(TO_TILES,SCREEN_AT*32,screens,SCREEN_BYTES); copy(TO_TILES,FIRE_AT*32,fires,FIRE_BYTES); copy(TO_TILES,PLANE_B,battle_m,4096); copy(TO_TILES,PLANE_A,frame_m,4096); wires_on(BATTLE_AT,PLANE_A,WIRES,FRONT|PAL_(3)); under_=(const u16*)frame_m; under_end=4*128+16+PIT_ROW*128;
	for (u16 i=0;i<4;++i) man[i]=(Place){0,man_sq[i]}; for (u16 i=0;i<7;++i) kit[i]=(Place){0,kit_at[i]}; for (u16 i=0;i<5;++i) load(&beam_[i],beam_at[i]); colours(pal_battle); reg(7,0); reg(11,7); memset(shift,0,sizeof shift); nact=SPARKS; for (u16 i=0;i<nact;++i) act[i].timer=0; }
/* sparks out of the fire */
static void battle(void) { u16 born=!(step&1); for (Act* a=act;a<act+nact;++a) { if (!a->timer) { if (!born) continue; born=0; a->timer=60; a->x=((s16)((rnd()&3)<<1)-3)*205+(s16)(rnd()&63)-32; a->y=32; a->a=768; a->vx=(s16)(rnd()&7)-4; a->vy=88+(rnd()&63); a->b=(s16)(rnd()&7)-4; } a->timer--; a->x+=a->vx; a->a+=a->b; a->vy-=4; a->y+=a->vy>>3; if (a->y<6) { a->y=6; a->vy=-a->vy>>1; } hash=(hash<<1|hash>>31)+a->y+a->x; } }
static void battle_out(void) { cam_=(const Cam*)battle_cam+step; hud(); u16 t=step; s16 side=sn(quotient((u32)t*2048,1500)); u16 r6=quotient(t,6),k6=t-r6*6;
	/* the frame leans when the camera goes aside; below it the audience jumps */ if (!(t&1)||!t) { s32 y=(s32)MUL(side,FRAME_LEAN)*4,d=0; s16 lean=high(MUL(side,FRAME_LEAN)<<2); s32 v=-((s32)frame_up[t]<<12)+MUL(lean,152),dv=MUL(lean,16); u16 b=-stage_up[t]; for (u16 i=0;i<20;++i,v-=dv) cols_[i]=(u32)(u16)((v+2048)>>12)<<16|b; (void)y; (void)d; }
	else { u16 b=-stage_up[t],p=quotient((u32)t*2048,60); s16 u=PIT_ROW*8-PIT_TOP-pit_up[t]-4; for (u16 i=0;i<20;++i,p+=62) { s16 h=sn(p)>>11; if (h<0) h=-h; cols2[i]=(u32)(u16)(u+h)<<16|b; } }
	/* the strings, pulled out one after the other, and what they hold */ { const s16* q=(const s16*)hang+MUL(t,14); for (u16 i=0;i<7;++i,q+=2) { const Img* m=kit[i].now; if (!t||(t&7)==i) { u16 n=quotient(t+i,50); if (n>11) n=11; m=show_in(&kit[i],KIT[i]+n); } put(m,FRONT|PAL_(2)|kit[i].at,q[0],q[1]); } } T(1)
	if (!(t&1)||!t) { wires_begin(); /* the columns of this plane lean, the strings must not */
		#define IN(x) ((s16)(cols_[(u16)((x)<0?0:(x)>319?319:(x))>>4]>>16))
		const s16* q=(const s16*)rope+MUL(t>>1,42); for (u16 i=0;i<7;++i,q+=6) bent_(q[0],q[1]+IN(q[0]),q[2],q[3]+IN(q[2]),q[4],q[5]+IN(q[4]),i==0?GOLD:STEEL,0);
		wires_end(); } T(2)
	{ static s16 at[4][2]; u16 k=quotient(t,3),r3=t-k*3; k-=quotient(k,10)*10; for (u16 i=0;i<4;++i) { const Img* m=!t||r3==i||i==3&&!r3?show_in(&man[i],&man_[i*10+k]):man[i].now; if (!t||(t&3)==i) if (project(man_at[i][0],0,man_at[i][1])) at[i][0]=px_>>4,at[i][1]=py_>>4; put(m,FRONT|PAL_(3)|man[i].at,at[i][0],at[i][1]); } }
	/* the screens and the fire: one row of squares in every step */ { static u8 now; u16 q=screen_at[r6>99?99:r6]; if (!t) now=0; if (k6<5&&r6&&q!=screen_at[r6-1]) send(screens+(MUL(q,5)+k6)*(SCREEN_BYTES/5),SCREEN_AT*32+k6*(SCREEN_BYTES/5),SCREEN_BYTES/5); (void)now; u16 f=r6&FIRES-1; send(fires+(MUL(f,6)+k6)*(FIRE_BYTES/6),FIRE_AT*32+k6*(FIRE_BYTES/6),FIRE_BYTES/6); }
	{ static s16 at[SPARKS][2]; for (u16 i=0;i<SPARKS;++i) { Act* a=act+i; if (!a->timer) continue; if (t&1||!t) { if (project(a->x,a->y,a->a)&&px_>0&&px_<320*16&&py_>0&&py_<200*16) at[i][0]=px_>>4,at[i][1]=py_>>4; else at[i][0]=0; } if (at[i][0]) put1(spark_[a->timer<30].p,FRONT|PAL_(3)|SPARK_AT+(a->timer<30),at[i][0],at[i][1]); } }
	/* the lights: where one of them points is worked out in every 8th step */ { static const u8 L[8]={1,2,4,5,6,7,9,10}; static const u8 C[6]={0,1,3,0,2,1}; for (u16 n=0;n<8;++n) { if (!t||(t&1)&&(n>>1)==(t>>1&3)) { u16 i=L[n]; s16 x=i*166-915; if (!project(x,858,448)) continue; s16 X=px_>>4,Y=py_>>4; s16 s=sn(quotient((u32)t*(174+i*13),60)+i*307)>>5; if (!project(s-(MUL(x,26)>>6),-64,384-(i&1?448:0))) continue; s16 d=(px_>>4)-X,h=(py_>>4)-Y; u16 m=0; if (d<0) d=-d,m=MIRROR; if (h<1) h=1; u16 k=quotient((u32)d*25+h*2,h<<2); if (k>4) k=4; beam[n].x=X; beam[n].y=Y; beam[n].i=&beam_[k]; beam[n].what=FRONT|PAL_(C[i%6])|m|beam_at[k]; } put(beam[n].i,beam[n].what,beam[n].x,beam[n].y); } } T(3)
	/* how far every line of the stage goes aside */ { const s16* m=stage_side; u32* o=(u32*)shift; s16 f=high(MUL(FRAME_SIDE,side)<<2)>>6,p=high(MUL(PIT_SIDE,side)<<2)>>6,b=(high(MUL(m[0],side)<<2)>>6)-96; if (!(t&1)) fill_(o,(u32)(u16)f<<16|(u16)b,64); else { u16 y=144; fill_(o+64,(u16)b,80); m+=144; for (;y<184;++y,++m) o[y]=(u32)(u16)(y<180?0:p)<<16|(u16)((high(MUL(*m,side)<<2)>>6)-96); b=o[183]; fill_(o+184,(u32)(u16)p<<16|(u16)b,40); } } }
static void battle_show(void) { copy(TO_TILES,SHIFT,shift,896); VDPL=0x40000010; for (u16 i=0;i<20;++i) *(volatile u32*)0xC00000=cols_[i]; }

/* ---- pages with letters */
static u16 colour; static void row_of(u16 x,u16 y,const char* t,u16 first) { VDPL=0x40000003|(u32)(PLANE_A+y*128+x*2&0x3FFF)<<16; while (*t) DATA=(first+*t++-32)|colour<<13|FRONT; }
/* a line of text is 12 points high, the squares of the picture are 8: every second line stands half in one row of them and half in the next */
static void text(u16 x,u16 y,const char* t) { u16 k=y*3>>1; if (y&1) { row_of(x,k,t,FONT+64); row_of(x,k+1,t,FONT+128); } else row_of(x,k,t,FONT); }
static char* num(char* e,u32 v,int point) { *--e=0; int k=0; do { *--e='0'+v%10; v/=10; if (++k==point) *--e='.'; } while (v||k<=point); return e; }
static void right(u16 x,u16 y,u32 v,int point) { char b[12],*p=num(b+12,v,point); text(x-(b+11-p),y,p); }
static void off_(void) { road_=0; reg(1,0x34); reg(7,0); reg(0,4); reg(10,255); reg(11,3); reg(18,0); reg(12,0x81); reg(16,0x01); }
static void page(void) { frame(); off_(); reg(7,0); wipe(PLANE_A,8192); wipe(PLANE_B,4096); wipe(SHIFT,896); wipe(THINGS,8); wipe(0,32); VDPL=0x40000010; DATA=0; DATA=0; copy(TO_TILES,FONT*32,letters,letters_SIZE+halves_SIZE); }
static void page_on(void) { frame(); reg(1,0x74); }
static u32 check; static u16 fps[4],low[4]; static u32 total;
#ifdef TIME
static u16 most[4]; static u32 mean[4]; static u16 dma_most; volatile u16 trace_[602],trace2_[602];
#endif
#ifdef TIME
u32 stage[8]; static u16 most2;
#define T2(k) stage[k]+=now_()-(u16)(tick*262);
#define T3(k,v) stage[k]+=v;
#else
#define T2(k)
#define T3(k,v)
#endif
static void show(u16 n) { T2(0) send_things(); T2(1) if (n==0) flight_show(); else if (n==1) race_show(); else if (n==2) crowd_show(); else battle_show(); T2(2) if (bar_new) copy(TO_TILES,HUD*32,bars,256),bar_new=0; T2(4) T3(6,orders) { u16 q=0; for (u16 i=0;i<orders;++i) q+=order[i].n>>5; T3(7,q) } for (u16 i=0;i<orders;++i) copy(TO_TILES,order[i].to,order[i].from,order[i].n); T2(5) orders=0; if (n==0||n==3) wires_send(); T2(3) room=ROOM[n];
#ifdef TIME
	{ u16 v=now_()-(u16)(tick*262); if (v<131&&v>dma_most) dma_most=v; trace2_[step]=v; }
#endif
	}
static void one(u16 n) { free_=thing_; if (n==0) flight(),flight_out(); else if (n==1) race(),race_out(); else if (n==2) crowd(),crowd_out(); else battle(),battle_out(); }
static void scene(u16 n) { u16 start=tick,from,last,worst=99,i=0; frame(); off_(); sc=n; rs=n*7919+1; if (PART<0) cd(CD_SCENE,n); step=0; bar_n=0; orders=0; room=60000; flip=0; for (i=0;i<32;++i) act[i]=(Act){0}; i=0; VDPL=0x40000010; DATA=n==1?0:0; DATA=0; wipe(SHIFT,896); if (n==0) flight_in(); else if (n==1) race_in(); else if (n==2) crowd_in(); else battle_in(); if (n==3) { one(n); show(n); step=1; one(n); show(n); step=0; room=60000; } one(n); if (n==0) { show(n); one(n); show(n); one(n); show(n); one(n); show(n); one(n); room=60000; }
	until(start+SETUP-2); frame(); show(n); frame(); if (n==0) reg(7,0x11); reg(1,0x74); if (n==1) reg(0,0x14); if (n==3) { hint_columns(cols2); reg(10,178); reg(0,0x14); battle_show(); /* an interrupt that was still waiting has just moved the columns */ } from=last=tick;
	for (step=1;step<=STEPS;++step) {
#ifdef TIME
		then_=now_();
#endif
		one(n);
#ifdef TIME
		{ u16 l=now_()-(u16)(last*262); if (step>2&&l>most[n]) most[n]=l; mean[n]+=l; trace_[step]=l; }
#endif
		if (tick!=last) frame(); else until(last+1); show(n); last=tick; CD16(0x14)=step; if (++i==60) { u16 t=last-from,f=3600/t; if (f<worst) worst=f; from=last; i=0; } }
	u16 t=tick-start-SETUP; frame(); off_(); fps[n]=(STEPS*600UL+t/2)/t; low[n]=worst; for (i=0;i<nact;++i) { Act* a=&act[i]; check=(check<<5|check>>27)^(u16)a->x; check=check*31+(u16)a->y; check=(check<<7|check>>25)+(u16)a->vx+a->timer+(u16)a->a; } if (n==0||n==3) for (i=0;i<WIRES*8;++i) check=(check<<1|check>>31)^slots[i+8]; else for (i=0;i<112;++i) check=(check<<1|check>>31)^(u16)shift[FIRST+i]; check+=hash; hash=0; { u16 t0=tick; while (CD16(0x22)!=n+1&&(u16)(tick-t0)<120); check=check*31+((u32)CD16(0x24)<<16|CD16(0x26)); if (CD16(0x22)!=n+1) check=0; } if (PART<0) { until(start+SLOT); total+=(u16)(tick-start); } }
static void title(void) { SQUARES(1,title_t); copy(TO_TILES,PLANE_B,title_m,title_m_SIZE); colours(pal_title); colour=2; text(10,3,"EMULATION BENCHMARKS"); row_of(16,23,"SEGA CD",FONT); colour=3; row_of(9,25,"YOU ARE BEING MEASURED",FONT); colour=1; row_of(1,26,"VERSION",FONT); { char b[12]; row_of(9,26,num(b+12,VERSION,0),FONT); } }
#define SECOND 599 /* pictures in ten seconds: the console makes 59.92 a second */
static void result(void) { page(); copy(TO_TILES,FONT*32,letters_dark,letters_dark_SIZE); SQUARES(360,jaw_t); copy(TO_TILES,PLANE_B,jaw_m,jaw_m_SIZE); colours(pal_result); if (check!=EXPECT) { VDPL=0xC0000000|98L<<16; DATA=0x44E; }
	/* the dark box with a rose line above and below */ VDPL=0x40000000|29L*32<<16; for (u16 t=0;t<3;++t) for (u16 y=0;y<8;++y) *(volatile u32*)0xC00000=t==1&&y<2||t==2&&y>5?0x44444444:0x33333333;
	for (u16 y=3;y<27;++y) { VDPL=0x40000003|(u32)(PLANE_A+y*128+10&0x3FFF)<<16; for (u16 x=0;x<30;++x) DATA=FRONT|(y==3?30:y==26?31:29); }
	colour=1; text(9,3,"YOU HAVE BEEN MEASURED"); colour=0; text(6,5,"SCENE   SEGA CD FPS   LOWEST"); for (u16 i=0;i<4;++i) { static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"}; colour=2; text(6,6+i,NAME[i]); right(33,6+i,low[i],0); colour=1; right(24,6+i,fps[i],1); }
	colour=0; text(6,11,"FULL SPEED"); colour=2; right(25,11,total*100/SECOND,1); text(27,11,"SECONDS"); colour=0; text(6,12,"YOUR SPEED"); colour=1; { char b[12]; char* p=num(b+12,total*1000/SECOND,0); text(17,12,p); text(17+(b+11-p)+1,12,"/ SECONDS"); }
	colour=0; text(6,14,"SAME RUN CHECK"); { char h[9]; for (int i=0;i<8;++i) { int q=check>>(28-i*4)&15; h[i]=q<10?'0'+q:'A'+q-10; } h[8]=0; colour=3; text(26,14,h); } colour=0; text(6,15,check==EXPECT?"AS IT SHOULD BE":"NOT AS IT SHOULD BE"); text(6,16,"PURMARK: SEGA CD, VERSION"); right(33,16,VERSION,0);
#ifdef TIME
	colour=2; for (int i=0;i<4;++i) { right(9+i*8,0,most[i],0); right(9+i*8,1,mean[i]/STEPS,0); } right(39,1,dma_most,0); if (PART>=0) for (int i=0;i<8;++i) right(4+i*5,18,part_time[i]/STEPS,0);
#endif
	page_on(); }
int main(void) { static const u8 R[19]={4,0x34,0x30,0x34,7,0x7C,0,0,0,0,255,3,0x81,0x3F,0,2,1,0,0}; for (int i=0;i<19;++i) reg(i,R[i]); wipe(0,65532); for (int i=0;i<79;++i) thing_[i].next=i+1; VDPL=0xC0000000; for (int i=0;i<64;++i) DATA=0; __asm__ volatile("move.w #0x2000,%sr");
	if (PART>=0) {
		cd_start(); cd(CD_SCENE,PART);
#ifdef TIME
		scene(PART); result(); for (;;);
#endif
		for (;;) scene(PART); }
	if (!cd_there()) { page(); colours(pal_title); colour=2; text(9,3,"PURMARK: SEGA CD"); colour=1; text(8,7,"NO SEGA CD UNIT IS HERE."); text(3,9,"START THE FILE THAT ENDS IN .CUE"); text(3,10,"AND KEEP ITS THREE FILES TOGETHER."); page_on(); for (;;) frame(); }
	page(); title(); cd_start(); page_on(); cd(CD_PLAY,0); for (u16 i=0;i<240;++i) { frame(); }
	check=total=0; for (u16 k=0;k<4;++k) scene(k); cd(CD_STOP,0); result(); for (;;) frame(); }
