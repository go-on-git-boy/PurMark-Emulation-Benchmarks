/* GBA Benchmark: four scenes that always play the same, for the Game Boy Advance. It uses the hardware only: no library, and of the console's own program only the pause until the next picture.
   Every scene is a fixed number of steps, 60 a second in the first three, 20 in BATTLE; each step is one picture. */
#ifndef PART
#define PART -1
#endif
#define VERSION 3
#include "game.h"
#include "assets.h"
static const u32 EXPECT=0xD1B6EF64;
static const u16 STEPS_[2][4]={{600,600,600,300},{600,600,600,200}}; static const u8 TICKS[2][4]={{1,1,1,2},{1,1,1,3}};
#define STEPS STEPS_[lev]
#define SLOT 630
#define SETUP 28
#define TILES(n) (VRAM+(n)*0x4000)
#define MAP(n) (VRAM+(n)*0x800)
#define LIVE 0x06010000 /* pictures calculated anew in every step: numbers 0 to 511, two of each, one shown while the other is made */
#define OBJ 0x06014000 /* drawings of the things: number 512 and up */
#define PAL 0x05000000
void* memset(void* d,int c,u32 n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,u32 n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }
static void copy(u32 to,const void* from,u32 n) { R32(0xD4)=(u32)from; R32(0xD8)=to; R32(0xDC)=0x84000000|n>>2; }
#define SEND(to,what) copy(to,what,sizeof what)
static void wipe(u32 to,u32 n) { static volatile u32 nil; nil=0; R32(0xD4)=(u32)&nil; R32(0xD8)=to; R32(0xDC)=0x85000000|n>>2; }
static void frame(void) { __asm__ volatile("mov r0,#1\nmov r1,#1\nswi 0x50000":::"r0","r1","r2","r3","memory","cc"); }
static void until(u32 t) { while ((s32)(tick-t)<0) frame(); }
static u32 rs; static __attribute__((always_inline)) inline u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>16&0x7FFF; }
#define sn(a) ((int)sine[(a)&255])
#define cs(a) ((int)sine[(a)+64&255])

/* ---- the 128 things in front, and 32 matrices for them */
static EW u16 oam[512]; static int no,nm; static u8 mat[129]; static int step,sc;
IW static __attribute__((noinline)) void things(void) { no=nm=0; for (int i=0;i<129;++i) mat[i]=255; }
IW static __attribute__((noinline)) int obj(int x,int y,int shape,int size,int tile,int pal,int more0,int more1) { if (no>=128||x>=240||x<=-128||y>=160||y<=-128) return -1; u16* o=oam+no*4; o[0]=(y&255)|shape<<14|more0; o[1]=(x&511)|size<<14|more1; o[2]=tile|pal<<12; return no++; }
IW static __attribute__((noinline)) void hide(void) { for (int i=no;i<128;++i) oam[i*4]=0x200; }
IW static __attribute__((noinline)) void matrix(int n,int a,int b,int c,int d) { u16* o=oam+n*16+3; o[0]=a; o[4]=b; o[8]=c; o[12]=d; }
/* a thing from a sheet of four sizes (64 32 16 8), scaled to h points, standing at x,y */
IW static __attribute__((noinline)) void thing(int sheet,int x,int y,int h,int pal,int more0) { if (h<2) return; if (h>128) h=128; int k=h>32?0:h>16?1:h>8?2:3; static const u8 at[4]={0,64,80,84}; int box=64>>k,m=mat[h]; if (m==255) { if (nm<32) { m=nm++; matrix(m,smaller[h],0,0,smaller[h]); } else { for (int q=h;q>1;--q) if (mat[q]!=255) { m=mat[q]; break; } if (m==255) return; } mat[h]=m; } if (h>box) box*=2,more0|=0x200; obj(x-(box>>1),y-(h>>1)-(box>>1),0,3-k,sheet+at[k],pal,0x100|more0,m<<9); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
#define HUD 1000 /* the name of the scene and the bar */
static void hud_in(void) { copy(OBJ+(HUD-512)*32,names+sc*128,512); }
IW static __attribute__((noinline)) void hud(void) { obj(8,138,1,2,HUD,0,0,0); obj(40,138,1,2,HUD+8,0,0,0); obj(168,141,1,1,HUD+16,0,0,0); obj(200,141,1,1,HUD+20,0,0,0); int n=1+step*62/STEPS[sc]; for (int t=0;t<8;++t) for (int y=0;y<8;++y) { u32 v=0; if (y==0||y==7) v=0x22222222; else for (int x=7;x>=0;--x) { int X=t*8+x; v=v<<4|(X==0||X==63?2:X<=n?3:6); } static EW u32 b2[64]; b2[t*8+y]=v; if (t==7&&y==7) for (int i=0;i<64;++i) ((volatile u32*)(OBJ+(HUD+16-512)*32))[i]=b2[i]; /* the copier is busy with the lines */ } }

/* ---- what all scenes share */
typedef struct { s32 x,y; s16 vx,vy; u8 kind,timer,hit,on; } Act; static Act act[128]; static int nact; static s32 px,pz; static int heading,flip;
static u32 disp; /* what the scene shows; until all is loaded nothing, which is black */
static EW Line lines[2][161]; static EW u32 road[2][161]; static EW u16 beam[2][161][2]; static EW u16 glow[161];
static void stop(void) { R16(0xBA)=0; R16(0xDE)=0; }
/* one value or more for every line: the first line by hand, the others by the copier while the beam goes back */
static void perline0(const void* t,u32 to,int words) { R16(0xBA)=0; const u32* p=t; for (int i=0;i<words;++i) ((volatile u32*)to)[i]=p[i]; R32(0xB0)=(u32)(p+words); R32(0xB4)=to; R32(0xB8)=0xA6600000|words; }
static void perline3(const u16* t,u32 to) { R16(0xDE)=0; *(volatile u16*)to=t[0]; R32(0xD4)=(u32)(t+1); R32(0xD8)=to; R32(0xDC)=0xA2600001; }
static void sky(int high) { SEND(TILES(2),sky_t); SEND(MAP(28),sky_m); R16(0x0A)=0x5C0B; R16(0x16)=high; }

/* flakes that fly by since version 2: places in space, turned and scaled like the land */
OVB0 static s16 snow[92][3]; OV0 static __attribute__((noinline)) void flakes(int n) { int c=fine[(heading&1023)+256]>>7,s=fine[heading&1023]>>7; for (int i=0;i<n;++i) { int x=(s16)(snow[i][0]-(px>>1)),z=(s16)(snow[i][2]-(pz>>1)); x=(x&4095)-2048; z=(z&4095)-2048; snow[i][1]=snow[i][1]+9&2047; int d=(x*s-z*c)>>7,l=(x*c+z*s)>>7; if (d<90) continue; int k=inverse[d]>>4,X=120+(l*k>>9),Y=64+((snow[i][1]-900)*k>>10); if (X<0||X>239||Y<0||Y>150) continue; int big=d<500; obj(X,Y,0,big,512+(big?108:112),6,0x400,0); } }

/* two planets, new in version 3: every point looked up on a turning ball and lit; 60 tiles of 64 hold a part of the ball */
OVB0 static u16 ball[60*64]; OVB0 static u8 lands[8192]; /* column after column, 128 by 64; planet 1 in the lower half of a number, 2 in the upper */
OV0 static __attribute__((noinline)) void planet(u32* to,u32 rot,int second) { const u16* t=ball; const u8* l=lands; u32 r=rot<<25; second*=4;
	for (int k=0;k<64;++k) { if (ball_on[k>>5]>>(k&31)&1) { for (int i=16;i;--i) { u32 w=0;
#define ONE(s) { u32 q=*t++; if (q!=0xFFFF) { u32 c=l[((q<<19)+r)>>19]>>second&15; w|=(128+(q>>13)*16+c)<<s; } }
		ONE(0) ONE(8) ONE(16) ONE(24) *to++=w; } } else to+=16; } }
/* FLIGHT: over a turning land, things that all turn */
static void flight_in(void) { copy((u32)ball,ball_,sizeof ball); copy((u32)lands,lands_,sizeof lands); wipe(LIVE,0x4000); SEND(TILES(0),land_t); u8 m[256] __attribute__((aligned(4))); for (int i=0;i<256;++i) m[i]=i; copy(MAP(24),m,256); if (lev) SEND(TILES(1),cloud_t); else sky(16);
	R16(0x0C)=0xB803&~0x2000|0x2000; R16(0x0E)=0xB807; disp=(lev?2:1)|0x40|0x1000|0x2000|(lev?0x0C00:0x0600); SEND(PAL,pal_flight); SEND(PAL+512,obj_flight); SEND(OBJ,ship_s); copy(OBJ+80*32,ufo_s,512); copy(OBJ+108*32,(u8*)spark_s+80*32,160); for (int i=0;i<92;++i) for (int k=0;k<3;++k) snow[i][k]=rnd()&(k==1?2047:4095); R16(0x40)=240; R16(0x44)=64; R16(0x48)=lev?0x38:0x32; R16(0x4A)=0x34; R16(0x50)=lev?0x8C:0x86; R16(0x52)=0x0C08;
	for (int i=0;i<160;++i) { int d=i<64?64-i:i-64; glow[i]=d<40?(40-d)*14/40:0; } px=pz=64<<8; heading=0; nact=BY(20,31); for (int i=0;i<nact;++i) { Act* a=&act[i]; a->x=(rnd()%240)<<4; a->y=(20+rnd()%110)<<4; a->vx=(int)(rnd()%25)-12; a->vy=(int)(rnd()%17)-8; if (!a->vx) a->vx=5; a->kind=rnd(); a->timer=rnd(); a->hit=0; } }
OV0 static __attribute__((noinline)) void bounce(Act* a,int wide,int near,int every) { int i=a-act; for (int k=i+1;k<nact;k+=every) { Act* b=&act[k]; int d=a->x-b->x; if (d>near||d<-near) continue; d=a->y-b->y; if (d>near||d<-near) continue; if (a->hit||b->hit) continue; int t=a->vx; a->vx=b->vx; b->vx=t; t=a->vy; a->vy=b->vy; b->vy=t; a->hit=b->hit=24; if (!(rnd()&3)) noise_=1+(k&3); } }
OV0 static __attribute__((noinline)) void flight(void) { if (step&1) heading+=1+(sn(step>>1)>64); int a4=heading&1023; px+=fine[a4]>>7; pz-=fine[a4+256]>>7; for (int i=0;i<nact;++i) { Act* a=&act[i]; ++a->timer; a->x+=a->vx+(sn(a->timer)>>4); a->y+=a->vy; if (a->x<0) a->vx=8+(rnd()&7); if (a->x>240<<4) a->vx=-8-(int)(rnd()&7); if (a->y<20<<4) a->vy=4+(rnd()&3); if (a->y>130<<4) a->vy=-4-(int)(rnd()&3); if (a->hit) a->hit--; bounce(a,0,16<<4,1); } }
IW static __attribute__((noinline)) void turned(int m,int angle,int size) { int s=fine[angle*4&1023]*size>>14,c=fine[(angle*4&1023)+256]*size>>14; matrix(m,c,s,-s,c); }
OV0 static __attribute__((noinline)) void flight_out(void) { things(); hud(); turned(0,sn(step)>>2,230+(sn(step+64)>>2)); obj(120-64+(sn(step*3>>1)>>2),84+(sn(step)>>4),0,3,512,1,0x300,0); /* the planets: made in every step, behind the others by their priority, but early in the list, so that the console never leaves them out */ for (int i=0;i<2;++i) { planet((u32*)(LIVE+(i*2+flip)*4096),i?-step>>1:step,i); turned(29+i,sn(step+i*90)>>2,i?380+(sn(step>>1)>>1):264); obj(i?160+(sn(step>>1)>>1):40-(sn(step>>1)>>2),i?4+(sn(step)>>4):6,0,3,(i*2+flip)*128|0x400,0,0x2100,29+i<<9); }
	/* its shadow */ turned(31,sn(step)>>3,300); obj(120-32+(sn(step*3>>1)>>2),128,0,2,512+64,5,0x500|0x200,31<<9);
	for (int i=0;i<nact-1;++i) { Act* a=&act[i]; int k=i%28+1; turned(k,a->timer*2+i*20,300+(sn(a->timer+i*16)>>1)); int dbl=BY(i<4,i<8); obj((a->x>>4)-(dbl?32:16),(a->y>>4)-(dbl?32:16),0,2,i&1?512+80:512+64,a->hit&4?4:1+(i&3),0x100|(dbl?0x200:0),k<<9); } flakes(92); hide();
	ground(lines[flip],px,pz,fine[(heading&1023)+256],fine[heading&1023],BY(3136,4600)); }
static void flight_show(void) { stop(); copy(0x07000000,oam,1024); perline0(lines[flip],0x04000020,8); perline3(glow,0x04000054); R16(0x14)=heading*2; flip^=1; }

/* clouds, new in version 3: 256 by 64 points, two layers of noise that drift against each other, added and cut off, four points at a time; one half of the picture in each step. The layer itself moves with the first noise */
OVB1 static u32 noise[2][64][16]; OVB1 static u32 made;
OV1 static __attribute__((noinline)) void clouds(void) { static const u32 dither[4]={0x01030002,0x02000301,0x00020103,0x03010200}; u32 y=made<<5&32,t=made>>1,sb=(t&3)*8,rb=31-sb; u32* to=(u32*)(TILES(1)+(t&1)*0x2000); ++made;
	for (int n=32;n;--n,++y) { const u32 *a=noise[0][y],*b=noise[1][y-(t>>2)&63]; u32 ib=t>>2&15,pb=b[ib],d=dither[y&3],edge=0x01010101*(70-(y>40?(y-40)*2:0)); u32* o=to+(y>>3)*256+(y&7);
#define FOUR(k,v) { u32 q=a[k&15]+edge,h; ib=ib+1&15; h=b[ib]; q+=pb>>sb|h<<1<<rb; pb=h; h=q&0x80808080; h-=h>>7; q=((q&h)+d>>2)&0x0F0F0F0F; q|=q>>4; v=(q&255)|(q>>8&0xFF00); }
		for (int x=0;x<64;x+=2) { u32 v,w; FOUR(x,v) FOUR(x+1,w) *o=v|w<<16; o+=8; } } }
/* RACE: a road that bends, new in every line */
static s32 pos; static int bend,view; OVB1 static s16 off[96]; OVB1 static u16 deep[96]; static EW u8 row[1024];
#define FIRST 72 /* the first line of the road */
#define FAR_ 6000
static void race_in(void) { copy((u32)noise,noise_t,sizeof noise); made=0; wipe(TILES(1),0x4000); { static EW u16 q[32]; for (int b=0;b<2;++b) for (int y=0;y<32;++y) { for (int x=0;x<32;++x) q[x]=y<8?(b*256+y*32+x)|0x4000:0x43FF; copy(MAP(26+b)+y*64,q,64); } } R16(0x1C)=0; R16(0x1E)=0; SEND(TILES(0),road_t); SEND(MAP(24),road_m); sky(10); R16(0x08)=0x9C03|0x1800; R16(0x0C)=0x5802; disp=0x40|0x1000|0x2000|0x0E00; SEND(PAL,pal_race); SEND(PAL+512,obj_race); SEND(OBJ,car_s); SEND(OBJ+85*32,tree_s); R16(0x40)=240; R16(0x44)=FIRST; R16(0x48)=0x3A; R16(0x4A)=0x34; R16(0x50)=0x8E;
	view=BY(512,1024); for (int i=0;i<88;++i) deep[i]=FAR_/(i*4+BY(12,6)); for (int i=0;i<1024;++i) { int z=FAR_/(i<4?4:i)-BY(12,6); z>>=2; row[i]=z<0?0:z>87?87:z; } for (int i=0;i<160;++i) { int d=i<FIRST?FIRST-i:i-FIRST; glow[i]=d<36?(36-d)*13/36:0; }
	pos=0; nact=BY(44,120); for (int i=0;i<nact;++i) { Act* a=&act[i]; int cars=nact/4; if (i<cars) { a->kind=0; a->x=(int)(rnd()%80)-40; a->y=i*view/cars; a->vy=3+(rnd()&3); } else { a->kind=1; a->x=(i&1?1:-1)*(72+(int)(rnd()&127)); a->y=(i-cars)*view/(nact-cars)+(rnd()&7); a->vy=0; } a->vx=0; a->timer=rnd(); a->hit=0; } }
OV1 static __attribute__((noinline)) void race(void) { pos+=4; bend=sn(pos>>3)+(sn(pos>>2)>>1); int cars=nact/4; for (int i=0;i<cars;++i) { Act* a=&act[i]; if (step&1) a->y=a->y+a->vy&view-1; for (int k=0;k<cars;++k) if (k!=i) { Act* b=&act[k]; int d=b->y-a->y&view-1; if (d<24) { d=b->x-a->x; if (d>-26&&d<26) { a->x+=d>0?-1:1; if (!a->hit) { a->hit=60; noise_=2; } } } } if (a->x>50) a->x=50; if (a->x<-50) a->x=-50; if (a->hit) a->hit--; } }
OV1 static __attribute__((noinline)) void race_out(void) { u32* o=road[flip]; int h=0,x=0; for (int i=0;i<FIRST;++i) o[i]=0; /* from near to far the bend adds up twice */ for (int i=87;i>=0;--i) { h+=bend; if (i<48) h+=bend; if (i<20) h+=bend*2; x+=h>>12; off[i]=x; int z=deep[i]+pos; o[FIRST+i]=(256-120-x&511)|((z&32?-FIRST:96-FIRST)&255)<<16; }
	things(); hud(); thing(512,120+(sn(step*3>>1)>>2),156,58+(sn(step*7)>>6),1,0);
	/* near ones first: sorted by distance */ OVB1 static s8 next[128]; OVB1 static s8 bin[65]; for (int i=0;i<65;++i) bin[i]=-1; int sh=BY(3,4),cost=138+2*74; for (int i=0;i<nact;++i) { int z=act[i].y-pos&view-1,b=z>>sh; next[i]=bin[b]; bin[b]=i; }
	for (int b=0;b<64;++b) for (int i=bin[b];i>=0;i=next[i]) { Act* a=&act[i]; int z=a->y-pos&view-1; if (z<16) continue; int y=row[z],w=FAR_/z; /* w: how wide the road is there */ int s=a->kind?w>>1:w>>2; if (s>64) s=64; int X=120+off[y]+(a->x*w>>7); if (X+(s>>1)<0||X-(s>>1)>239) continue; /* the console can show things in one line up to a sum of 1210 */ int c=10+2*(s>64?128:s>32?64:s>16?32:s>8?16:8); if (cost+c>1190) continue; cost+=c; thing(a->kind?512+85:512,X,FIRST+y+1,s,a->kind?5+(i>>2&1):1+(i&3),0); }
	hide();
	clouds();	}
static void race_show(void) { stop(); { u32 k=(made>>1)-1; R16(0x0E)=0x1A06|(k&1)<<8; R16(0x1C)=k>>1; } copy(0x07000000,oam,1024); perline0(road[flip],0x04000018,1); perline3(glow,0x04000054); R16(0x14)=(pos>>4)+(sn((pos>>3)+192)>>1); flip^=1; }

OVB2 static u32 fire[34][65]; OVB2 static u32 seed;
/* CROWD: figures on four floors, four layers, beams of light over them */
static void crowd_in(void) { wipe(LIVE,0x4000); wipe((u32)fire,sizeof fire); seed=12345; SEND(TILES(0),ground_t); SEND(TILES(1),light_t); sky(0); { static const u8 lift=2; u16 q[64]; for (int y=0;y<32;++y) { copy((u32)q,(u8*)ground_m+(y<<6),64); copy(MAP(24)+(y<<6),q,64); for (int i=0;i<32;++i) q[i]+=0x1000; copy(MAP(25)+(((y+lift)&31)<<6),q,64); } } SEND(MAP(26),light_m);
	R16(0x1A)=0; R16(0x1E)=0; R16(0x08)=0x1A04; R16(0x0C)=0x1801; R16(0x0E)=0x1902; disp=0x40|0x1000|(lev?0x6000:0x2000)|0x0F00; SEND(PAL,pal_crowd); SEND(PAL+512,obj_crowd); SEND(OBJ,crowd_s); R16(0x44)=160; R16(0x46)=160; R16(0x48)=0x3F3F; R16(0x4A)=0x3E; R16(0x50)=0x3F41; R16(0x52)=0x1010;
	nact=BY(80,108); for (int i=0;i<nact;++i) { Act* a=&act[i]; a->x=(rnd()%256)<<4; a->y=(rnd()&127)<<4; a->vx=(int)(rnd()&31)-16; if (!a->vx) a->vx=9; a->vy=0; a->kind=i&3; a->timer=rnd(); a->hit=0; } }
OV2 static __attribute__((noinline)) void crowd(void) { static const s16 floor[4]={36<<4,72<<4,108<<4,142<<4}; for (int i=0;i<nact;++i) { Act* a=&act[i]; a->x+=a->vx; if (a->x<-24<<4) a->x=256<<4; if (a->x>256<<4) a->x=-24<<4; if (a->vy<120) a->vy+=2; a->y+=a->vy>>1; if (a->y>floor[a->kind]) { a->y=floor[a->kind]; a->vy=-(int)(36+(rnd()&31)); } if (step&1) ++a->timer; if (a->hit) a->hit--; else { int n=BY(6,34); for (int q=1;q<=n;++q) { int k=i+q*4+((step&3)<<2); while (k>=nact) k-=nact; Act* b=&act[k]; int d=b->x-a->x; if (b->hit||d>192||d<-192) continue; d=b->y-a->y; if (d>200||d<-200) continue; int t=a->vx; a->vx=b->vx; b->vx=t; a->hit=b->hit=30; if (!(k&15)) noise_=3; break; } } } }
OV2 static __attribute__((noinline)) void beam_out(int n,int mid,int turn,int wide) { u16* o=&beam[flip][0][n]; for (int i=0;i<160;++i,o+=2,mid+=turn,wide+=10) { int l=mid-wide>>5,r=mid+wide>>5; if (l<0) l=0; if (r>240) r=240; *o=l<r&&i<130?l<<8|r:0; /* not over the flames, which would hide what is behind them there */ } }
/* flames, new in version 3: 256 by 32 points, each made of the four below it, four points at a time */
OV2 static __attribute__((noinline)) void flames(u32* to) { for (int y=32;y<34;++y) { u32* f=fire[y]; for (int x=0;x<64;++x) { seed^=seed<<13; seed^=seed>>17; seed^=seed<<5; u32 m=seed&0x80808080; m-=m>>7; f[x]=m; } f[64]=f[0]; }
	for (int y=0;y<32;++y) { u32 *o=fire[y],*a=fire[y+1],*b=fire[y+2],last=a[63],cool=y&1?0x01010101:0x03030303; u32* t=to+(y>>3)*64+(y&7);
#define M7 0x7F7F7F7F
		for (int x=0;x<64;++x) { u32 m=a[x],l=m<<8|last>>24,r=m>>8|a[x+1]<<24; last=m; u32 s=(l>>1&0x3F3F3F3F)+(r>>1&0x3F3F3F3F),u=(m>>1&0x3F3F3F3F)+(b[x]>>1&0x3F3F3F3F); s=(s>>1&0x3F3F3F3F)+(u>>1&0x3F3F3F3F)+0x01010101; s=(s|0x80808080)-cool; u=s&0x80808080; u-=u>>7; o[x]=s&u; } o[64]=o[0];
		for (int s=0;s<4;++s,t+=256-64) for (int x=0;x<8;++x,t+=8) { u32 p=*o++>>3&0x0F0F0F0F,q=*o++>>3&0x0F0F0F0F; p|=p>>4; q|=q>>4; *t=(p&255)|(p>>8&0xFF00)|(q&255)<<16|(q>>8&0xFF00)<<16; } } }
OV2 static __attribute__((noinline)) void crowd_out(void) { things(); hud(); flames((u32*)(LIVE+flip*0x1000)); for (int i=0;i<4;++i) obj(i*64-8,128,1,3,flip*128+i*32,6,0x400,0); for (int i=0;i<12;++i) obj((i*43+step*2)%300-30,18+(sn(step*2+i*20)>>3)+(i&3)*12,0,1,512+80+(step+i*7>>3&3)*4,5,i&1?0x400:0,0); for (int i=0;i<nact;++i) { Act* a=&act[i]; int l=a->hit>16?1:a->timer>>1&3,f=a->vx<0?0x1000:0; if (i<nact-12) obj(a->x>>4,(a->y>>4)-15,0,1,512+64+l*4,1+(i>>2&3),0,f); else obj(a->x>>4,(a->y>>4)-31,0,2,512+l*16,1+(i>>2&3),0,f); } hide(); beam_out(0,(120+(sn(step)>>1))<<5,sn(step*3>>1)>>1,6<<5); if (lev) beam_out(1,(120-(sn(step+50)>>1))<<5,sn(step*5>>2)>>1,3<<5); else for (int i=0;i<160;++i) beam[flip][i][1]=0; }
static void crowd_show(void) { stop(); copy(0x07000000,oam,1024); perline0(beam[flip],0x04000040,1); R16(0x14)=step>>1; R16(0x18)=step; R16(0x1C)=step*5>>3; R16(0x10)=step*3>>1; R16(0x12)=step>>1; flip^=1; }

/* BATTLE: through a maze, every point of it calculated */
#define wall(x,y) maze[(y)<<4&0xF0|(x)&15]
static int yaw,turn,nr; static u32 page_;
static void battle_in(void) { wipe(VRAM,0x14000); SEND(PAL,pal_battle); SEND(PAL+512,obj_battle); SEND(OBJ,robot_s); SEND(OBJ+85*32,spark_s); copy((u32)mazemap,maze,256); if (lev) SEND((u32)walltex,walls2); else SEND((u32)walltex,walls); SEND((u32)flattex,flat); R16(0x20)=256; R16(0x22)=0; R16(0x24)=0; R16(0x26)=256; R32(0x28)=0; R32(0x2C)=0; R16(0x0C)=1; R16(0x50)=0x0440; R16(0x52)=0x0C10; page_=0x10; disp=0x1444; ray_=lev?ray2:ray;
	px=pz=0x180; yaw=0; turn=0; nr=BY(14,24); nact=nr+BY(24,48); for (int i=0;i<nact;++i) { Act* a=&act[i]; a->hit=0; a->timer=0; a->vx=a->vy=0; a->x=a->y=0; if (i<nr) { int x,y; do { x=rnd()&15; y=rnd()&15; } while (wall(x,y)||x+y<5); a->x=x<<8|128; a->y=y<<8|128; a->timer=rnd()&0xC0; } } }
static __attribute__((noinline)) int go(s32* x,s32* y,int a,int sh,int m) { int dx=cs(a)>>sh,dy=sn(a)>>sh,t=0; s32 n=*x+dx+(dx>2?m:dx<-2?-m:0); if (wall(n>>8,*y>>8)) t=1; else *x+=dx; n=*y+dy+(dy>2?m:dy<-2?-m:0); if (wall(*x>>8,n>>8)) t=1; else *y+=dy; return t; }
static __attribute__((noinline)) void battle(void) { int a=yaw>>2; if (turn) { --turn; yaw=yaw+8&1023; } else if (go(&px,&pz,a,2,376)) { a=(yaw+32&0x300)>>2; yaw=a<<2; int l=wall(px+sn(a)*3>>8,pz-cs(a)*3>>8),r=wall(px-sn(a)*3>>8,pz+cs(a)*3>>8); turn=r&&!l?96:r?64:32; }
	for (int i=0;i<nact;++i) { Act* q=&act[i]; if (i<nr) { if (go(&q->x,&q->y,q->timer,4,60)) q->timer=rnd()&0xC0; if (q->hit) { q->hit--; continue; } int d=q->x-px; if (d>700||d<-700) continue; d=q->y-pz; if (d>700||d<-700) continue; q->hit=60; noise_=4; int n=BY(12,24); for (int k=nr;k<nact&&n;++k) if (!act[k].timer) { Act* s=&act[k]; s->x=q->x; s->y=q->y; s->vx=(int)(rnd()&31)-16; s->vy=(int)(rnd()&31)-16; s->timer=30+(rnd()&31); s->kind=rnd()&63; --n; } } else if (q->timer) { q->timer--; q->x+=q->vx; q->y+=q->vy; } } }
IW static __attribute__((noinline)) void battle_out(void) { plasma(step); maze_out((u16*)(VRAM+(page_?0xA000:0)),px,pz,yaw); things(); hud(); OVB3 static u8 ord[80]; OVB3 static s16 dz[80],dl[80]; int n=0,c=fine[yaw+256]>>7,s=fine[yaw]>>7;
	for (int i=0;i<nact;++i) { Act* a=&act[i]; if (i>=nr&&!a->timer) continue; int x=a->x-px,y=a->y-pz; if (x>2000||x<-2000||y>2000||y<-2000) continue; int z=x*c+y*s>>7,l=y*c-x*s>>7,j; if (z<70||l>z||l<-z) continue; dz[i]=z; dl[i]=l; for (j=n;j&&dz[ord[j-1]]>z;--j) ord[j]=ord[j-1]; ord[j]=i; ++n; }
	/* light that floats about, new in version 3 */ for (int i=0;i<40;++i) { int x=(int)((i*1237+(sn(step+i*9)))&4095)-px,y=(int)((i*2801+(sn(step*2+i*23)))&4095)-pz; if (x>1200||x<-1200||y>1200||y<-1200) continue; int z=x*c+y*s>>7,l=y*c-x*s>>7; if (z<90||l>z||l<-z) continue; int k=inverse[z]>>4,X=120+(l*k*70>>15); if (X<0||X>239||far_[X]<z*2) continue; int h=k*100>>8; thing(512+85,X,80+(h*sn(step*3+i*37)>>9),(h>>2)+3,3,0x400); }
	for (int j=0;j<n;++j) { int i=ord[j],z=dz[i],k=inverse[z]>>4,x=120+(dl[i]*k*70>>15),h,col; if (x<0||x>239) continue; col=lev?x:x>>1; if (far_[col]<z*2) continue; h=k*100>>8; if (i<nr) thing(512,x,80+h*3/5,h*11/10,act[i].hit>40&&act[i].hit&4?2:1,0); else thing(512+85,x,80+(h>>1)-(h*act[i].kind>>6),h*2/5,3,0x400); } hide(); }
static void battle_show(void) { copy(0x07000000,oam,1024); R16(0)=0x1444|page_; page_^=0x10; }

/* ---- pages with letters */
/* a line of text is 12 points high: every second one stands half in one row and half in the next, with letters cut in two (HALF) */
#define HALF 256
static int colour; static void row_of(int x,int y,const char* t,int first) { u16* m=(u16*)MAP(24)+y*32+x; while (*t) *m++=(*t++-32+first)|colour<<12; }
static void text(int x,int y,const char* t) { int k=y*3>>1; if (y&1) { row_of(x,k,t,HALF); row_of(x,k+1,t,HALF+64); } else row_of(x,k,t,0); }
static char* num(char* e,u32 v,int point) { *--e=0; int k=0; do { *--e='0'+v%10; v/=10; if (++k==point) *--e='.'; } while (v||k<=point); return e; }
static void right(int x,int y,u32 v,int point) { char b[12],*p=num(b+12,v,point); text(x-(b+11-p),y,p); }
static void large_(int x,int y,int from,int n) { for (;n;--n,++from,x+=2) { u16* m=(u16*)MAP(24)+y*32+x; int t=64+from*4|colour<<12; m[0]=t; m[1]=t+1; m[32]=t+2; m[33]=t+3; } }
static void page(void) { frame(); stop(); R16(0)=0; R16(0x50)=0; R16(0x10)=0; R16(0x12)=510; wipe(MAP(24),2048); SEND(TILES(0),letters); SEND(TILES(0)+2048,large); { volatile u32 *a=(volatile u32*)(TILES(0)+HALF*32),*b=a+512; const u32* f=(const u32*)letters; for (int i=0;i<64;++i,f+=8,a+=8,b+=8) for (int k=0;k<4;++k) { a[k]=0; a[k+4]=f[k]; b[k]=f[k+4]; b[k+4]=0; } } SEND(PAL,pal_page); R16(0x08)=0x1800; }
static u32 check; static u16 fps[4],low[4]; static u32 total;
#ifdef TIME
static u16 most[4]; static u32 mean[4];
#endif
static void scene(int n) { u32 start=tick,from,last; u32 worst=99; int sec=60/TICKS[lev][n],i=0; frame(); stop(); R16(0)=0; R16(0x50)=0; *(volatile u16*)PAL=0; wipe(0x07000000,1024); sc=n; rs=n*7919+1; step=0; flip=0; extern u32 _ov0_from[],_ov1_from[],_ov2_from[],_ov[],_ov0_n[],_ov1_n[],_ov2_n[]; if (n<3) copy((u32)_ov,n==0?_ov0_from:n==1?_ov1_from:_ov2_from,(u32)(n==0?_ov0_n:n==1?_ov1_n:_ov2_n)); hud_in(); if (n==0) flight_in(); else if (n==1) race_in(); else if (n==2) crowd_in(); else battle_in();
	if (n==0) flight_out(); else if (n==1) race_out(),race_out(); else if (n==2) crowd_out(); until(start+SETUP); from=last=tick; R16(0)=disp;
	for (;step<STEPS[n];++step) { if (n==0) { flight_show(); flight(); flight_out(); } else if (n==1) { race_show(); race(); race_out(); } else if (n==2) { crowd_show(); crowd(); crowd_out(); } else { battle(); battle_out(); }
#ifdef TIME
		{ u32 l=((R16(6)+68)%228)+(tick-last)*228; if (step>2&&l>most[n]) most[n]=l; mean[n]+=l; }
#endif
		until(last+TICKS[lev][n]); if (tick-last>TICKS[lev][n]&&R16(6)<160) frame(); if (n==3) battle_show(); last=tick; if (++i==sec) { u32 t=last-from,f=60*sec/t; if (f<worst) worst=f; from=last; i=0; } }
	stop(); R16(0)=0; *(volatile u16*)PAL=0; u32 t=tick-start-SETUP; fps[n]=(STEPS[n]*600u+t/2)/t; low[n]=worst; for (i=0;i<nact;++i) { Act* a=&act[i]; check=(check<<5|check>>27)^(u16)a->x; check=check*31+(u16)a->y; check=(check<<7|check>>25)+(u16)a->vx+a->timer; } check+=px; check^=(u32)pz<<8; if (PART<0) { until(start+SLOT); total+=tick-start; } }
static void title(void) { colour=1; large_(12,1,0,3); large_(6,4,4,9); colour=0; text(1,5,"FOUR SCENES OF 10 SECONDS."); text(1,6,"IT PLAYS BY ITSELF, NOTHING"); text(1,7,"TO PRESS."); colour=2; text(1,8,"TAKE THE TIME WITH A WATCH"); text(1,9,"FROM THE FIRST SCENE TO THE"); text(1,10,"RESULTS."); colour=3; text(1,12,"VERSION"); right(10,12,VERSION,0); }
static void result(void) { page(); colour=1; text(1,0,"GBA BENCHMARK, VERSION"); right(25,0,VERSION,0); colour=3; text(1,1,"SCENE        GBA FPS  LOWEST"); colour=0; for (int i=0;i<4;++i) { text(1,2+i,NAME[i]); right(21,2+i,fps[i],1); right(29,2+i,low[i],0); }
	text(1,6,"AT FULL SPEED:"); colour=1; right(20,6,total*100/597,1); colour=0; text(21,6,"SECONDS."); text(1,7,"YOUR SPEED IN PER CENT ="); colour=1; { char b[12]; int x=1; char* p=num(b+12,total*1000/597,0); text(x,8,p); text(x+(b+11-p)+1,8,"/ SECONDS BY WATCH"); }
	text(1,9,"LESS FPS THAN 60 60 60 20 IS"); text(1,10,"THE CONSOLE'S OWN LIMIT.");
	colour=3; text(1,11,"SAME RUN CHECK"); { char h[9]; for (int i=0;i<8;++i) { int q=check>>(28-i*4)&15; h[i]=q<10?'0'+q:'A'+q-10; } h[8]=0; colour=0; text(16,11,h); } colour=check==EXPECT?4:5; text(1,12,check==EXPECT?"AS IT SHOULD BE":"NOT AS IT SHOULD BE");
#ifdef TIME
	colour=5; for (int i=0;i<4;++i) { right(20+i*3,12,most[i],0); right(20+i*3,11,mean[i]/STEPS[i],0);  }
#endif
	R16(0)=0x0100; }
int main(void) { R16(0)=0x80; R16(0x208)=0; waves=wave; wave_from=wave_at; tune_=tune; bass_=bass; high_=high; inverse_=inverse; texstep_=texstep; fine_=fine; ray_=ray;
	extern void irq(void); *(volatile u32*)0x03007FFC=(u32)irq; R16(4)=8; R16(0x200)=1; R16(0x84)=0x80; R16(0x82)=0x0B0E; R32(0xC0)=0x040000A0; R16(0x208)=1;
	sound_mode(1); if (PART>=0) for (;;) scene(PART);
	sound_mode(0); page(); title(); R16(0)=0x0100; for (int i=0;i<240;++i) frame();
	sound_mode(1); check=total=0; for (int k=0;k<4;++k) scene(k); sound_mode(0); result(); for (;;) frame(); }
