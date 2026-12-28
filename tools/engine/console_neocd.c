/* console_neocd.c : PurMark Emulation Benchmarks for the Neo Geo CD (68000 with 12 MHz, 381 sprites of 16 point columns, 96 in a line, a layer of letters, Z80 with YM2610).
   The four scenes of the Dreamcast version: its figures, backdrops and grounds were drawn by the Dreamcast program and cut for this console (make_neocd.py). The same method as on the CPS-1 arcade board.
   Every scene is 600 steps, a new picture every step. Nothing is read from buttons. -DPART=n repeats one scene, -DCOUNT measures how many sprites stand in one line.
   The picture is made in the half of the sprites that is not shown; in the pause between two pictures the halves change places */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32; typedef long s32;
#ifdef AES	/* the cartridge for the Neo Geo home console: the tables are in the cartridge (build_neogeo.py) */
#define assets ((const u8*)0x200000)
#else
#define assets ((const u8*)0x120000)	/* BENCHD.PRG, loaded there by the disc */
#endif
#include "data.h"
static s16 sn(u16 a);
#include "neocd_dust.h"
#ifndef PART
#define PART -1
#endif
#define HZ10 596	/* pictures the console shows in 10 seconds */
#define SLOT 626	/* 10.5 seconds */
#define SETUP 8
#define TITLE_TICKS 238	/* 4 seconds */
#define STEPS 600
#define R8(a) (*(volatile u8*)(a))
#define R16(a) (*(volatile u16*)(a))
#define vput(a,d) (*(volatile u32*)0x3C0000=(u32)(u16)(a)<<16|(u16)(d))	/* place and value at once: the interrupt of the lines can't come between */
#define COLOUR ((volatile u16*)0x400000)
#define SCB2 0x8000
#define SCB3 0x8200
#define SCB4 0x8400
#define W(n) ((const s16*)(n))
#define U(n) ((const u16*)(n))
#define L(n) ((const u32*)(n))
#define HALF 190	/* sprites of one half: 1 to 190 and 191 to 380 */

volatile u16 tick; static volatile u8 ready; static volatile u8 sound_,sent_;
void* memset(void* d,int c,unsigned long n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,unsigned long n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }
/* what run/check.py reads: PMRK, 1, where the game is (0 to 4, 9: the end), check number, pictures a second x 10 of the four scenes, lowest of each. Behind it, for the one who builds: */
volatile u8 report[48] __attribute__((aligned(2)));

/* ---- what the processor can do by itself */
static inline u16 quotient(u32 a,u16 b) { __asm__("divu.w %1,%0":"+d"(a):"dm"(b):"cc"); return a; }
static inline s16 over(s32 a,s16 b) { __asm__("divs.w %1,%0":"+d"(a):"dm"(b):"cc"); return a; }
static inline s16 high(s32 v) { __asm__("swap %0":"+d"(v)::"cc"); return v; }
static s16 sn(u16 a) { return W(SINE)[a&1023]; }
static inline s16 wave(u16 a,s16 k) { return high(MUL(sn(a),k)<<2); }

/* ---- the sprites */
typedef struct { u16 n,fig; u16 x[HALF],y[HALF]; const u16* col[HALF]; } Half; static Half half_[2]; static u8 back; static Half* H_; static u16 nbase_;
typedef struct { const u16* data; u16 n,cols,rows; s16 x,y; u16 base,wide; u16 pic[2],first[2],head_y[2]; u8 on; } Layer; static Layer lay[3]; static u8 nlay;
static u16 free_,low_,front_; /* figures are given out from high numbers down: the first one is in front */
static u16 dropped,most_,linemax; static u16 step_,sc;
#ifdef COUNT
static u8 line_[224]; volatile u16 hot[128]={0x484F}; static void count(s16 y,s16 h,u16 n) { s16 e=y+h; if (y<0) y=0; if (e>224) e=224; for (;y<e;y++) line_[y]+=n; }
#else
#define count(y,h,n)
#endif
static u16 base_of(u8 b) { return b?1+HALF:1; }
/* n words one after the other to sprite memory from place a on. The chip counts the place on by itself; the interrupts, which write too, wait for the end of the run (a column: half a line) */
#define PORT (*(volatile u16*)0x3C0002)
static inline __attribute__((always_inline)) void stream(u16 a,const u16* p,u16 n) { u16 k=n>>3;
	__asm__ volatile("move.w #0x2700,%%sr\n\tmove.w %2,0x3C0000\n\tbra 2f\n1:\t.rept 8\n\tmove.w (%0)+,(%3)\n\t.endr\n2:\tdbra %1,1b":"+a"(p),"+d"(k):"d"(a),"a"(&PORT):"cc","memory");
	for (n&=7;n;n--) PORT=*p++; __asm__ volatile("move.w #0x2000,%%sr":::"cc","memory"); }
static inline void blank(u16 a,u16 n) { __asm__ volatile("move.w #0x2700,%%sr":::"cc","memory"); R16(0x3C0000)=a; do PORT=0; while (--n); __asm__ volatile("move.w #0x2000,%%sr":::"cc","memory"); }
/* a column of h tiles at screen point x,y. col: h pairs of tile and attribute */
static inline __attribute__((always_inline)) void put(s16 x,s16 y,u16 h,const u16* col) { if ((u16)(x+7)>318||y>=224||y+(s16)(h<<4)<=0) return; if (free_<=low_) { dropped++; return; } u16 s=--free_,n=nbase_+s;
	if (H_->col[s]!=col) { H_->col[s]=col; stream(n<<6,col,h<<1); }
	H_->x[s]=(u16)x<<7; H_->y[s]=(u16)((496-y)&511)<<7|h; count(y,h<<4,1); }
/* a list of strips, ready as the chip wants them (x, y with height, place of the column), all moved by dx,dy */
static void strips(const u16* p,u16 n,s16 dx,s16 dy) { u16 space=free_-low_; if (n>space) { dropped+=n-space; n=space; } if (!n) return;
	u16 s=free_; free_-=n; u16 dx7=(u16)dx<<7,dy7=(u16)dy<<7; u16* xs=H_->x+s; u16* ys=H_->y+s; const u16** cs=H_->col+s; u16 at=nbase_+s;
	do { u16 xw=*p++ +dx7,yw=*p++ -dy7; const u16* col=*(const u16* const*)p; p+=2; at--;
		*--xs=xw; *--ys=yw; if (*--cs!=col) { *cs=col; stream(at<<6,col,(yw&63)<<1); }
#ifdef COUNT
		{ s16 cy=(496-(yw>>7))&511; if (cy>384) cy-=512; count(cy,(yw&63)<<4,1); }
#endif
	} while (--n); }

/* ---- layers: chains of sprites side by side. The first one says where all of them are */
static void layer(u8 i,const void* data,u16 n,u16 cols,u16 rows,s16 x,s16 y,u16 slot,u16 wide) { Layer* l=lay+i; l->data=data; l->n=n; l->cols=cols; l->rows=rows; l->x=x; l->y=y; l->base=slot; l->wide=wide; l->pic[0]=l->pic[1]=0xFFFF; l->first[0]=l->first[1]=0xFFFF; l->head_y[0]=l->head_y[1]=0; l->on=1; if (nlay<=i) nlay=i+1;
	for (u8 b=0;b<2;b++) for (u16 k=1;k<wide;k++) vput(SCB3+base_of(b)+slot+k,0x40); }
#define LAYER(i,name,slot,wide) layer(i,name,name##_n,name##_cols,name##_rows,name##_x,name##_y,slot,wide)
/* shows picture k of a layer moved by dx,dy. lo, hi: the least and most that lines of it are moved besides. Gives the first column's place on the screen */
static s16 layer_show(u8 i,u16 k,s16 dx,s16 dy,s16 lo,s16 hi) { Layer* l=lay+i; if (k>=l->n) k=l->n-1; s16 x=l->x+dx,y=l->y+dy; s16 f=(8-x-hi)>>4; if (f>(s16)l->cols-(s16)l->wide) f=l->cols-l->wide; if (f<0) f=0;
	u16 n=base_of(back)+l->base;
	if (l->pic[back]!=k||l->first[back]!=f) { l->pic[back]=k; l->first[back]=f; const u16* p=l->data+(MUL(k,l->cols)+f)*(u32)(l->rows<<1);
		u16 w=l->rows<<1; for (u16 c=0;c<l->wide;c++,p+=w) { u16 at=(n+c)<<6; if (f+c<l->cols) stream(at,p,w); else blank(at,w); } }
	x+=f<<4; vput(SCB4+n,(u16)x<<7); l->head_y[back]=(u16)((496-y)&511)<<7|l->rows; count(y,l->rows<<4,l->wide); return x; }

/* ---- the lines of a layer that moves each line by its own amount: a new place every second line */
static u16 rows_[2][114]; static u16 begin_[2],first_[2],head_[2];
volatile u16* lineat; u32 linehead; volatile u16 left_;
static u16* line_start(u8 lay_i,u16 from) { begin_[back]=from; head_[back]=base_of(back)+lay[lay_i].base; return rows_[back]; }

/* ---- a picture: begin, fill, finish */
static void begin(void) { back^=1; H_=half_+back; nbase_=base_of(back); free_=front_; begin_[back]=0;
#ifdef COUNT
	memset(line_,0,224);
#endif
}
static void finish(void) { Half* a=H_; u16 used=front_-free_; if (used+low_>most_) most_=used+low_; a->fig=free_; if (used) stream(SCB4+nbase_+free_,a->x+free_,used);
#ifdef COUNT
	{ u8 over96=0; for (u16 y=0;y<224;y++) { if (line_[y]>96) { u16 k=hot[1]; if (k<60) { hot[2+k]=sc<<13|y<<0; hot[64+k]=step; hot[1]=k+1; } y=224; break; } } for (u16 y=0;y<224;y++) { if (line_[y]>linemax) linemax=line_[y]; if (line_[y]>96) over96=1; } dropped+=over96; }
#endif
	ready=1; while (ready) ; }
/* in the pause between two pictures: the new half appears, the old one goes */
static u16 shown_fig[2];
static void swap(void) { u8 b=back,o=b^1; u16 n=base_of(b); Half* a=half_+b;
	for (u16 i=0;i<nlay;i++) if (lay[i].on) { vput(SCB3+n+lay[i].base,lay[i].head_y[b]); vput(SCB3+base_of(o)+lay[i].base,0); }
	{ u16 f=a->fig,was=shown_fig[b]; if (f<front_) { const u16* p=a->y+f; R16(0x3C0000)=SCB3+n+f; for (u16 k=front_-f;k;k--) PORT=*p++; } if (was<f) { R16(0x3C0000)=SCB3+n+was; for (u16 k=f-was;k;k--) PORT=0; } shown_fig[b]=f; }
	{ u16 was=shown_fig[o]; if (was<front_) { R16(0x3C0000)=SCB3+base_of(o)+was; for (u16 k=front_-was;k;k--) PORT=0; } shown_fig[o]=front_; } }
extern void raster(void); extern volatile u32 vec_line; static u8 shown_b;
void vblank_c(void) { R8(0x300001)=0; R16(0x3C000C)=4; tick++;
	u16 b=ready?begin_[back]:begin_[shown_b];
	if (b) { u32 n=(u32)(b+37)*384-226; R16(0x3C0008)=n>>16; R16(0x3C000A)=n; R16(0x3C0006)=0xD0; } else R16(0x3C0006)=0;
	if (sound_!=sent_) { sent_=sound_; R8(0x320000)=sound_; }
	if (ready) { swap(); shown_b=back; ready=0; }
	if (!b) return;
	vput(SCB4+head_[shown_b],first_[shown_b]); lineat=rows_[shown_b]; linehead=(u32)(SCB4+head_[shown_b])<<16; vec_line=(u32)raster; left_=(223-b)/2;
	while ((R16(0x3C0006)>>7)==0x1F0) ; R16(0x3C0008)=0; R16(0x3C000A)=2*384-1; }

/* ---- the screen between scenes */
static void hide(void) { while (ready) ; R16(0x3C0006)=0; for (u16 i=1;i<381;i++) { vput(SCB3+i,0); vput(SCB2+i,0xFFF); vput(SCB4+i,0); } for (u16 i=0;i<0x500;i++) vput(0x7000+i,0);
	for (u8 b=0;b<2;b++) { Half* a=half_+b; for (u16 s=0;s<HALF;s++) { a->col[s]=0; a->y[s]=0; } a->fig=0; shown_fig[b]=HALF; begin_[b]=0; } nlay=0; lay[0].on=lay[1].on=lay[2].on=0; low_=0; front_=HALF; free_=HALF; }
static void colours(const void* from) { const u16* s=from; volatile u16* d=COLOUR; for (u16 i=0;i<4080;i++) *d++=*s++; COLOUR[0]=0x8000; COLOUR[4095]=0x8000; }

/* ---- letters: columns 1 to 38 and 28 lines of 8 points are seen */
static void text(u16 x,u16 y,const char* s,u16 c) { for (;*s;s++,x++) vput(0x7000+x*32+y+2,c<<12|(u8)*s); }
static void middle(u16 y,const char* s,u16 c) { u16 n=0; while (s[n]) n++; text(20-((n+1)>>1),y,s,c); }
static char* number(char* e,u32 v) { *e=0; do { u32 q=0; u16 r=0; for (s16 b=31;b>=0;b--) { r=r<<1|(v>>b&1); q<<=1; if (r>=10) r-=10,q|=1; } *--e='0'+r; v=q; } while (v); return e; }
static void decimal(u16 right,u16 y,u16 v,u16 c) { char b[12],o[10]; char* e=number(b+11,v); u16 n=b+11-e,i=0; for (;i+1<n;i++) o[i]=e[i]; if (n<2) o[i++]='0'; o[i++]='.'; o[i++]=e[n-1]; o[i]=0; text(right-i,y,o,c); }
static void hex(char* s,u32 v) { for (s16 i=7;i>=0;i--) { s[i]="0123456789ABCDEF"[v&15]; v>>=4; } s[8]=0; }
/* how far the scene is: seven signs at the top */
static u16 barshown;
static void hud(void) { u16 k=quotient((u32)step*56,STEPS); if (k==barshown) return; barshown=k; for (u16 i=0;i<7;i++) { u16 v=k>8?8:k; k-=v; vput(0x7000+(31+i)*32+1+2,7<<12|(128+v)); } }

/* ---- the figures: a new picture every few steps; in between they follow their way, point by point */
static const u16 *fhead,*fst; static const u32* fidx; static const s16* path; static u16 ways;
static void figure(u16 i) { const u16* h=fhead+i*6; s16 s=step-h[0]; u16 k=0; if (s>0) { k=quotient((u16)s,h[1]); if (k>=h[2]) k=h[2]-1; }
#ifdef AES	/* FLIGHT's endless chain of cats closes at step 375: every cat takes the next one's place, so a picture from before that is wrong. Take the next one at once */
	if (sc==0&&i<6&&step>=375&&h[0]+k*h[1]<375&&k+1<h[2]) k++;
#endif
	const u32* c=fidx+(h[4]+k)*2; if (!c[1]) return;
	const s16 *a=path+MUL(step,ways)+h[3]*2,*b=path+MUL(h[0]+k*h[1],ways)+h[3]*2; s16 dx=(a[0]-b[0]+8)>>4,dy=(a[1]-b[1]+8)>>4; if (dx>90||dx<-90||dy>90||dy<-90) dx=dy=0; strips(fst+(c[0]<<2),c[1],dx,dy); }
#define FIGURES(n) { fhead=U(f##n##_head); fidx=L(f##n##_idx); fst=U(f##n##_st); path=W(path##n); ways=PATH##n*2; }
static inline s16 way(u16 s,u16 anchor,u16 axis) { return path[MUL(s,ways)+anchor*2+axis]; }

/* ---- where a place of the scene is on the screen: the camera of the Dreamcast version, step by step. Places are 1/64, the screen 1/16 of a point */
static const s16* cam_a; static const s32* cam_b; static s16 px_,py_; static u16 deep_;
static void camera(const void* a,const void* b,u16 s) { cam_a=W(a)+MUL(s,9); cam_b=(const s32*)(b)+s*3; }
static u16 project(s16 x,s16 y,s16 z) { const s16* c=cam_a; s32 d=cam_b[2]+MUL(c[6],x)+MUL(c[7],y)+MUL(c[8],z); if (d<(s32)3<<20) return 0; u16 D=d>>12; deep_=D; s32 n=cam_b[0]+MUL(c[0],x)+MUL(c[1],y)+MUL(c[2],z),m=cam_b[1]+MUL(c[3],x)+MUL(c[4],y)+MUL(c[5],z); s32 lim=(s32)D<<14; if (n>lim||n<-lim||m>lim||m<-lim) return 0; px_=over(n,D); py_=over(m,D); return 1; }

/* ---- the sparks on the screen */
static struct { s16 x,y,vx,vy,px,py; const u16* col; } spot_[MANY]; /* places in 1/16 point */
/* a spark is looked at through the camera every 8th step, in between it keeps its pace */
static void dust_out(u16 p,const u16* dot) { for (u16 i=step&7;i<MANY;i+=8) { Bit* b=bits+i; const u16* was=spot_[i].col; spot_[i].col=0; if (b->life<=0||!project(b->x>>10,b->y>>10,b->z>>10)) continue; s16 l=b->life; u16 k=p==1||p==2?(l>60?1:2):l>80?0:l>40?1:2; if (deep_>30*256&&k<3) ++k;
		s16 x=px_-128,y=py_-128,vx=(x-spot_[i].px)>>3,vy=(y-spot_[i].py)>>3; if (!was||l>110||vx>160||vx<-160||vy>160||vy<-160) vx=vy=0; spot_[i].x=spot_[i].px=x; spot_[i].y=spot_[i].py=y; spot_[i].vx=vx; spot_[i].vy=vy; spot_[i].col=U(POOL)+((u32)dot[k]<<1); }
	{ Bit* b=bits; for (u16 i=0;i<MANY;++i,++b) if (spot_[i].col&&b->life>0) { spot_[i].x+=spot_[i].vx; spot_[i].y+=spot_[i].vy; put(spot_[i].x>>4,spot_[i].y>>4,1,spot_[i].col); } } }

/* ======== FLIGHT: a cat falls upward out of its own mouth, over a land of loudspeakers. People are the mountains. */
static void flight_in(void) { FIGURES(0); colours(PAL0); LAYER(0,skyF,0,20); LAYER(1,land,20,20); low_=40; }
static void flight_out(void) { camera(cam0a,cam0b,step); hud(); const u32* am=L(amp_idx)+(step>>1)*3; const u16* al=U(amp_st)+(am[0]<<2); strips(al,am[1],0,0);
	for (u16 i=0;i<7;++i) figure(i);
	strips(al+(am[1]<<2),am[2],0,0);
	dust_out(0,U(DOT0));
	/* the people that are mountains are far away: one picture of them, moved as the camera moves */ if (project(0,0,100*64)) { s16 X=px_>>4,Y=py_>>4; camera(cam0a,cam0b,300); project(0,0,100*64); camera(cam0a,cam0b,step); strips(U(far_st),FAR_N,X-(px_>>4),Y-(py_>>4)); }
	{ u16 t=step; while (t>=60) t-=60; { u16 k=(t+1)>>1; layer_show(1,k>=30?0:k,0,0,0,0); } } layer_show(0,0,-wave(quotient((u32)step*1024,900),28),0,0,0); }

/* RACE: a road made of tongue between teeth. Every car is driven by a smaller car. The finish line apologizes and walks backwards */
static s16 refx;
static void race_in(void) { FIGURES(1); colours(PAL1); LAYER(0,skyR,0,20); LAYER(1,ground,20,24); low_=44; camera(cam1a,cam1b,40); project(0,0,-6*64); refx=px_>>4; }
static void race_out(void) { camera(cam1a,cam1b,step); hud(); { const s16* p=W(PUFFS)+MUL(step,30); for (u16 i=0;i<10;++i,p+=3) put(p[0],p[1],1,U(POOL)+((u32)U(DOT1)[p[2]<2?4:5]<<1)); } for (u16 i=0;i<8;++i) figure(i); dust_out(1,U(DOT1));
	{ u16 q=quotient((u32)step*11,15); u16 r=q-quotient(q,15)*15; layer_show(0,0,-wave(quotient((u32)step*1024,700),24),0,0,0);
	/* the ground goes aside with the camera, near lines more than far ones */ s16 off=0; if (project(0,0,-6*64)) off=(px_>>4)-refx; if (off>48) off=48; if (off<-48) off=-48; s16 x=layer_show(1,r,0,0,off<0?off:0,off>0?off:0);
	u16 from=ROAD_TOP&~1; u16* t=line_start(1,from); const u16* wd=U(ROADW)+from; first_[back]=(u16)(x+(MUL(off,*wd)>>8))<<7; for (u16 y=from+2;y<224;y+=2) { wd+=2; *t++=(u16)(x+(MUL(off,*wd)>>8))<<7; } } }

/* CROWD: the microphone tells the jokes, the cat is only its stand. The laughter comes late, on its own legs */
static void crowd_in(void) { FIGURES(2); colours(PAL2); LAYER(0,room,0,20); LAYER(1,cats,HALF-20,20); low_=20; front_=HALF-20; free_=front_; }
static void crowd_out(void) { camera(cam2a,cam2b,step); hud();
	if ((step>198&&step<300)||step>552) for (u16 i=0;i<14;++i) { u16 t=(quotient((u32)step*32,60)+quotient(i*64,14))&63; /* an eye flies from the laughter to the stage */ if (t<58&&project(487-MUL(t,9)+wave(i*379,192),295+MUL(t,5)+wave(i*717+step*3,64),320-MUL(t,4))) put((px_>>4)-8,(py_>>4)-8,1,U(POOL)+((u32)U(EYE)[t<16?0:t<32?1:t<46?2:3]<<1)); }
	figure(1); figure(0); dust_out(2,U(DOT2));
	{ u16 k=quotient(step,ROOM_EVERY); if (k>=room_n) k=room_n-1; u16 r=k?k*ROOM_EVERY:1; layer_show(0,k,(way(step,2,0)-way(r,2,0))>>4,(way(step,2,1)-way(r,2,1))>>4,0,0); }
	/* the rows of cats move past each other as the camera moves: near ones twice as far as far ones */ { u16 k=step<2?0:quotient(step-2,CATS_EVERY); if (k>=cats_n) k=cats_n-1; u16 r=2+k*CATS_EVERY; if (r>599) r=599; s16 d=(way(step,2,0)-way(r,2,0))>>4; s16 up=(way(step,2,1)-way(r,2,1))>>4; if ((step>192&&step<234)||step>552) { s16 h=sn(quotient((u32)step*2253,60))>>12; up+=h<0?h:-h; } if (d>4) d=4; if (d<-4) d=-4;
		s16 x=layer_show(1,k,0,up,d<0?d*2:d,d>0?d*2:d); u16 from=CATS_TOP&~1; s32 s=(s32)d<<8,ds=over((s32)d<<9,224-CATS_TOP); u16* t=line_start(1,from); first_[back]=(u16)(x+d)<<7; for (u16 y=from+2;y<224;y+=2) { s+=ds; *t++=(u16)(x+(s16)(s>>8))<<7; } } }

/* BATTLE: the band plays at its own funeral. What hangs on the strings of the guitar was somebody */
static void battle_in(void) { FIGURES(3); colours(PAL3); LAYER(0,stage,0,20); LAYER(1,pit,HALF-20,20); low_=20; front_=HALF-20; free_=front_; }
static void battle_out(void) { camera(cam3a,cam3b,step); hud(); for (u16 i=0;i<11;++i) figure(i);
	{ u16 q=(step+2)>>2; if (q>149) q=149; const u32* i=L(str_idx)+q*2; strips(U(str_st)+(i[0]<<2),i[1],0,0); }
	dust_out(3,U(DOT3));
	{ u16 q=quotient(step>>2,fire_n); u16 f=(step>>2)-q*fire_n; u16 r=100+f*4; const u32* i=L(fire_idx)+f*2; strips(U(fire_st)+(i[0]<<2),i[1],(way(step,11,0)-way(r,11,0))>>4,(way(step,11,1)-way(r,11,1))>>4); }
	{ u16 k=quotient(step,50); u16 r=k?k*50:1; layer_show(0,k,(way(step,11,0)-way(r,11,0))>>4,(way(step,11,1)-way(r,11,1))>>4,0,0); }
	{ u16 k=step<1?0:quotient(step-1,PIT_EVERY); if (k>=pit_n) k=pit_n-1; u16 r=1+k*PIT_EVERY; if (r>599) r=599; s16 h=sn(quotient((u32)step*2048,60))>>12; layer_show(1,k,(way(step,11,0)-way(r,11,0))>>4,h<0?-h:h,0,0); } }

/* ======== the scenes, one after the other */
static void (*const IN[4])(void)={flight_in,race_in,crowd_in,battle_in}; static void (*const OUT_[4])(void)={flight_out,race_out,crowd_out,battle_out}; static const char* const NAMES[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static u16 fps10[4]; static u8 low[4];
static void waitfor(u16 t) { while ((s16)(tick-t)<0) ; }
static void put16(u8 i,u16 v) { report[i]=v>>8; report[i+1]=(u8)v; }
static void state(u8 s) { report[5]=s; put16(6,check>>16); put16(8,check); }
#ifdef TIME
volatile u32 prof[24]={0x50524F46}; static u32 now_(void) { u16 t,l; do { t=tick; l=R16(0x3C0006)>>7; } while (t!=tick); l-=0xF8; if (l>=264) l=0; return MUL(t,264)+l; }
#define T(k) { u32 n_=now_(); prof[1+p*5+k]+=n_-mark_; mark_=n_; }
static u32 mark_;
#else
#define T(k)
#endif
static void scene(u16 p) { u16 t0=tick; sc=p; sound_=0x80|(p+2); state(p+1); hide(); IN[p](); dust_start(p); barshown=0xFFFF; most_=0; linemax=0; dropped=0;
	/* the first picture, made while the screen is still dark, and shown when the music says so */
	waitfor(t0+2); begin(); OUT_[p](); waitfor(t0+SETUP-1); finish();
	u16 last=tick,from=last; u8 i=0,worst=255,pics=0;
	for (;;) { T(0); dust_step(p); step++; step_=step; if (step>=STEPS) { if (PART<0) break; dust_start(p); } T(1); begin(); OUT_[p](); T(2); finish(); T(3);
		if (++i==60) { u16 t=tick,d=t-last; u8 f=d==60?60:d>255?(u8)quotient(3600,d):(u8)quotient(3600+(d>>1),d); if (f<worst) worst=f; last=t; i=0; } }
	{ u16 d=tick-from; fps10[p]=quotient((u32)(STEPS-1)*600,d?d:1); if (fps10[p]>600) fps10[p]=600; } low[p]=worst; put16(10+p*2,fps10[p]); report[18+p]=worst; put16(23+p*6,most_); put16(25+p*6,linemax); put16(27+p*6,dropped);
	while (ready) ; waitfor(t0+SLOT); }
static void page(const void* pal,const u16* data,u16 n,u16 cols,u16 rows,s16 x,s16 y) { hide(); colours(pal); layer(0,data,n,cols,rows,x,y,0,20); low_=20; }
#define PAGE(pal,name) page(pal,name,name##_n,name##_cols,name##_rows,name##_x,name##_y)
static void page_show(void) { begin(); layer_show(0,0,0,0,0,0); finish(); }
int main(void) { R8(0x3A001F)=0; R16(0x3C000C)=7; 
#ifndef AES
	R16(0xFF0004)=0x330;	/* a register of the CD console only */
#endif
	vec_line=(u32)raster; R16(0x3C0004)=1; sound_=0; sent_=0; pushes_fill(); check=0;
	report[0]='P'; report[1]='M'; report[2]='R'; report[3]='K'; report[4]=1; state(0);
	front_=HALF; hide(); __asm__ volatile("move.w #0x2000,%sr");
	if (PART<0) { PAGE(PAL4,title); page_show(); middle(5,"EMULATION BENCHMARKS",0); middle(24,CONSOLE,0); middle(26,"YOU ARE BEING MEASURED",2); text(29,24,"VERSION " VERSION,3); { u16 t=tick; waitfor(t+2); sound_=0x81; waitfor(t+TITLE_TICKS); } }
	u16 first=tick; if (PART>=0) for (;;) scene(PART); for (u16 p=0;p<4;p++) scene(p);
	u16 took=tick-first; sound_=0x86; PAGE(PAL5,result); page_show(); char b[12]; middle(3,"YOU HAVE BEEN MEASURED",1); text(5,5,"SCENE      GAME FPS    LOWEST",3);
	for (u16 p=0;p<4;p++) { u16 y=7+p*2; text(5,y,NAMES[p],0); decimal(24,y,fps10[p],1); char* e=number(b+11,low[p]); text(34-(b+11-e),y,e,0); }
	middle(15,"THAT IS ALL OF YOU.",4); { u16 s10=quotient((u32)took*100+HZ10/2,HZ10); text(5,17,"FULL SPEED",3); decimal(25,17,s10,0); text(26,17,"SECONDS",3); text(5,19,"YOUR SPEED",3); char* e=number(b+11,(u32)s10*10); text(25-(b+11-e),19,e,1); text(26,19,"/ SECONDS",1); }
	{ u8 good=check==EXPECT; text(5,21,"SAME RUN CHECK",3); hex(b,check); text(25,21,b,good?0:5); middle(23,good?"AS IT SHOULD BE":"NOT AS IT SHOULD BE",good?4:5); }
	middle(25,CONSOLE ", VERSION " VERSION,3); state(9); for (;;) { R8(0x300001)=0; } return 0; }
