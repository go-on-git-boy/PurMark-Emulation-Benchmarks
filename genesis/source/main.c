/* Genesis Benchmark: four scenes that always play the same, for the Genesis / Mega Drive. It uses the hardware only, no library.
   Every scene is 600 steps, 60 a second. In FLIGHT the land and in BATTLE the maze are calculated point by point, a new picture of them takes several steps. */
#ifndef PART
#define PART -1
#endif
#define VERSION 1
#include "game.h"
#include "assets.h"
static const u32 EXPECT[2]={0x2507D39B,0xE5F27F51};
#define STEPS 600
#define SLOT 630
#define SETUP 28
#define PLANE_A 0xC000
#define PLANE_B 0xE000
#define THINGS 0xF800
#define SHIFT 0xFC00
volatile u16 tick,hint_on; const u16* volatile hint_from; static int lev;
void* memset(void* d,int c,unsigned long n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,unsigned long n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }
static void reg(int r,int v) { VDP=0x8000|r<<8|v; }
static volatile u32 go_; /* the last word of an order to copy has to come from the RAM */
#define TO_TILES 0x40000080
#define TO_COLOURS 0xC0000080
#define TO_SCROLL 0x40000090
static void copy(u32 kind,u16 to,const void* from,u16 n) { u32 a=(u32)from; while (n) { u32 room=0x20000-(a&0x1FFFF); u16 k=n>room?room:n; u32 w=k>>1,q=a>>1; VDPL=0x93009400|(w&255)<<16|w>>8; VDPL=0x95009600|(q&255)<<16|(q>>8&255); VDP=0x9700|(q>>16&127); go_=kind|(u32)(to&0x3FFF)<<16|to>>14; VDP=go_>>16; VDP=go_; a+=k; to+=k; n-=k; } }
#define TILES(n,what) copy(TO_TILES,(n)*32,what,sizeof what)
static void colours(const void* p) { copy(TO_COLOURS,0,p,128); }
static void wipe(u16 to,u16 n) { VDPL=0x40000000|(u32)(to&0x3FFF)<<16|to>>14; for (n>>=2;n;--n) *(volatile u32*)0xC00000=0; }
static void frame(void) { u16 t=tick; while (tick==t); } static void until(u16 t) { while ((s16)(tick-t)<0); }
static u32 rs; static u16 rnd(void) { rs=rs*1103515245u+12345u; return rs>>16&0x7FFF; } static u16 below(u16 n) { return (u16)rnd()%n; }
static inline s16 sn(u16 a) { return sine[a&255]; } static inline s16 cs(u16 a) { return sine[(a&255)+64]; }
static inline s32 mul_(s16 a,s16 b) { s32 r=a; __asm__("muls.w %1,%0":"+d"(r):"d"(b)); return r; }
#define MUL(a,b) mul_(a,b) /* the compiler would call its product of 32 bits */
static inline s16 whole(s32 v) { __asm__("":"+d"(v)); return v>>8; } /* so that the compiler does not read a word from an odd address */
static inline u16 quotient(u32 a,u16 b) { __asm__("divu.w %1,%0":"+d"(a):"d"(b)); return a; }

#ifdef TIME /* where the time goes: lines of the picture, added up */
static u32 part_time[8]; static u16 then_; static u16 now_(void) { u16 t,v; do { t=tick; v=*(volatile u8*)0xC00008; } while (t!=tick); return t*262+(v>=224?v-224:v+38); }
#define T(k) { u16 n_=now_(); part_time[k]+=(u16)(n_-then_); then_=n_; }
#else
#define T(k)
#endif
/* ---- the sound processor: its program, and one word from the game now and then */
static void z80(u16 at,u8 v) { *(volatile u16*)0xA11100=0x100; while (*(volatile u16*)0xA11100&0x100); *(volatile u8*)(0xA00000+at)=v; *(volatile u16*)0xA11100=0; }
static void sound_on(void) { *(volatile u16*)0xA11100=0x100; *(volatile u16*)0xA11200=0x100; while (*(volatile u16*)0xA11100&0x100); volatile u8* o=(u8*)0xA00000; for (const u8* p=z80_code;p<z80_end;) *o++=*p++; o=(u8*)0xA01F00; *o++=0; *o=0; *(volatile u16*)0xA11200=0; for (int i=0;i<200;++i) __asm__ volatile("nop"); *(volatile u16*)0xA11100=0; *(volatile u16*)0xA11200=0x100; }
static void song(u8 n) { z80(0x1F00,n); } static u8 bang;

/* ---- the 80 things in front. The console shows at most 20 in a line and 320 points of them: what would be too much is left out from the start */
typedef struct { u16 y; u8 size,next; u16 what,x; } Thing; Thing thing_[80],*free_; u16 bands[28]; /* for every 8 lines: the width in points of 4 and the number of things, both so that the highest bit says "too much" */ static u16 step,sc;
#define LAST (thing_+80)
static void things(void) { free_=thing_; for (int i=0;i<28;++i) bands[i]=(127-80)<<8|(127-20); }
static inline void put(s16 x,s16 y,u8 size,u16 what) { Thing* t=free_; if (t>=LAST||(u16)(x+31)>350||(u16)(y+31)>254) return; t->y=y+128; t->size=size; t->what=what; t->x=x+128; free_=t+1; }
int fits(int x,int y,int h,int add); /* room for h lines from y? add: the width / 4 * 256 + how many */ void stand(int what,const u16* at,int x,int y); /* a thing from a sheet of many sizes, standing at x,y */
#define SIZED(h) (size_at+size_of[(h)>128?128:(h)]*3)
static void send_things(void) { u16 n=free_-thing_; if (!n) { thing_[0].y=0; thing_[0].x=0; n=1; } thing_[n-1].next=0; copy(TO_TILES,THINGS,thing_,n*8); thing_[n-1].next=n; }
#define PRIO 0x8000
#define PAL_(n) ((n)<<13)
#define HUD 8 /* the name of the scene and the bar */
static u16 bar_n; /* 8 tiles, 16 words each: two words a line */
static void hud_in(void) { static const u16* const names_[4]={names0,names1,names2,names3}; copy(TO_TILES,HUD*32,names_[sc],512); }
static u32 bars[64];
static void hud(void) { put(12,203,0x0D,PRIO|HUD); put(44,203,0x0D,PRIO|(HUD+8)); put(244,206,0x0C,PRIO|(HUD+16)); put(276,206,0x0C,PRIO|(HUD+20)); fits(12,203,16,0x1002); fits(244,206,8,0x1002); u16 n=2+(u16)(step*61)/STEPS; if (n==bar_n) return; bar_n=n; const u8* c=bar_colours+sc*3; for (u16 t=0;t<8;++t) { u32 v=0; for (u16 x=0;x<8;++x) { u16 X=t*8+x; v=v<<4|(X==0||X==63?c[0]:X<n?c[1]:c[2]); } u32 e=c[0]*0x11111111u,*p=bars+t*8; p[0]=e; for (u16 y=1;y<7;++y) p[y]=v; p[7]=e; } }

/* ---- what all scenes share */
typedef struct { s16 x,y,vx,vy; u16 timer,hit; u8 kind; } Act; static Act act[80]; static s16 nact; static s32 px,pz; static u16 heading; static s16 shift[448]; static u16 rise[40];
#define BY(a,b) (lev?(b):(a))
static void same(u32* p,u16 n,u32 v) { for (n>>=3;n;--n) *p++=v,*p++=v,*p++=v,*p++=v,*p++=v,*p++=v,*p++=v,*p++=v; }

/* FLIGHT: over a turning land in perspective, every point of it calculated by the processor */
#define SHIP 1296
#define FOE (SHIP+36)
#define UFO (FOE+144)
static u8 pic[2][20480]; /* two pictures: one is copied to the console's picture memory while the next is drawn */
 static s16 along[512]; static s16 seen_x,seen_z,seen_c,seen_s; static u16 phase,page_,sent; static u8 ready,shown; static u16 line_at[96]; static s16 snow[16][3];
static void draw_land(void);
static void first_land(void) { /* the first picture of the land is complete before the scene is shown */ wipe_buf(pic,1280); do draw_land(); while (phase); copy(TO_TILES,1024+BY(5120,2560),pic[0]+BY(5120,2560),BY(10240,12800)); ready=0; page_=1; }
static void flight_in(void) { copy(TO_TILES,SKY_AT*32,high_t,sizeof high_t); reg(16,3); for (u16 y=0;y<20;++y) copy(TO_TILES,PLANE_B+y*256,high_m+y*128,256); wipe(PLANE_A,8192); for (u16 y=0;y<12;++y) { VDPL=0x40000003|(u32)(PLANE_A+(y+16)*256&0x3FFF)<<16; for (u16 i=0;i<40;++i) DATA=0xC000|(32+y*40+i); VDPL=0x40000003|(u32)(PLANE_A+(y+16)*256+80&0x3FFF)<<16; for (u16 i=0;i<40;++i) DATA=0xC000|(512+y*40+i); }
	wipe(32*32,960*32); TILES(FOE,foe_s); TILES(UFO,ufo_s); colours(pal_flight); reg(12,0x89); reg(7,0x11);
	for (u16 l=0;l<96;++l) line_at[l]=(l>>3)*1280+(l&7)*4; px=pz=0; heading=0; phase=0; page_=0; sent=99; ready=shown=0; nact=BY(14,14); for (s16 i=0;i<nact;++i) { Act* a=&act[i]; a->x=below(300)<<4; a->y=(8+below(140))<<4; a->vx=(s16)(rnd()%25)-12; a->vy=(s16)(rnd()%17)-8; if (!a->vx) a->vx=5; a->kind=rnd(); a->timer=rnd(); a->hit=0; } for (int i=0;i<16;++i) { snow[i][0]=below(320)<<4; snow[i][1]=below(200)<<4; snow[i][2]=8+(rnd()&31); }  first_land(); }
static void bounce(Act* a) { s16 x=a->x,y=a->y; if (a->hit) return; for (Act* b=a+1;b<act+nact;++b) { s16 d=x-b->x; if (d>416||d<-416) continue; d=y-b->y; if (d>416||d<-416||b->hit) continue; d=a->vx; a->vx=b->vx; b->vx=d; d=a->vy; a->vy=b->vy; b->vy=d; a->hit=b->hit=24; if (!(rnd()&3)) bang=1+(b->kind&3); return; } }
void steps_(s16* middle,int eights,s32 du,s32 dv);
static void draw_land(void) { u16 rows=BY(11,8),n=BY(6,10),l=BY(32,16)+MUL(phase,rows); u8* land=pic[page_]; if (!phase) { heading&=1023; seen_x=whole(px); seen_z=whole(pz); seen_c=fine[heading+256]; seen_s=fine[heading]; steps_(along+256,BY(9,14),-(s32)seen_s*2,(s32)seen_c*512); }
	const u8* tex=lev?land2:land1; const u32* code=lev?land_code2:land_code1; for (u16 i=0;i<rows&&l<96;++i,++l) { u16 z=land_z[l]>>1; s16 x=seen_x+(MUL(seen_c,z)>>13),y=seen_z+(MUL(seen_s,z)>>13); u16 base=(u16)(y&0xFF00)|(u8)(x>>8); call_land((void*)code[l],tex+0x8000+(u16)(base-0x8000),land+line_at[l],along+256); }
	if (++phase==n) phase=0,ready=1; }
static void flight(void) { if (step&1) heading+=1+(sn(step>>1)>64); heading&=1023; px+=(s32)fine[heading+256]*3; pz+=(s32)fine[heading]*3; for (s16 i=0;i<nact;++i) { Act* a=&act[i]; ++a->timer; a->x+=a->vx+(sn(a->timer)>>4); a->y+=a->vy; if (a->x<0) a->vx=8+(rnd()&7); if (a->x>300<<4) a->vx=-8-(s16)(rnd()&7); if (a->y<8<<4) a->vy=4+(rnd()&3); if (a->y>150<<4) a->vy=-4-(s16)(rnd()&3); if (a->hit) a->hit--; bounce(a); } }
static s16 ship_x,ship_y;
static void flight_out(void) { things(); hud(); ship_x=136+(sn((step*3)>>1)*3>>3); ship_y=150+(sn(step)>>4); put(ship_x,ship_y,15,PRIO|SHIP); put(ship_x,ship_y+32,13,PRIO|(SHIP+16)); put(ship_x+32,ship_y,7,PRIO|(SHIP+24)); put(ship_x+32,ship_y+32,5,PRIO|(SHIP+32)); fits(ship_x,ship_y,48,0x0C02);
	for (s16 i=0;i<nact;++i) { Act* a=&act[i]; s16 x=a->x>>4,y=a->y>>4; if (!fits(x,y,32,0x801)) continue; u16 w=PRIO|PAL_(a->hit&4?0:i&1?3:0); if (i&4&&i&2) put(x,y,15,w|UFO); else { u16 k=(u16)(a->timer+i*7)>>1&31; /* a quarter of the turn is drawn, the rest are mirror pictures */ if (k>=16) { k-=16; if (k<=8) w|=0x1800; else k=16-k,w|=0x1000; put(x,y,15,w|(FOE+k*16)); } else { if (k>8) k=16-k,w|=0x1000; put(x,y,15,(w)|(FOE+k*16)); } } }
	T(1) put(ship_x+8,ship_y+52>206?206:ship_y+52,15,PRIO|PAL_(3)|(UFO+16));
	if (lev) for (s16 i=0;i<16;++i) { s16* p=snow[i]; p[0]-=p[2]+8; p[1]+=p[2]; if (p[0]<0) p[0]+=320<<4; if (p[1]>200<<4) p[1]-=200<<4; s16 x=p[0]>>4,y=p[1]>>4; put(x,y,0,PRIO|(UFO+32)); }
	T(2) s16 far=-(s16)(heading>>1),h=BY(160,144); s16 pg=shown?-320:0; u32* o=(u32*)shift; same(o,24,(u16)(far-(s16)(step>>1))); same(o+24,16,(u16)(far-(s16)(step>>2))); same(o+40,16,(u16)(far-(s16)(step>>3))); same(o+56,h-56,(u16)far); same(o+h,224-h,(u32)(u16)pg<<16); T(3) draw_land(); T(4) }
static void flight_show(void) { copy(TO_TILES,SHIFT,shift,896); u16 k=(sn(step*3/2+64)>>4)+8; copy(TO_TILES,SHIP*32,ship_s+(k&15)*576,1152); }
static void flight_after(void) { /* the last picture that is complete goes to the console bit by bit while the next is drawn, then the other half of the map is shown */ u16 first=BY(5120,2560),k=BY(2048,1280); if (sent<BY(5,10)) { u16 a=first+MUL(sent,k); copy(TO_TILES,(shown?32:512)*32+a,pic[page_^1]+a,k); if (++sent==BY(5,10)) shown^=1; } if (ready) ready=0,sent=0,page_^=1; }

/* RACE: a road that bends and climbs, new in every line */
#define FIRST 112 /* the first line of the road, if it is flat */
#define FAR_ 6000
#define CAR_ 180
#define TREE_ (CAR_+239)
static s32 pos; static s16 bend,view; static s16 off[112]; static u16 deep[112],climb[2][114]; static u8 row[1024]; static u8 flip; const u16* volatile road_; /* the table that is shown now */ static s16 line_of[112];
static void race_in(void) { TILES(32,road_t); TILES(SKY_AT,sky_t); TILES(CAR_,car_s); TILES(TREE_,tree_s); reg(16,1); copy(TO_TILES,PLANE_A,road_m,4096); copy(TO_TILES,PLANE_B,sky_m,16*128); /* only down to the road, which lies behind it */ wipe(PLANE_B+16*128,2048); colours(pal_race); reg(12,0x81); reg(7,0x11);
	view=BY(512,1024); for (s16 i=0;i<112;++i) deep[i]=quotient(FAR_,i*3+BY(12,6)); for (s16 i=0;i<1024;++i) { s16 z=quotient(FAR_,i<4?4:i)-BY(12,6); if (z<0) z=0; z=quotient(z,3); row[i]=z>111?111:z; }
	pos=0; nact=BY(22,64); for (s16 i=0;i<nact;++i) { Act* a=&act[i]; s16 cars=nact>>2; if (i<cars) { a->kind=0; a->x=(s16)(rnd()%80)-40; a->y=(s16)(MUL(i,view)/cars); a->vy=3+(rnd()&3); } else { a->kind=1; a->x=(i&1?1:-1)*(72+(s16)(rnd()&127)); a->y=(s16)(MUL(i-cars,view)/(nact-cars))+(rnd()&7); a->vy=0; } a->vx=0; a->timer=rnd(); a->hit=0; } }
static void race(void) { pos+=4; bend=sn(pos>>3)+(sn(pos>>2)>>1)>>1; s16 cars=nact>>2; for (s16 i=0;i<cars;++i) { Act* a=&act[i]; if (pos&4) a->y=a->y+a->vy&view-1; for (s16 k=0;k<cars;++k) if (k!=i) { Act* b=&act[k]; s16 d=b->y-a->y&view-1; if (d<24) { d=b->x-a->x; if (d>-26&&d<26) { a->x+=d>0?-1:1; if (!a->hit) { a->hit=60; bang=2; } } } } if (a->x>50) a->x=50; if (a->x<-50) a->x=-50; if (a->hit) a->hit--; } }
static void race_out(void) { s32 h=0,x=0; s16 p=pos; u32* s=(u32*)shift+224; u16* c=climb[flip]+113; s16 far=-(s16)((pos>>4)+(sn((pos>>3)+192)>>1));
	/* from near to far the bend adds up twice */ s32 b=bend,m=(u16)far; const u16* d=deep+112; s16* o=off+112; for (u16 part=0;part<3;++part) { static const u8 N[3]={52,36,24}; for (u16 i=N[part];i;--i) { h+=b; x+=h; if (x>614400) x=614400; else if (x<-614400) x=-614400; /* 300 points at most, or the road comes in again from the other side */ u32 v=x<<5; __asm__("swap %0":"+d"(v)); *--o=v; __asm__("swap %0":"+d"(v)); *--s=(v&0xFFFF0000)-(96L<<16)+m; *--c=(*--d+p&32)?128-FIRST:-FIRST; } b+=part?bend*2:bend; } same((u32*)shift,FIRST,m); c=climb[flip]; c[0]=c[1]; c[113]=c[112]; T(1)
	things(); hud(); { const u16* z=SIZED(56+(sn(step*7)>>5)); stand(PRIO|CAR_,z,160+(sn(step*3>>1)>>2),218); }
	/* near ones first: sorted by distance */ static s8 next[80]; static s8 bin[65]; for (s16 i=0;i<65;++i) bin[i]=-1; s16 sh=BY(3,4); for (s16 i=0;i<nact;++i) { s16 z=act[i].y-p&view-1,b=z>>sh; next[i]=bin[b]; bin[b]=i; }
	T(2) for (s16 b=0;b<64;++b) for (s16 i=bin[b];i>=0;i=next[i]) { Act* a=&act[i]; s16 z=a->y-p&view-1; if (z<18) continue; s16 y=row[z],w=quotient(FAR_,z); /* w: how wide the road is there */ s16 q=a->kind?w>>1:w>>2; if (q>64) q=64; s16 X=160+off[y]+(s16)(MUL(a->x,w)>>7); if (X<-40||X>360||q<3) continue; stand(PRIO|PAL_(a->kind?3:0)|(a->kind?TREE_:CAR_),SIZED(q),X,FIRST+y+1); } T(3) }
static void race_show(void) { copy(TO_TILES,SHIFT,shift,896); road_=climb[flip]; flip^=1; }

/* CROWD: figures on four floors, waves in the sky, beams of light over them */
#define FIG 180
static void crowd_in(void) { TILES(32,ground_t); TILES(SKY_AT,sky_t); TILES(FIG,crowd_s); reg(16,1); copy(TO_TILES,PLANE_A,ground_m,4096); copy(TO_TILES,PLANE_B,sky_m,28*128); wipe(PLANE_B+28*128,512); colours(pal_crowd); reg(12,0x89); reg(11,7); reg(7,0x11);
	nact=BY(44,62); for (s16 i=0;i<nact;++i) { Act* a=&act[i]; a->x=below(320)<<4; a->y=(rnd()&127)<<4; a->vx=(s16)(rnd()&31)-16; if (!a->vx) a->vx=9; a->vy=0; a->kind=i&3; a->timer=rnd(); a->hit=0; } }
static void crowd(void) { static const s16 floor[4]={49<<4,100<<4,151<<4,203<<4}; for (s16 i=0;i<nact;++i) { Act* a=&act[i]; a->x+=a->vx; if (a->x<-(24<<4)) a->x=320<<4; if (a->x>320<<4) a->x=-(24<<4); if (a->vy<120) a->vy+=2; a->y+=a->vy>>1; if (a->y>floor[a->kind]) { a->y=floor[a->kind]; a->vy=-(s16)(40+(rnd()&31)); } if (step&1) ++a->timer; if (a->hit) a->hit--; else { s16 x=a->x,y=a->y; for (s16 k=i+4;k<nact;k+=4) { Act* b=&act[k]; s16 d=b->x-x; if (d>192||d<-192||b->hit) continue; d=b->y-y; if (d>200||d<-200) continue; d=a->vx; a->vx=b->vx; b->vx=d; a->hit=b->hit=30; if (!(k&15)) bang=3; break; } } } }
static void beam_at(s16 x) { for (s16 y=0;y<224;y+=32,x+=8) put(x,y,15,PRIO|PAL_(3)|(FIG+96)); }
static u32 wave_[32];
static void crowd_out(void) { things(); hud(); beam_at(130+sn(step)); if (lev) beam_at(100-sn(step+(step>>1)+50)); s16 big=nact-12; for (s16 i=0;i<nact;++i) { Act* a=&act[i]; u16 l=a->hit>16?1:a->timer>>1&3,w=PRIO|PAL_(i>>2&1?3:0)|(a->vx<0?0x800:0); if (i<big) put(a->x>>4,(a->y>>4)-15,5,w|(FIG+64+l*4)); else put(a->x>>4,(a->y>>4)-31,15,w|(FIG+l*16)); } for (s16 i=0;i<8;++i) put((s16)((u16)(i*43+step*2)%340)-20,26+(sn(step*2+i*20)>>3)+(i&3)*12,5,PRIO|(FIG+80+(step+i*7>>3&3)*4));
	for (u16 i=0;i<20;++i) { rise[i*2]=0; rise[i*2+1]=8+(sn(step*2+i*12)>>4); } u32* s=(u32*)shift; s16 b=-(s16)(step>>1); const s8* w=sine+(step<<1&255); for (u16 i=0;i<32;++i) wave_[i]=(u16)(b+(w[i<<1]>>5)); for (u16 i=0;i<7;++i) { const u32* q=wave_; for (u16 k=8;k;--k) *s++=*q++,*s++=*q++,*s++=*q++,*s++=*q++; } }
static void crowd_show(void) { copy(TO_TILES,SHIFT,shift,896); copy(TO_SCROLL,0,rise,80); }

/* BATTLE: through a maze, every point of it calculated */
#define ROBOT 1330
#define SPARK 1460
#define wall(x,y) maze[(y)<<4&0xF0|(x)&15]
static s16 bx_,bz_; static u16 yaw,turn,nr;  static volatile u16 part_; static u8 *volatile sending; static u16 far_[160],tall[160]; static const u8* from_[160]; static s16 lines_;
static void battle_in(void) { wipe(32*32,1280*32); TILES(1312,floor_t); TILES(ROBOT,robot_s); TILES(SPARK,spark_s); reg(16,3); reg(7,0); colours(pal_battle); wipe(PLANE_A,8192); wipe(PLANE_B,0x1800); u16 cols=BY(32,38),left=20-(cols>>1); for (u16 p=0;p<2;++p) for (u16 y=0;y<16;++y) { VDPL=0x40000003|(u32)(PLANE_A+(y+5)*256+p*128+left*2&0x3FFF)<<16; for (u16 i=0;i<cols;++i) DATA=0x4000|(32+p*640+i*16+y); } for (u16 y=0;y<16;++y) { VDPL=0x40000003|(u32)(PLANE_B+(y+5)*256+left*2&0x3FFF)<<16; for (u16 i=0;i<cols;++i) DATA=floor_m[y*2+(i&1)]; }
	VDPL=0x40000000|32<<16; for (u16 i=0;i<16;++i) DATA=0xFFFF; VDPL=0x40000003|(u32)(PLANE_A+24*256&0x3FFF)<<16; for (u16 i=0;i<512;++i) DATA=0xA000|1; /* below the picture nothing is seen of the plane behind, where the console's lists lie */
	wipe_buf(pic,1280); reg(12,0x81); page_=0; part_=4; bx_=bz_=0x180; yaw=0; turn=0; nr=BY(14,20); nact=nr+BY(20,28); for (s16 i=0;i<nact;++i) { Act* a=&act[i]; a->hit=0; a->timer=0; a->vx=a->vy=0; a->x=a->y=0; if (i<nr) { u16 x,y; do { x=rnd()&15; y=rnd()&15; } while (wall(x,y)||x+y<5); a->x=x<<8|128; a->y=y<<8|128; a->timer=rnd()&0xC0; } } }
static int go(s16* x,s16* y,u16 a,int sh,s16 m) { s16 dx=cs(a)>>sh,dy=sn(a)>>sh,t=0; s16 n=*x+dx+(dx>2?m:dx<-2?-m:0); if (wall(n>>8,*y>>8)) t=1; else *x+=dx; n=*y+dy+(dy>2?m:dy<-2?-m:0); if (wall(*x>>8,n>>8)) t=1; else *y+=dy; return t; }
static void battle(void) { u16 a=yaw>>2; if (turn) { --turn; yaw=yaw+16&1023; } else if (go(&bx_,&bz_,a,1,376)) { a=(yaw+32&0x300)>>2; yaw=a<<2; int l=wall(bx_+sn(a)*3>>8,bz_-cs(a)*3>>8),r=wall(bx_-sn(a)*3>>8,bz_+cs(a)*3>>8); turn=r&&!l?48:r?32:16; }
	for (s16 i=0;i<nact;++i) { Act* q=&act[i]; if (i<nr) { if (go(&q->x,&q->y,q->timer,3,80)) q->timer=rnd()&0xC0; if (q->hit) { q->hit--; continue; } s16 d=q->x-bx_; if (d>700||d<-700) continue; d=q->y-bz_; if (d>700||d<-700) continue; q->hit=30; bang=4; s16 n=BY(10,14); for (s16 k=nr;k<nact&&n;++k) if (!act[k].timer) { Act* s=&act[k]; s->x=q->x; s->y=q->y; s->vx=((s16)(rnd()&31)-16)*2; s->vy=((s16)(rnd()&31)-16)*2; s->timer=15+(rnd()&15); s->kind=rnd()&63; --n; } } else if (q->timer) { q->timer--; q->x+=q->vx; q->y+=q->vy; } } }
typedef struct { s32 rx,ry,dx,dy; u16 fx,gx,fy,gy; const u8* cell; s16 bx,bz; u16 *far,*tall; const u8 **from,*tex; u16 lv; } Rays; void rays_(const Rays* r,int n);
static void rays(void) { static Rays r; s16 n=BY(128,152),c=fine[yaw+256],s=fine[yaw]; u16 f=bx_&255; r.dx=-MUL(s,170)*4; r.dy=MUL(c,170)*4; r.rx=((s32)c<<16)-r.dx*n/2+r.dx/2; r.ry=((s32)s<<16)-r.dy*n/2+r.dy/2; r.fx=f<<8; r.gx=f?(256-f)<<8:0xFFFF; f=bz_&255; r.fy=f<<8; r.gy=f?(256-f)<<8:0xFFFF; r.cell=maze+((bz_>>8)<<4|bx_>>8); r.bx=bx_; r.bz=bz_; r.far=far_; r.tall=tall; r.from=from_; r.tex=lev?walls2:walls1; r.lv=lev; rays_(&r,n); }
static void battle_out(void) { u8* to=pic[page_]; rays(); T(1) wipe_buf(to,BY(512,608)); T(2) columns(BY(128,152),tall,from_,to,lev?wall_code2:wall_code1); T(3) things(); hud(); static u8 ord[80]; static s16 dz[80],dl[80]; s16 n=0,c=fine[yaw+256],s=fine[yaw],half=BY(127,151);
	for (s16 i=0;i<nact;++i) { Act* a=&act[i]; if (i>=nr&&!a->timer) continue; s16 x=a->x-bx_,y=a->y-bz_; if (x>2000||x<-2000||y>2000||y<-2000) continue; s16 z=MUL(x,c)+MUL(y,s)>>14,l=MUL(y,c)-MUL(x,s)>>14,j; if (z<90||l>z||l<-z) continue; dz[i]=z; dl[i]=l; for (j=n;j&&dz[ord[j-1]]>z;--j) ord[j]=ord[j-1]; ord[j]=i; ++n; }
	for (s16 j=0;j<n;++j) { s16 i=ord[j],z=dz[i],k=near_[z],x=MUL(dl[i],k)>>8,h; if (x<-half||x>half) continue; if (far_[(x+half)>>1]<(u16)(z*4)) continue; h=k*3>>2; if (i<nr) { u16 q=h+(h>>3); static const u8 S[6]={8,16,24,32,48,64}; u16 b=0; for (u16 t=5;t;--t) if (q+3>=S[t]) { b=t; break; } static const u16 at[6][3]={{8,1,0},{16,2,1},{24,3,5},{32,4,14},{48,6,30},{64,8,66}}; stand(PRIO|PAL_(act[i].hit>20&&act[i].hit&2?3:0)|ROBOT,at[b],160+x,104+(k*5>>4)); } else { static const u16 at[3][3]={{8,1,0},{16,2,1},{32,4,5}}; u16 q=(h>>1)-(h>>3); stand(PRIO|PAL_(3)|SPARK,at[q>=24?2:q>=12?1:0],160+x,104+(k>>2)-(MUL(k,act[i].kind)>>6)); } } }
void each_picture(void) { if (part_<4) { u16 n=BY(4096,4864),a=MUL(n,part_); copy(TO_TILES,(32+(page_?0:640))*32+a,sending+a,n); ++part_; }
	if (road_) { hint_on=-1; reg(10,55); } }
static void battle_show(void) { /* the last picture is complete in the picture memory: show it, and begin to copy the new one */ { s16 *q=shift,v=page_?-512:0; for (s16 i=0;i<16;++i) q[i*2]=v,q[i*2+1]=0; } reg(11,0); copy(TO_TILES,SHIFT,shift,64); sending=pic[page_]; page_^=1; __asm__ volatile("":::"memory"); part_=0; }

/* ---- pages with letters */
static u16 colour; static void row_of(u16 x,u16 y,const char* t,u16 first) { VDPL=0x40000003|(u32)(PLANE_A+y*128+x*2&0x3FFF)<<16; while (*t) DATA=(first+*t++-32)|colour<<13; }
/* a line of text is 12 points high, the squares of the picture are 8: every second line stands half in one row of them and half in the next */
static void text(u16 x,u16 y,const char* t) { u16 k=y*3>>1; if (y&1) { row_of(x,k,t,224); row_of(x,k+1,t,288); } else row_of(x,k,t,32); }
static char* num(char* e,u32 v,int point) { *--e=0; int k=0; do { *--e='0'+v%10; v/=10; if (++k==point) *--e='.'; } while (v||k<=point); return e; }
static void right(u16 x,u16 y,u32 v,int point) { char b[12],*p=num(b+12,v,point); text(x-(b+11-p),y,p); }
static void large_(u16 x,u16 y,u16 from,u16 n) { for (;n;--n,++from,x+=2) for (u16 k=0;k<2;++k) { VDPL=0x40000003|(u32)(PLANE_A+(y+k)*128+x*2&0x3FFF)<<16; u16 t=96+from*4+k*2|colour<<13; DATA=t; DATA=t+1; } }
static void off_(void) { hint_on=0; road_=0; part_=4; reg(1,0x34); reg(0,4); reg(11,3); }
static void page(void) { frame(); off_(); reg(16,1); reg(12,0x81); reg(7,0); wipe(PLANE_A,4096); wipe(PLANE_B,4096); wipe(SHIFT,896); wipe(THINGS,8); wipe(0,32); VDPL=0x40000010; DATA=0; DATA=0; TILES(32,letters); TILES(96,large); TILES(224,halves); colours(pal_page); }
static void page_on(void) { frame(); reg(1,0x74); }
static u16 keys(void) { static u16 up_; /* which were up the last time */ volatile u8* p=(u8*)0xA10003; p[6]=0x40; *p=0x40; __asm__ volatile("nop\n nop\n nop"); u16 a=*p&0x3F; *p=0; __asm__ volatile("nop\n nop\n nop"); a|=(*p&0x30)<<2; *p=0x40; a^=255; u16 n=a&up_; up_=~a; return n; } /* 4 left, 8 right, 0x80 START */
static u32 check; static u16 fps[4],low[4]; static u32 total;
#ifdef TIME
static u16 most[4]; static u32 mean[4];
#endif
static void show(u16 n) { send_things(); if (bar_n) copy(TO_TILES,(HUD+16)*32,bars,256); if (n==0) flight_show(); else if (n==1) race_show(); else if (n==2) crowd_show(); else battle_show(); if (n==0) flight_after(); if (bang) { z80(0x1F01,bang); bang=0; } }
static void scene(u16 n) { u16 start=tick,from,last,worst=99,ticks=n==3?BY(4,5):n==1?BY(1,2):1,sec=60/ticks,i=0,steps; frame(); off_(); sc=n; rs=n*7919+1; step=0; bar_n=0; bang=0; free_=thing_; for (i=0;i<80;++i) thing_[i].next=i+1; i=0; flip=0; VDPL=0x40000010; DATA=0; DATA=n==1?16:0; wipe(SHIFT,896); hud_in(); if (n==0) flight_in(); else if (n==1) race_in(); else if (n==2) crowd_in(); else battle_in(); steps=STEPS/ticks;
	if (n==0) flight_out(); else if (n==1) race_out(); else if (n==2) crowd_out(); else battle_out(); until(start+SETUP); show(n); reg(1,0x74); if (n==1) reg(0,0x14); from=last=tick;
	for (;step<STEPS;) { step+=ticks; if (n==1&&lev) race(); if (n==0) { T(7) flight(); T(0) flight_out(); } else if (n==1) { T(7) race(); T(0) race_out(); } else if (n==2) { T(7) crowd(); T(0) crowd_out(); } else { T(7) battle(); T(0) battle_out(); }
#ifdef TIME
		{ u16 l=now_()-(u16)(last*262); if (step>2&&l>most[n]) most[n]=l; mean[n]+=l; }
#endif
		if ((s16)(tick-last-ticks)>=0) frame(); else until(last+ticks); show(n); last=tick; if (++i==sec) { u16 t=last-from,f=(60*sec/ticks)/t; f=(u16)(60*sec)/t; if (f<worst) worst=f; from=last; i=0; } }
	off_(); u16 t=tick-start-SETUP; fps[n]=(steps*600u+t/2)/t; low[n]=worst; for (i=0;i<nact;++i) { Act* a=&act[i]; check=(check<<5|check>>27)^(u16)a->x; check=check*31+(u16)a->y; check=(check<<7|check>>25)+(u16)a->vx+a->timer; } if (n==0) { for (i=0;i<15360;i+=4) check=(check<<1|check>>31)^*(u32*)(pic[0]+i); check+=px>>8; } if (n==3) { for (i=0;i<20480;i+=4) check=(check<<1|check>>31)^*(u32*)(pic[0]+i); check+=(u32)bx_<<8^bz_; } if (PART<0) { until(start+SLOT); total+=(u16)(tick-start); } }
static void title(int l) { colour=1; large_(13,2,0,7); large_(11,5,8,9); colour=0; text(5,6,"FOUR SCENES OF 10 SECONDS."); text(5,7,"IT PLAYS BY ITSELF, NOTHING TO"); text(5,8,"PRESS."); colour=2; text(5,10,"TAKE THE TIME WITH A WATCH FROM"); text(5,11,"THE FIRST SCENE TO THE RESULTS."); colour=1; text(16,13,"LEVEL"); text(22,13,l?"2":"1"); colour=0; text(8,14,"LEFT AND RIGHT CHANGE IT"); colour=3; text(5,16,"VERSION"); right(14,16,VERSION,0); }
#define SECOND 599 /* pictures in ten seconds: the console makes 59.92 a second */
static void result(void) { page(); colour=1; text(3,1,"GENESIS BENCHMARK: LEVEL"); text(28,1,lev?"2":"1"); colour=3; text(3,3,"SCENE        CONSOLE FPS   LOWEST"); colour=0; for (u16 i=0;i<4;++i) { static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"}; text(3,4+i,NAME[i]); right(27,4+i,fps[i],1); right(36,4+i,low[i],0); }
	text(3,9,"AT FULL SPEED:"); colour=1; right(22,9,total*100/SECOND,1); colour=0; text(23,9,"SECONDS."); text(3,10,"YOUR SPEED IN PER CENT ="); colour=1; { char b[12]; char* p=num(b+12,total*1000/SECOND,0); text(3,11,p); text(3+(b+11-p)+1,11,"/ SECONDS BY WATCH"); }
	if (!lev) { text(3,13,"90 PER CENT IS UP TO"); right(28,13,total*10000/(SECOND*90),1); text(3,14,"SECONDS. THEN PRESS START FOR"); text(3,15,"LEVEL 2, IT IS HARDER."); } else { text(3,13,"THE HARDEST LEVEL. LESS CONSOLE"); text(3,14,"FPS THAN 60 30 60 12 IS THE"); text(3,15,"CONSOLE'S OWN LIMIT."); }
	colour=3; text(3,16,"SAME RUN CHECK"); { char h[9]; for (int i=0;i<8;++i) { int q=check>>(28-i*4)&15; h[i]=q<10?'0'+q:'A'+q-10; } h[8]=0; colour=0; text(18,16,h); } colour=check==EXPECT[lev]?3:1; text(3,17,check==EXPECT[lev]?"AS IT SHOULD BE":"NOT AS IT SHOULD BE");
#ifdef TIME
	colour=2; for (int i=0;i<4;++i) { right(9+i*8,0,most[i],0); right(9+i*8,2,mean[i]/(i==3?BY(150,120):i==1?BY(600,300):STEPS),0); } if (PART>=0) for (int i=0;i<8;++i) right(4+i*5,8,part_time[i]/(PART==3?BY(150,120):PART==1?BY(600,300):STEPS),0);
#endif
	page_on(); }
static void level(int l) { lev=l; song(1+l); }
int main(void) { part_=4; static const u8 R[19]={4,0x34,0x30,0x3C,7,0x7C,0,0,0,0,255,3,0x81,0x3F,0,2,1,0,0}; for (int i=0;i<19;++i) reg(i,R[i]); wipe(0,65532); VDPL=0xC0000000; for (int i=0;i<64;++i) DATA=0; sound_on(); __asm__ volatile("move.w #0x2000,%sr");
#ifdef LEVEL
	int l=LEVEL-1;
#else
	int l=0;
#endif
	if (PART>=0) { level(l);
#ifdef TIME
		scene(PART); result(); for (;;);
#endif
		for (;;) scene(PART); }
	page(); title(l); page_on(); for (int i=0;i<240;++i) { frame(); u16 k=keys(); if (k&12) { l=k&8?1:0; i=0; title(l); } if (k&0x80) break; }
	for (;;) { level(l); check=total=0; for (u16 k=0;k<4;++k) scene(k); song(0); result(); u16 k; do { frame(); k=keys(); } while (!(k&0x80)||l); l=1; } }
