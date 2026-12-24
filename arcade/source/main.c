/* main.c : a benchmark that plays by itself on Capcom's CPS-1 arcade board: 68000 with 12 MHz, three layers, 256 entries of things in front, 3,072 colours, Z80 with FM chip and samples.
   Four scenes of always the same steps, then a page with the numbers. Nothing is read from buttons or switches. -DPART=n repeats one scene, -DTIME shows how full the board is */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32; typedef long s32;
extern const u8 assets[];
#include "build/assets.h"
#define VERSION "1"
#define RIGHT 0xB52FB45AUL
#ifndef PART
#define PART -1
#endif
#define SLOT 630
#define SETUP 28
#define STEPS 600
#define S1 ((volatile u16*)0x900000)
#define S2 ((volatile u16*)0x904000)
#define S3 ((volatile u16*)0x908000)
#define S2B ((volatile u16*)0x910000)
#define COLOURS ((volatile u16*)0x90C000)
#define SOUND (*(volatile u16*)0x800180)
volatile u16 tick,ready; struct { u16 obj,s1,s2,s3,other,pal,x1,y1,x2,y2,x3,y3,star[4],row,ctrl,layers; } regs;
static u16 *op,*oend,back; static u16* row; static u32 seed,check; static u16 step,part,idle,idlemin; static u32 idlesum;
/* what fits the processor's own division: the result is under 65536 */
static inline u16 dv(u32 a,u16 b) { __asm__("divu.w %1,%0":"+d"(a):"dm"(b):"cc"); return a; }
static u16 rnd(void) { seed=seed*69069UL+1; return seed>>16; }
static u16 below(u16 n) { return (u32)rnd()*n>>16; }
static s16 sine(u16 a) { return SINE[a&255]; }
/* a+b+c... of things that move, so that two runs can be compared */
static inline void mix(u16 v) { check=(check<<5|check>>27)^v; }
/* ---- things in front: the first in the list is on top */
static inline void put(s16 x,s16 y,u16 code,u16 attr) { if (op<oend) { *op++=(x+64)&511; *op++=(y+16)&511; *op++=code; *op++=attr; } }
static inline void thing(s16 x,s16 y,const u16* t,u16 colour) { s16 w=((t[1]>>8&15)+1)<<4,h=((t[1]>>12)+1)<<4; if (x>=384||y>=224||x+w<=0||y+h<=0) return; put(x,y,t[0],t[1]|colour); }
static void begin(void) { back^=1; op=(u16*)(back?0x90E800:0x90E000); oend=op+1024; row=(u16*)(back?0x90F800:0x90F000)+16; }
static void finish(void) { if (op<oend) op[3]=0xFF00; regs.obj=back?0x90E8:0x90E0; regs.other=back?0x90F8:0x90F0; u16 t=tick,n=0; ready=1; while (ready) n++; (void)t; idlesum+=n; if (n<idlemin) idlemin=n; }
/* ---- layers */
static void fill(volatile u16* m,u16 code,u16 attr) { for (u16 i=0;i<4096;i++) { *m++=code; *m++=attr; } }
#define AT1(x,y) (S1+((((y)&31)+(((x)&63)<<5)+(((y)&32)<<6))<<1))
static void map2(volatile u16* m,const u16* t,u16 w,u16 h,u16 x0,u16 y0,u16 add) { for (u16 y=y0;y<y0+h;y++) for (u16 x=x0;x<x0+w;x++) { volatile u16* p=m+(((y&15)+((x&63)<<4)+((y&0x30)<<6))<<1); p[0]=*t++; p[1]=*t+++add; } }
static void map3(const u16* t,u16 w,u16 h,u16 y0) { for (u16 y=0;y<h;y++,t+=w*2) for (u16 x=0;x<64;x++) { volatile u16* p=S3+((((y+y0)&7)+(x<<3)+(((y+y0)&0x38)<<6))<<1); const u16* q=t+(x%w)*2; p[0]=q[0]; p[1]=q[1]; } }
static void map1(const u16* t,u16 w,u16 h,u16 y0,u16 rows,u16 attr) { for (u16 y=0;y<rows;y++) for (u16 x=0;x<64;x++) { volatile u16* p=AT1(x,y+y0); p[0]=t[(y%h)*w+x%w]; p[1]=attr; } }
/* ---- light: a quarter of all colours each step, k is how much darker (0 to 11) */
static const u16* cols; static void light(u16 quarter,u16 k) { const u16* s=(const u16*)PALETTE+quarter*512; volatile u16* d=COLOURS+quarter*512; if (!k) { const u32* f=(const u32*)s; volatile u32* t=(volatile u32*)d; for (u16 i=0;i<32;i++) { t[0]=f[0]; t[1]=f[1]; t[2]=f[2]; t[3]=f[3]; t[4]=f[4]; t[5]=f[5]; t[6]=f[6]; t[7]=f[7]; t+=8; f+=8; } return; } k<<=12; u16 least=k+0x3000; for (u16 i=0;i<128;i++) {
#define ONE { u16 v=*s++; if (v>=least) v-=k; else if (v) v=v&0xFFF|0x3000; *d++=v; }
	ONE ONE ONE ONE }  }
static void allcolours(void) { const u16* s=(const u16*)PALETTE; volatile u16* d=COLOURS; for (u16 i=0;i<2048;i++) *d++=*s++; }
/* ---- text: 48 letters in a line, lines 16 points apart */
static void text(u16 x,u16 y,const char* s,u16 c) { while (*s) { volatile u16* p=AT1(x+8,y+2); p[0]=*s++; p[1]=c; x++; } }
static void large(u16 x,u16 y,const char* s,u16 c) { while (*s) { u16 k=0x80+(*s++-32)*4; for (u16 i=0;i<4;i++) { volatile u16* p=AT1(x+8+(i&1),y+2+(i>>1)); p[0]=k+i; p[1]=c; } x+=2; } }
static char* number(char* e,u32 v) { *e=0; do { u32 q=0; u16 r=0; for (s16 b=31;b>=0;b--) { r=r<<1|(v>>b&1); q<<=1; if (r>=10) r-=10,q|=1; } *--e='0'+r; v=q; } while (v); return e; }
static void hex(char* s,u32 v) { for (s16 i=7;i>=0;i--) { s[i]="0123456789ABCDEF"[v&15]; v>>=4; } s[8]=0; }
static void show(u16 layers,u16 ctrl) { regs.s1=0x9000; regs.s2=0x9040; regs.s3=0x9080; regs.pal=0x90C0; regs.row=0; regs.ctrl=ctrl; regs.layers=layers; }
#define ORDER(a,b,c,d) ((a)<<6|(b)<<8|(c)<<10|(d)<<12) /* from behind to the front; 0 are the things */
static void page(void) { begin(); fill(S1,32,0); fill(S2,0x2FFF,0); fill(S3,0xFFD,31); allcolours(); regs.x1=regs.y1=regs.x3=regs.y3=0; show(ORDER(3,2,0,1)|2|8,0x0E); }
/* ---- what moves */
#define MANY 200
typedef struct { s16 x,y,z,vx,vy,vz; u16 kind,t; } Thing; static Thing a[MANY]; static u16 na; static s16 camx,flash; static u16 pos,speed; static s16 lines[112]; static u16 next[MANY],bucket[64];
static void hud(void) { thing(8,204,NAME_[part],21); u16 k=dv((u32)step*80,STEPS); for (u16 i=0;i<5;i++) { u16 v=k>16?16:k; k-=v; thing(296+i*16,204,BAR_[v],21); } }
static s16 rec[256];
/* FLIGHT: over the land, others come nearer and turn, the evening comes */
static void f_new(Thing* p,s16 z) { p->x=below(1400)-700; p->y=below(560)-420; p->z=z; p->vx=(s16)below(9)-4; p->vy=(s16)below(5)-2; p->vz=-(s16)(2+below(5)); p->kind=below(4); p->t=rnd(); }
static void flight_in(void) { fill(S2,0x2FFF,0); for (u16 f=0;f<16;f++) for (u16 k=0;k<2;k++) map2(f<9?S2:S2B,(const u16*)LAND+f*7*64,32,7,k*32,(f<9?f:f-9)*7,0); fill(S3,0xFFE,0); map3((const u16*)SKY,32,5,0); map1((const u16*)HAZE_M,64,8,0,64,8); na=68; for (u16 i=0;i<na;i++) f_new(&a[i],64+below(900)); show(ORDER(2,3,1,0)|2|4|8,0x0F); }
static void flight(void) { u16 f=(step>>1)&15; s16 roll=sine(step)*3>>5,sway=sine(step+(step>>1))>>2; regs.s2=f<9?0x9040:0x9100; regs.y2=(f<9?f:f-9)*112-128; regs.x2=64+sway; s32 r=0; for (u16 i=0;i<112;i++) { lines[i]=r>>6; r+=roll; row[112+i]=lines[i]; } regs.x3=step+sway; regs.y3=160-130+(sine(step*2)>>7); regs.x1=step*5; regs.y1=(sine(step)>>4)+step;
	for (u16 i=0;i<64;i++) bucket[i]=0xFFFF;
	for (u16 i=0;i<na;i++) { Thing* p=&a[i]; p->t++; p->z+=p->vz; p->x+=p->vx; p->y+=p->vy; if (!(p->t&31)) { p->vx=-p->vx; if (p->t&32) p->vy=-p->vy; } if (p->z<40||p->x<-900||p->x>900) f_new(p,960);
		for (u16 j=i+1;j<na;j+=7) { Thing* q=&a[j]; s16 dx=p->x-q->x,dz=p->z-q->z; if (dx<24&&dx>-24&&dz<16&&dz>-16) { s16 v=p->vx; p->vx=q->vx; q->vx=v; } }
		mix(p->x); mix(p->z); u16 b=p->z>>4; next[i]=bucket[b]; bucket[b]=i; }
	for (u16 b=0;b<64;b++) for (u16 i=bucket[b];i!=0xFFFF;i=next[i]) { Thing* p=&a[i]; s16 q=rec[p->z>>2],sx=p->x-sway; s16 x=192+((s32)sx*q>>10)+(roll>4?p->y>>6:roll<-4?-(p->y>>6):0),y=100+((s32)p->y*q>>10); static const u8 K[64]={7,7,7,7,6,6,6,5,5,5,5,4,4,4,4,4,3,3,3,3,3,3,3,3,3,2,2,2,2,2,2,2,2,2,2,2,2,2,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0}; u16 k=K[b]; static const u8 N[8]={8,12,16,24,32,48,64,80}; u16 s=p->vx>1?0:p->vx<-1?16:8; thing(x-(N[k]>>1),y-(N[k]>>1),SHIP_[s+k],p->kind); if (k>3&&(p->t&15)<6) thing(x-8,y+(N[k]>>2)+(p->t&15)*2,SHOT_[k>5?3:1],19); }
	light(step&3,dv(step*9UL,STEPS)); }
/* RACE: the road is a picture, each line is moved by itself and takes its light or dark half */
static u8 big[180]; static s16 bends[128]; static inline s16 bend(u16 z) { return bends[z>>6&127]; }
static s16 zline[112],zstep[112];
static void r_new(Thing* p,u16 z,u16 car) { p->z=z; p->kind=car?4+below(4):8+below(2); p->x=car?((s16)below(3)-1)*70:(rnd()&1?1:-1)*(170+below(420)); p->vz=car?-(s16)(6+below(12)):0; p->t=rnd(); p->vx=0; p->y=0; }
static void race_in(void) { fill(S2,0x2FFF,0); for (u16 f=0;f<8;f++) for (u16 k=0;k<2;k++) map2(S2,(const u16*)ROAD+f*7*64,32,7,k*32,f*7,0); fill(S3,0xFFE,0); map3((const u16*)SKY,32,5,0); map1((const u16*)HAZE_M,64,8,0,64,8); for (u16 i=0;i<128;i++) bends[i]=(sine(i*2)*3+sine(i*4+90)*2)>>5; for (u16 i=0,k=0;i<180;i++) { static const u8 N[10]={8,12,16,24,32,40,48,64,80,96}; while (k<9&&N[k+1]<=(i*3>>2)+3) k++; big[i]=k; } pos=0; speed=10; na=66; for (u16 i=0;i<na;i++) r_new(&a[i],80+below(1900),i<20); for (u16 y=0;y<112;y++) zline[y]=dv(11000,y+5); for (u16 y=0;y<111;y++) zstep[y]=zline[y]-zline[y+1]; zstep[111]=0; show(ORDER(2,3,0,1)|4|8,0x0F); }
static void race(void) { if (speed<30) speed+=!(step&15); pos+=speed; s16 me=sine(step*2)>>3; s32 dx=0,x=0,mm=(s32)me*(s16)116; for (s16 y=111;y>=0;y--) { u16 z=zline[y]; s16 v=(s16)(x>>8)+(mm>>7); mm-=me; lines[y]=v; row[112+y]=-v; dx+=(s32)bend(z+pos)*zstep[y]>>5; x+=dx; } regs.x2=0; regs.y2=((pos>>4)&7)*112-128; regs.x3=(pos>>5)+(bend(pos)>>1); regs.y3=32;
	for (u16 i=0;i<64;i++) bucket[i]=0xFFFF;
	for (u16 i=0;i<na;i++) { Thing* p=&a[i]; p->z-=(s16)speed+p->vz; if (p->z<70||p->z>2100) r_new(p,1990-below(60),i<20); if (i<20) { p->t++; if (!(p->t&63)) p->vx=(s16)below(3)-1; p->x+=p->vx; if (p->x>100||p->x<-100) p->vx=-p->vx; if ((i^step)&1) { s16 X=p->x,Z=p->z; for (Thing* q=a;q<a+20;q++) { s16 dz=q->z-Z; if (dz<=0||dz>=60) continue; s16 ex=q->x-X; if (ex<40&&ex>-40) p->x+=ex>0?-2:2; } } } mix(p->x); mix(p->z); u16 b=p->z>>5; next[i]=bucket[b]; bucket[b]=i; }
	thing(192-40+(sine(step*3)>>5),126,CAR_[8],4);
	for (u16 b=0;b<64;b++) for (u16 i=bucket[b];i!=0xFFFF;i=next[i]) { Thing* p=&a[i]; s16 y=dv(11000,p->z)-5; if (y<0) y=0; if (y>111) y=111; s16 h=y+5; s16 x=192-lines[y]+((s32)p->x*h>>7); static const u8 N[10]={8,12,16,24,32,40,48,64,80,96}; u16 k=big[p->kind>=8?h+(h>>1):h]; thing(x-(N[k]>>1),112+y-(N[k]+15&~15)+2,p->kind>=8?TREE_[k]:CAR_[k],p->kind); }
	{ u16 q=step&3; if (q<2) light(q+2,(sine(step)+256)>>7); else light(q-2,0); } }
/* CROWD: they run, jump on the ground and seven platforms and push each other */
static const s16 PLAT[8][3]={{60,210,150},{300,410,110},{500,680,150},{760,900,120},{930,1040,64},{150,260,70},{600,720,72},{-9999,9999,204}};
static void crowd_in(void) { fill(S2,0x2FFF,0); map2(S2,(const u16*)GROUND,64,16,0,0,0); map3((const u16*)SPACE,16,8,0); map1((const u16*)HAZE_M,64,8,0,64,10); na=60; for (u16 i=0;i<na;i++) { Thing* p=&a[i]; p->x=below(1024); p->y=below(150); p->vx=(rnd()&1?1:-1)*(s16)(1+below(3)); p->vy=0; p->vz=i<4?2:i<18?1:0; p->kind=i>=46?16:10+i%6; p->t=rnd(); } show(ORDER(3,1,2,0)|2|4|8,0x0F); }
static void crowd(void) { camx+=2; regs.x2=camx; regs.y2=16; regs.x3=camx>>2; regs.y3=(sine(step)>>4)&0xFFF; regs.x1=camx+step; regs.y1=step>>1; for (u16 i=0;i<224;i++) row[i]=i<196?0:0;
	static const u8 W[3]={48,64,96};
	for (u16 i=0;i<na;i++) { Thing* p=&a[i]; u16 w=W[p->vz]; p->t++; if (p->kind==16) { p->y=60+(i&7)*14+(sine(p->t*3)>>4); if (!(p->t&3)) p->x=(p->x+1)&1023; mix(p->y); continue; }
		s16 old=p->y; p->vy+=1; if (p->vy>9) p->vy=9; p->y+=p->vy; p->x=(p->x+p->vx)&1023; for (u16 k=0;k<8;k++) { s16 f=PLAT[k][2]+4; if (p->vy>=0&&old<=f&&p->y>f&&(k==7||(p->x>PLAT[k][0]&&p->x<PLAT[k][1]))) { p->y=f; p->vy=0; if (below(24)==0) p->vy=-(s16)(11+below(5)); if (below(90)==0) p->vx=-p->vx; } }
		s16 X=p->x; for (Thing* q=p+1+((i+step)&1);q<a+46;q+=2) { s16 dx=q->x-X; if (dx>30||dx<-30) continue; s16 dy=q->y-p->y; if (dy>30||dy<-30) continue; if (dx>0) { p->x--; q->x++; if (p->vx>0&&q->vx<0) p->vx=-p->vx,q->vx=-q->vx; } else { p->x++; q->x--; } }
		mix(p->x); mix(p->y); (void)w; }
	for (u16 r=0;r<3;r++) for (u16 i=0;i<na;i++) { Thing* p=&a[i]; if (p->vz!=(s16)(2-r)) continue; s16 x=((p->x-camx+200)&1023)-200; if (p->kind==16) { thing(x-12,p->y,CRYS_[p->t>>3&3],16); continue; } u16 w=W[p->vz]; thing(x-(w>>1),p->y-w,CRIT_[((p->vy?1:p->t>>2)&3)*3+p->vz],p->kind|(p->vx<0?0x20:0)); }
	light(step&3,step<60?(60-step)>>3:step>540?(step-540)>>4:0); }
/* BATTLE: a machine that fills the middle, its shots in spirals, small machines, rain */
static u16 bx,by,hurt; static u16 seat; static void shot(s16 x,s16 y,u16 ang,u16 v,u16 k) { for (u16 n=20;n<na;n++) { u16 i=seat; if (++seat>=na) seat=20; if (a[i].kind) continue; Thing* p=&a[i]; p->x=x<<5; p->y=y<<5; p->vx=(s32)sine(ang+64)*(s16)v>>5; p->vy=(s32)sine(ang)*(s16)v>>5; p->kind=k; p->t=0; return; } }
static void battle_in(void) { fill(S2,0x2FFF,0); map2(S2,(const u16*)BOSS,16,14,0,0,0); map2(S2,(const u16*)BOSS,16,14,32,0,1); map3((const u16*)CITY,16,8,0); map1((const u16*)RAIN_M,64,32,0,64,9); na=180; seat=20; for (u16 i=0;i<na;i++) a[i].kind=0; for (u16 i=0;i<8;i++) { Thing* p=&a[i]; p->x=below(400); p->y=60+below(120); p->vx=(rnd()&1)?2:-2; p->vy=1; p->kind=17+(i&1); p->t=rnd(); p->vz=0; } hurt=0; show(ORDER(3,2,1,0)|2|4|8,0x0F); }
static void battle(void) { s16 X=64+(sine(step)>>2),Y=4+(sine(step*2)>>5); regs.x3=(step>>1)+64; regs.y3=16; regs.x1=step*3; regs.y1=-(s16)(step*9); regs.y2=(-Y)&1023; s16 base=(-X&1023)+((hurt&2)?512:0); regs.x2=base; for (u16 i=0;i<224;i++) row[i]=hurt?sine((i<<3)+step*24)*(s16)hurt>>9:sine(i+step*4)>>7; if (hurt) hurt--;
	if (!(step%3)) { u16 g=step*5; for (u16 k=0;k<4;k++) shot(X+128,Y+116,g+k*64,38,1); if (step&32) shot(X+20,Y+178,step*9,60,2); else shot(X+236,Y+178,-step*9,60,2); } if (step%90==40) for (u16 k=0;k<24;k++) shot(X+128,Y+40,k*11,46,3);
	s16 mx=192+(sine(step*3+64)*5>>4),my=188+(sine(step*5)>>5); if (!(step&3)) { shot(mx-14,my-20,192,220,4); shot(mx+14,my-20,192,220,4); }
	thing(mx-24,my-24,SHIP_[8+5],1); u16 n=0;
	for (u16 i=20;i<na;i++) { Thing* p=&a[i]; u16 k=p->kind; if (!k) continue; p->t++; p->x+=p->vx; p->y+=p->vy; s16 x=p->x>>5,y=p->y>>5; if (k>=5) { if (p->t>=24) p->kind=0; else thing(x-24,y-24,BOOM_[p->t>>2],k==5?19:20); continue; } if (x<-10||x>394||y<-10||y>234) { p->kind=0; continue; }
		if (k==4) { if (x>X+50&&x<X+206&&y<Y+130) { p->kind=5; p->t=0; p->vx=p->vy=0; if (!hurt) hurt=12; } else for (u16 j=0;j<8;j++) { s16 dx=x-a[j].x,dy=y-a[j].y; if (dx<26&&dx>-26&&dy<4&&dy>-56) { p->kind=6; p->t=0; p->vx=p->vy=0; a[j].vz=10; a[j].y-=3; } } } else { s16 dx=x-mx,dy=y-my; if (dx<12&&dx>-12&&dy<12&&dy>-12) { p->kind=6; p->t=0; p->vx=p->vy=0; } }
		mix(p->x); mix(p->y); static const u8 C[5]={0,19,20,22,16}; thing(x-8,y-8,SHOT_[k==4?1:(k+(p->t>>2&1))&3],C[k]); n++; }
	for (u16 i=0;i<8;i++) { Thing* p=&a[i]; p->t++; p->x+=p->vx; if (p->x<20||p->x>364) p->vx=-p->vx; if (!(p->t&1)) p->y+=p->vy; if (p->y<70||p->y>200) p->vy=-p->vy; u16 c=p->vz?23:p->kind; if (p->vz) p->vz--; thing(p->x-32,p->y-64,ROBO_[1],c); mix(p->x); mix(p->y); if ((p->t&63)==i*8) shot(p->x,p->y-20,64+(sine(p->t)>>3),50,1); }
	mix(n); if (step%90>=40&&step%90<52) { u16 k=52-step%90; light(step&3,k); } else light(step&3,0); }
static void (*const IN[4])(void)={flight_in,race_in,crowd_in,battle_in}; static void (*const DO[4])(void)={flight,race,crowd,battle}; static const char* const NAMES[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static u16 fps10[4],low[4],load[4],most[4];
static void waitfor(u16 t) { while ((s16)(tick-t)<0); }
static void scene(u16 p) { u16 t0=tick,sec,pics=0,secp=0; part=p; seed=0x2463534UL+p*77; step=0; camx=0; begin(); regs.layers=0; finish(); SOUND=0x10|p; allcolours(); IN[p](); u16 lay=regs.layers; regs.layers=lay; waitfor(t0+SETUP); u16 t1=tick; sec=t1; low[p]=999; idlemin=0xFFFF; idlesum=0;
	for (;step<STEPS||PART>=0;) { begin(); hud(); DO[p](); finish(); step++; pics++; secp++; if ((u16)(tick-sec)>=60) { if (secp<low[p]) low[p]=secp; sec+=60; secp=0; } if (PART>=0&&step==STEPS) step=0; }
	u16 dt=tick-t1; fps10[p]=dv((u32)pics*600,dt); load[p]=dv(idlesum,STEPS); most[p]=idlemin; waitfor(t0+SLOT); }
int main(void) { for (u16 i=0;i<256;i++) rec[i]=i<10?4608:dv(46080UL,i); /* 180*1024/(4 z): how large things are */ __asm__ volatile("move.w #0x2000,%sr"); SOUND=0; page(); finish();
	if (PART<0) { large(12,3,"ARCADE",1); large(10,6,"BENCHMARK",1); text(4,10,"FOUR SCENES, ABOUT 10 SECONDS EACH.",0); text(4,12,"IT PLAYS BY ITSELF, NOTHING TO PRESS.",0); text(4,15,"TAKE THE TIME WITH A WATCH FROM THE",2); text(4,17,"FIRST SCENE TO THE RESULTS.",2); text(4,21,"VERSION " VERSION,3); text(4,23,"MADE FOR CPS-1 BOARDS, 12 MHZ",3); u16 t=tick; waitfor(t+2); u16 full=0; waitfor(tick+1); begin(); finish(); begin(); finish(); full=idlemin; (void)full; waitfor(t+240); }
	u16 first=tick; if (PART>=0) for (;;) scene(PART); for (u16 p=0;p<4;p++) scene(p);
	u16 took=tick-first; SOUND=0x20; begin(); regs.layers=0; finish(); page(); finish(); char b[12]; large(17,1,"RESULTS",1); text(4,5,"SCENE        GAME FPS    LOWEST",3);
#ifdef TIME
	text(38,5,"IDLE",3);
#endif
	for (u16 p=0;p<4;p++) { u16 y=7+p*2; text(4,y,NAMES[p],0); char* e=number(b+11,fps10[p]); u16 n=b+11-e; char c[8]; u16 i=0; for (;i<n-1;i++) c[i]=e[i]; c[i++]='.'; c[i++]=e[n-1]; c[i]=0; text(25-i,y,c,1); e=number(b+11,low[p]); text(35-(b+11-e),y,e,0);
#ifdef TIME
	text(36,y,number(b+11,load[p]),2); text(42,y,number(b+11,most[p]),2);
#endif
	}
	text(4,16,"FULL SPEED SHOWS 60 60 60 60",2); { u16 s=dv((u32)took*10,60); char* e=number(b+11,s); u16 n=b+11-e; char c[8]; u16 i=0; for (;i<n-1;i++) c[i]=e[i]; c[i++]='.'; c[i++]=e[n-1]; c[i]=0; text(4,18,"FIRST SCENE TO HERE       SECONDS IF FAST",2); text(24,18,c,0); }
	text(4,21,"SAME RUN CHECK",3); hex(b,check); text(20,21,b,0); if (check==RIGHT) text(30,21,"AS IT SHOULD BE",4); text(4,24,"VERSION " VERSION,3); text(4,26,"FINISHED. THIS PAGE STAYS.",3); for (;;) { begin(); finish(); } }
