/* PurMark Emulation Benchmarks for Capcom's CPS-1 arcade board (68000 with 12 MHz, three layers, 256 entries of things in front, Z80 with FM chip and samples).
   The four scenes of the Dreamcast version: its figures, backdrops and grounds were drawn by the Dreamcast program and cut for this board (cutter/, gen.py).
   Every scene is 600 steps, 60 a second. Nothing is read from buttons or switches. -DPART=n repeats one scene, -DTIME shows how full the board is */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32; typedef long s32;
extern const u8 assets[];
#include "build/assets.h"
#include "load.h"
#ifndef PART
#define PART -1
#endif
#define SLOT 630
#define SETUP 8
#define STEPS 600
#define S1 ((volatile u16*)0x900000)
#define S2A ((volatile u16*)0x904000)
#define S3A ((volatile u16*)0x908000)
#define S2B ((volatile u16*)0x910000)
#define S3B ((volatile u16*)0x914000)
#define COLOURS ((volatile u16*)0x90C000)
#define SOUND (*(volatile u16*)0x800180)
#define W(n) ((const s16*)(n))
#define U(n) ((const u16*)(n))
volatile u16 tick,ready; struct { u16 obj,s1,s2,s3,other,pal,x1,y1,x2,y2,x3,y3,star[4],row,ctrl,layers; } regs;
void* memset(void* d,int c,unsigned long n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,unsigned long n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }

/* ---- what the processor can do by itself: 16 by 16 bits times, 32 by 16 bits divided */
static inline s32 mul_(s16 a,s16 b) { s32 r=a; __asm__("muls.w %1,%0":"+d"(r):"dm"(b):"cc"); return r; }
#define MUL(a,b) mul_(a,b)
static inline u16 quotient(u32 a,u16 b) { __asm__("divu.w %1,%0":"+d"(a):"dm"(b):"cc"); return a; }
static inline s16 over(s32 a,s16 b) { __asm__("divs.w %1,%0":"+d"(a):"dm"(b):"cc"); return a; }
static inline s16 high(s32 v) { __asm__("swap %0":"+d"(v)::"cc"); return v; }
static inline s16 sn(u16 a) { return W(SINE)[a&1023]; }                 /* 16384 is 1 */
static inline s16 wave(u16 a,s16 k) { return high(MUL(sn(a),k)<<2); }   /* sine * k */
static u32 rs; static u16 rnd(void) { rs=rs*69069UL+1; return rs>>16; }
static u32 check; static inline void mix(u16 v) { check=(check<<5|check>>27)^v; }

/* ---- things in front: the first in the list is on top */
static u16 *op,*oend,back,things_; static u16* row; static u16 step,sc; static u16 idle; static u32 idlesum; static u16 idlemin;
static inline void put(s16 x,s16 y,u16 code,u16 attr) { if (op<oend) { *op++=(x+64)&511; *op++=(y+16)&511; *op++=code; *op++=attr; ++things_; } }
static void begin(void) { back^=1; things_=0; op=(u16*)(back?0x90E800:0x90E000); oend=op+1020; row=(u16*)(back?0x90F800:0x90F000)+16; }
static void finish(void) { if (op<=oend) op[3]=0xFF00; regs.obj=back?0x90E8:0x90E0; regs.other=back?0x90F8:0x90F0; u16 n=0; ready=1; while (ready) n++; idle=n; idlesum+=n; if (n<idlemin) idlemin=n; }

/* a list that gen.py made ready as the board wants it: only copied */
static inline void list(const u16* p,u16 n) { u16 fits=(u16)(oend-op)>>2; if (n>fits) n=fits; things_+=n; u32* t=(u32*)op; const u32* f=(const u32*)p; op+=n<<2; while (n--) { *t++=*f++; *t++=*f++; } }

/* ---- layers */
static void fill(volatile u16* m,u16 code,u16 attr,u16 n) { while (n--) { *m++=code; *m++=attr; } }
static void copy(volatile u16* to,const u16* from,u16 words) { u32* t=(u32*)to; const u32* f=(const u32*)from; for (u16 n=words>>4;n;--n) {
#define L4 *t++=*f++; *t++=*f++;
	L4 L4 L4 L4 } }
/* a layer that changes: the next picture goes into the map that is not shown, then the board is told to show that one */
typedef struct { volatile u16* m[2]; const u16* data; u16 words,n,shown,side,*reg; } Plate; static Plate plate2,plate3;
static void plate_set(Plate* p,volatile u16* a,volatile u16* b,const void* data,u16 words,u16 n,u16* reg) { p->m[0]=a; p->m[1]=b; p->data=data; p->words=words; p->n=n; p->shown=0xFFFF; p->side=0; p->reg=reg; }
static void plate(Plate* p,u16 k) { if (k>=p->n) k=p->n-1; if (k==p->shown) return; p->shown=k; p->side^=1; copy(p->m[p->side],p->data+(u32)k*p->words,p->words); *p->reg=(u32)p->m[p->side]>>8; }
static void colours(const void* from) { const u16* s=from; volatile u16* d=COLOURS; for (u16 i=0;i<2048;i++) *d++=*s++; }
static void show(u16 order,u16 ctrl) { regs.pal=0x90C0; regs.row=0; regs.ctrl=ctrl; regs.layers=order|2|4|8; }
#define ORDER(a,b,c,d) ((a)<<6|(b)<<8|(c)<<10|(d)<<12) /* from behind to the front; 0 are the things */
static void blank(void) { fill(S1,BLANK8,0,4096); fill(S2A,BLANK16,0,4096); fill(S2B,BLANK16,0,4096); fill(S3A,BLANK32,0,4096); fill(S3B,BLANK32,0,4096); regs.x1=regs.y1=regs.x2=regs.y2=regs.x3=regs.y3=0; regs.s1=0x9000; regs.s2=0x9040; regs.s3=0x9080; }

/* ---- text: 48 letters in a line */
static void text(u16 x,u16 y,const char* s,u16 c) { while (*s) { volatile u16* p=S1+(((((y+2)&31)+((x+8)<<5)+(((y+2)&32)<<6)))<<1); p[0]=*s++; p[1]=c; x++; } }
static char* number(char* e,u32 v) { *e=0; do { u32 q=0; u16 r=0; for (s16 b=31;b>=0;b--) { r=r<<1|(v>>b&1); q<<=1; if (r>=10) r-=10,q|=1; } *--e='0'+r; v=q; } while (v); return e; }
static void decimal(u16 right,u16 y,u16 v,u16 c) { char b[12],o[8]; char* e=number(b+11,v); u16 n=b+11-e,i=0; for (;i+1<n;i++) o[i]=e[i]; if (n<2) o[i++]='0'; o[i++]='.'; o[i++]=e[n-1]; o[i]=0; text(right-i,y,o,c); }
static void hex(char* s,u32 v) { for (s16 i=7;i>=0;i--) { s[i]="0123456789ABCDEF"[v&15]; v>>=4; } s[8]=0; }

/* ---- the figures: pictures cut out of the Dreamcast version, a new one every few steps; in between they follow their way, point by point */
static const u16 *fhead,*fidx,*fpiece; static const s16* path; static u16 ways;
static inline void pieces(const u16* p,u16 n,s16 dx,s16 dy) { for (;n;--n,p+=4) { s16 x=(s16)p[0]+dx,y=(s16)p[1]+dy,w=((p[3]>>8&15)+1)<<4,h=((p[3]>>12)+1)<<4; if (x<384&&y<224&&x+w>0&&y+h>0) put(x,y,p[2],p[3]); } }
static void figure(u16 i) { const u16* h=fhead+i*6; s16 s=step-h[0]; u16 k=0; if (s>0) { k=quotient((u16)s,h[1]); if (k>=h[2]) k=h[2]-1; }
	/* FLIGHT's endless chain of cats closes at step 375: every cat takes the next one's place, so a picture from before that is wrong. Take the next one at once */
	if (sc==0&&i<6&&step>=375&&h[0]+k*h[1]<375&&k+1<h[2]) k++;
	const u16* c=fidx+(h[4]+k)*2; if (!c[1]) return;
	const s16 *a=path+MUL(step,ways)+h[3]*2,*b=path+MUL(h[0]+k*h[1],ways)+h[3]*2; s16 dx=(a[0]-b[0]+8)>>4,dy=(a[1]-b[1]+8)>>4; if (dx>90||dx<-90||dy>90||dy<-90) dx=dy=0; pieces(fpiece+c[0]*4,c[1],dx,dy); }
#define FIGURES(n) { fhead=U(f##n##_head); fidx=U(f##n##_idx); fpiece=U(f##n##_pieces); path=W(path##n); ways=PATH##n*2; }
static inline s16 way(u16 s,u16 anchor,u16 axis) { return path[MUL(s,ways)+anchor*2+axis]; }
static void hud(void) { u16 k=quotient((u32)step*80,STEPS); for (u16 i=0;i<5;i++) { u16 v=k>16?16:k; k-=v; put(292+(i<<4),7,U(BAR)[v],31); } }

/* ---- where a place of the scene is on the screen: the camera of the Dreamcast version, step by step. Places are 1/64, the screen 1/16 of a point; deep: 256 is one unit */
static const s16* cam_a; static const s32* cam_b; static s16 px_,py_; static u16 deep_;
static void camera(const void* a,const void* b,u16 s) { cam_a=W(a)+MUL(s,9); cam_b=(const s32*)(b)+s*3; }
static u16 project(s16 x,s16 y,s16 z) { const s16* c=cam_a; s32 d=cam_b[2]+MUL(c[6],x)+MUL(c[7],y)+MUL(c[8],z); if (d<(s32)3<<20) return 0; u16 D=d>>12; deep_=D; s32 n=cam_b[0]+MUL(c[0],x)+MUL(c[1],y)+MUL(c[2],z),m=cam_b[1]+MUL(c[3],x)+MUL(c[4],y)+MUL(c[5],z); s32 lim=(s32)D<<14; if (n>lim||n<-lim||m>lim||m<-lim) return 0; px_=over(n,D); py_=over(m,D); return 1; }

/* ---- sparks, drops and dust: each pushes all others away. Places are 1/65536 */
#define MANY 96
typedef struct { s32 x,y,z,vx,vy,vz; s16 life; } Bit; static Bit bits[MANY]; static u8 alive[MANY]; static u16 nalive,turn_;
static const s16 FALL[4]={131,-393,-131,-459}; static u16 pushes[1024];
static s16 at_[MANY][3];
static void push(u16 pushers) { u16 n=nalive; if (!n||!pushers) return;
 for (u16 a=0;a<n;++a) { Bit* p=bits+alive[a]; at_[a][0]=p->x>>11; at_[a][1]=p->y>>11; at_[a][2]=p->z>>11; }
	/* only so many get pushed in each step, in turn, by that much more */
	u16 times=quotient(n+pushers-1,pushers); for (u16 m=0;m<pushers;++m) { if (turn_>=n) turn_=0; u16 a=turn_++; Bit* p=bits+alive[a]; s16 x=at_[a][0],y=at_[a][1],z=at_[a][2]; s32 vx=0,vy=0,vz=0; const s16* q=at_[0]; for (u16 b=n;b;--b,q+=3) { s16 dx=q[0]-x,dy=q[1]-y,dz=q[2]-z; u32 d=(u32)(MUL(dx,dx)+MUL(dy,dy)+MUL(dz,dz))>>5; if (d>1023) continue; s16 k=pushes[d]>>1; vx+=MUL(dx,k); vy+=MUL(dy,k); vz+=MUL(dz,k); } p->vx-=MUL(vx>>8,times); p->vy-=MUL(vy>>8,times); p->vz-=MUL(vz>>8,times); } }
static void dust(u16 part) {
 u16 most=part==3?72:96,every=part==3?1:part==1?2:4; if (every==1||!(step&(every-1))) for (u16 i=0;i<most;++i) if (bits[i].life<=0) { Bit* p=bits+i; s32 a=(s32)rnd()-32768,b=(s32)rnd()-32768; u16 c=rnd(); p->life=118; p->vx=a>>3; p->vz=b>>3; p->vy=0; if (part==0) { p->x=MUL(a>>1,60)+(3L<<16); p->y=(3L<<16)+MUL(c>>1,20); p->z=MUL(b>>1,60)+(6L<<16); p->vy=3277; } else if (part==1) { p->x=(rnd()&1?3L<<16:-(3L<<16))+a; p->y=104858; p->z=-(2L<<16)+MUL(rnd()>>1,80); p->vy=5243+(c>>3); p->vz=-6554; } else if (part==2) { p->x=MUL(a>>1,28); p->y=MUL(c>>1,18)+(3L<<16); p->z=(b<<3)+(4L<<16); } else { p->x=MUL((s16)(rnd()&3)*2-3,13107)*16+a; p->y=32768; p->z=12L<<16; p->vy=11141+(c>>3); } break; }
	nalive=0; for (u16 i=0;i<most;++i) { Bit* p=bits+i; if (p->life<=0) continue; p->x+=p->vx; p->y+=p->vy; p->z+=p->vz; p->vy+=FALL[part]; if (p->y<6554) { p->y=6554; p->vy=-(p->vy>>1)-(p->vy>>3); } if (--p->life>0) alive[nalive++]=i; } }
static const u8 PUSHERS[4]={PUSH0,PUSH1,PUSH2,PUSH3};
static struct { s16 x,y; u16 code; } spot_[MANY];
static void dust_out(u16 part) { for (u16 i=step&3;i<MANY;i+=4) { Bit* p=bits+i; spot_[i].code=0; if (p->life<=0||!project(p->x>>10,p->y>>10,p->z>>10)) continue; s16 l=p->life; u16 k=part==1||part==2?(l>60?1:2):l>80?0:l>40?1:2; if (deep_>30*256&&k<3) ++k; spot_[i].x=(px_>>4)-8; spot_[i].y=(py_>>4)-8; spot_[i].code=U(DOT)[k]; }
	for (u16 i=0;i<MANY;++i) if (spot_[i].code&&bits[i].life>0) put(spot_[i].x,spot_[i].y,spot_[i].code,30); }

/* ======== FLIGHT: a cat falls upward out of its own mouth, over a land of loudspeakers. People are the mountains. */
static void flight_in(void) { FIGURES(0); blank(); colours(PAL0); plate_set(&plate3,S3A,S3B,skyF,skyF_w,skyF_n,&regs.s3); plate_set(&plate2,S2A,S2B,land,land_w,land_n,&regs.s2); plate(&plate3,0); show(ORDER(3,2,0,1),0x0E); }
static void flight_out(void) { camera(cam0a,cam0b,step); hud(); const u16* am=U(amp_idx)+(step>>1)*3; const u16* al=U(amp_list)+am[0]*4; list(al,am[1]); 
	for (u16 i=0;i<7;++i) figure(i);
	list(al+am[1]*4,am[2]);
	dust_out(0);

	/* the people that are mountains are far away: one picture of them, moved as the camera moves */ { if (project(0,0,100*64)) { s16 X=px_>>4,Y=py_>>4; camera(cam0a,cam0b,300); project(0,0,100*64); camera(cam0a,cam0b,step); const u16* c=U(far_idx); 
	pieces(U(far_pieces),c[1],X-(px_>>4),Y-(py_>>4));
	} }
	{ u16 t=step; while (t>=60) t-=60; { u16 k=(t+1)>>1; plate(&plate2,k>=30?0:k); } } regs.x3=wave(quotient((u32)step*1024,900),28); regs.y3=0; regs.x2=0; regs.y2=0; }

/* RACE: a road made of tongue between teeth. Every car is driven by a smaller car. The finish line apologizes and walks backwards */
static s16 refx;
static void race_in(void) { FIGURES(1); blank(); colours(PAL1); plate_set(&plate3,S3A,S3B,skyR,skyR_w,skyR_n,&regs.s3); plate_set(&plate2,S2A,S2B,ground,ground_w,ground_n,&regs.s2); plate(&plate3,0); camera(cam1a,cam1b,40); project(0,0,-6*64); refx=px_>>4; show(ORDER(3,2,0,1),0x0F); }
static void race_out(void) { camera(cam1a,cam1b,step); hud(); { const s16* p=W(PUFFS)+MUL(step,30); for (u16 i=0;i<10;++i,p+=3) put(p[0],p[1],U(DOT)[p[2]<2?4:5],30); } for (u16 i=0;i<8;++i) figure(i); dust_out(1);
	/* the ground goes aside with the camera, near lines more than far ones */ { s16 off=0; if (project(0,0,-6*64)) off=(px_>>4)-refx; const u16* wd=U(ROADW); s32 s=0; u16 last=0xFFFF; s16 v=0; for (u16 y=0;y<224;++y) { u16 k=wd[y]; if (k!=last) { last=k; v=-(MUL(off,k)>>8); } row[y]=v; } }
	{ u16 q=quotient((u32)step*11,15); u16 r=q-quotient(q,15)*15; plate(&plate2,r); } regs.x3=wave(quotient((u32)step*1024,700),24); regs.x2=regs.y2=0; }

/* CROWD: the microphone tells the jokes, the cat is only its stand. The laughter comes late, on its own legs */
static void crowd_in(void) { FIGURES(2); blank(); colours(PAL2); plate_set(&plate3,S3A,S3B,room,room_w,room_n,&regs.s3); plate_set(&plate2,S2A,S2B,cats,cats_w,cats_n,&regs.s2); show(ORDER(3,0,2,1),0x0F); }
static void crowd_out(void) { camera(cam2a,cam2b,step); hud();
	if ((step>198&&step<300)||step>552) for (u16 i=0;i<14;++i) { u16 t=(quotient((u32)step*32,60)+quotient(i*64,14))&63; /* an eye flies from the laughter to the stage */ if (t<58&&project(487-MUL(t,9)+wave(i*379,192),295+MUL(t,5)+wave(i*717+step*3,64),320-MUL(t,4))) put((px_>>4)-8,(py_>>4)-8,U(EYE)[t<16?0:t<32?1:t<46?2:3],30); }
	figure(1); figure(0); dust_out(2);
	{ u16 k=quotient(step,48); plate(&plate3,k); u16 r=k*48; if (r>599) r=599; regs.x3=-((way(step,2,0)-way(r,2,0))>>4); regs.y3=-((way(step,2,1)-way(r,2,1))>>4); }
	/* the rows of cats move past each other as the camera moves: near ones twice as far as far ones */ { u16 k=step<2?0:quotient(step-2,20); plate(&plate2,k); u16 r=2+k*20; if (r>599) r=599; s16 d=(way(step,2,0)-way(r,2,0))>>4; s16 up=(way(step,2,1)-way(r,2,1))>>4; if ((step>192&&step<234)||step>552) { s16 h=sn(quotient((u32)step*2253,60))>>12; up+=h<0?h:-h; } regs.x2=0; regs.y2=-up;
		s32 s=(s32)d<<8,ds=over((s32)d<<8,224-CATS_TOP); for (u16 y=0;y<224;++y) { if (y>=CATS_TOP) s+=ds; row[y]=-(s16)(s>>8); } } }

/* BATTLE: the band plays at its own funeral. What hangs on the strings of the guitar was somebody */
static void strings_step(void) { const u16* i=U(str_idx)+(step>>1)*2; list(U(str_list)+i[0]*4,i[1]); }
static u16 flame;
static void fire_out(void) { u16 f=quotient(step>>2,FIRE_N); f=(step>>2)-f*FIRE_N; if (!step||(f!=flame&&step-quotient(step,50)*50>=2)) { /* not right after the backdrop changes: that would be too much for one step */
	flame=f; const u16* m=U(fire)+MUL(f,96*FIRE_ROWS); volatile u16* col=S1+(((FIRE_TOP+2)+(8<<5))<<1);
	for (u16 x=0;x<48;++x,col+=64) { u32* p=(u32*)col; const u32* q=(const u32*)m; for (u16 y=0;y<FIRE_ROWS;++y) *p++=*q++; m=(const u16*)q; } }
	u16 r=100+flame*4; regs.x1=-((way(step,11,0)-way(r,11,0))>>4); regs.y1=-((way(step,11,1)-way(r,11,1))>>4); }
static void battle_in(void) { FIGURES(3); blank(); colours(PAL3); plate_set(&plate3,S3A,S3B,backp,backp_w,backp_n,&regs.s3); plate_set(&plate2,S2A,S2B,pit,pit_w,pit_n,&regs.s2); show(ORDER(3,1,0,2),0x0E); }
static void battle_out(void) { camera(cam3a,cam3b,step); hud(); for (u16 i=0;i<11;++i) figure(i); 
	strings_step();
	dust_out(3);
	fire_out();

	{ u16 k=quotient(step,50); plate(&plate3,k); u16 r=k*50; if (r>599) r=599; regs.x3=-((way(step,11,0)-way(r,11,0))>>4); regs.y3=-((way(step,11,1)-way(r,11,1))>>4); }
	{ u16 k=step<1?0:quotient(step-1,12);
	plate(&plate2,k);
 u16 r=1+k*12; if (r>599) r=599; regs.x2=-((way(step,11,0)-way(r,11,0))>>4); s16 h=sn(quotient((u32)step*2048,60))>>12; regs.y2=h<0?h:-h; } }

/* ======== the scenes, one after the other */
static void (*const IN[4])(void)={flight_in,race_in,crowd_in,battle_in}; static void (*const OUT_[4])(void)={flight_out,race_out,crowd_out,battle_out}; static const char* const NAMES[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static u16 fps10[4],low[4],load_[4],most[4];
static void waitfor(u16 t) { while ((s16)(tick-t)<0); }
static void scene(u16 p) { u16 t0=tick,sec,pics=0,secp=0; sc=p; rs=0x2463535UL+p*77; step=0; nalive=0; turn_=0; memset(bits,0,sizeof bits); memset(spot_,0,sizeof spot_); begin(); regs.layers=0; finish(); SOUND=0x10|p; IN[p]();
	{ u16 lay=regs.layers; regs.layers=0; begin(); OUT_[p](); finish(); begin(); OUT_[p](); finish(); begin(); finish(); waitfor(t0+SETUP-1); regs.layers=lay; } waitfor(t0+SETUP); u16 t1=tick; sec=t1; low[p]=999; idlemin=0xFFFF; idlesum=0;
	for (;step<STEPS||PART>=0;) { begin(); dust(p); push(p||(step&1)?PUSHERS[p]:0); OUT_[p](); mix(things_); for (u16 k=0;k<nalive;k+=7) { mix(bits[alive[k]].x); s32 h=bits[alive[k]].y; __asm__("":"+d"(h)); mix(h>>8); } /* without the asm line the compiler reads a word at an odd address, which a 68000 cannot */ finish(); step++; pics++; secp++; if ((u16)(tick-sec)>=60) { if (secp<low[p]) low[p]=secp; sec+=60; secp=0; } if (PART>=0&&step==STEPS) step=0; }
	u16 dt=tick-t1; fps10[p]=quotient((u32)pics*600,dt); load_[p]=quotient(idlesum,STEPS); most[p]=idlemin; waitfor(t0+SLOT); }
static void page(const void* pal,const void* data) { blank(); colours(pal); plate_set(&plate3,S3A,S3B,data,256,1,&regs.s3); plate(&plate3,0); show(ORDER(3,2,0,1),0x0E); }
int main(void) { __asm__ volatile("move.w #0x2000,%sr"); SOUND=0; { const u16* p=U(PUSHTAB); for (u16 i=0;i<1024;i++) pushes[i]=p[i]; }
	if (PART<0) { begin(); regs.layers=0; finish(); page(PAL4,title); text(14,5,"EMULATION BENCHMARKS",0); text(18,24,"CPS-1 ARCADE",0); text(13,26,"YOU ARE BEING MEASURED",2); text(1,26,"VERSION " VERSION,3); begin(); finish(); u16 t=tick; waitfor(t+2); SOUND=1; waitfor(t+240); }
	u16 first=tick; if (PART>=0) for (;;) scene(PART); for (u16 p=0;p<4;p++) scene(p);
	u16 took=tick-first; SOUND=0x20; begin(); regs.layers=0; finish(); page(PAL5,result); char b[12]; text(13,3,"YOU HAVE BEEN MEASURED",1); text(8,6,"SCENE      GAME FPS    LOWEST",3);
#ifdef TIME
	text(38,6,"IDLE",3);
#endif
	for (u16 p=0;p<4;p++) { u16 y=8+p*2; text(8,y,NAMES[p],0); decimal(27,y,fps10[p],1); char* e=number(b+11,low[p]); text(37-(b+11-e),y,e,0);
#ifdef TIME
		{ char c[12]; text(38,y,number(c+11,load_[p]),2); text(1,y,number(b+11,most[p]),2); }
#endif
	}
	text(14,16,"THAT IS ALL OF YOU.",4); { u16 s10=quotient((u32)took*10,60); text(8,18,"FULL SPEED",3); decimal(28,18,s10,0); text(29,18,"SECONDS",3); text(8,20,"YOUR SPEED",3); char* e=number(b+11,(u32)s10*10); text(28-(b+11-e),20,e,1); text(29,20,"/ SECONDS",1); }
	text(8,22,"SAME RUN CHECK",3); hex(b,check); text(24,22,b,check==RIGHT?0:5); text(6,24,"PURMARK BENCHMARKS: CPS-1, VERSION " VERSION,3); for (;;) { begin(); finish(); } }
