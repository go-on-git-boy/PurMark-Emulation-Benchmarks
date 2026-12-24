/* PC-88 VA Benchmark: four scenes that always play the same, for the NEC PC-88 VA: 320 by 200 points in 65536 colours, its picture processor (SGP), its sprites and its FM chip. Hardware only, no system calls */
#ifndef PART
#define PART -1
#endif
#define VERSION 1
#ifndef EXPECT
#define EXPECT_A 0x0C36
#define EXPECT_B 0x7E10
#endif
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32; typedef long s32;
#include "tables.h"
#include "big.h"
/* the clock runs at 60 a second; TICKS: how many of them each step may take */
#ifndef T0
#define T0 24
#define T1 12
#define T2 4
#define T3 20
#endif
#define SETUP 90
#define SLOT 660
static const u8 TICKS[4]={T0,T1,T2,T3}; static const u16 STEPS[4]={570/T0,570/T1,570/T2,570/T3};
extern void outb(u16 p,u8 v); 
#pragma aux outb = "out dx,al" parm [dx] [al] modify exact [];
extern void outw(u16 p,u16 v);
#pragma aux outw = "out dx,ax" parm [dx] [ax] modify exact [];
extern u8 inb(u16 p);
#pragma aux inb = "in al,dx" parm [dx] value [al] modify exact [al];
extern void on(void);
#pragma aux on = "sti" modify exact [];
extern void off(void);
#pragma aux off = "cli" modify exact [];
/* a*b/c and a*b/256, with 32 bits in between */
extern s16 md(s16 a,s16 b,s16 c);
#pragma aux md = "imul dx" "idiv bx" parm [ax] [dx] [bx] value [ax] modify exact [ax dx];
extern s16 m8(s16 a,s16 b);
#pragma aux m8 = "imul dx" "mov al,ah" "mov ah,dl" parm [ax] [dx] value [ax] modify exact [ax dx];
extern u16 mu(u16 a,u16 b); /* a*b/256 without signs */
#pragma aux mu = "mul dx" "mov al,ah" "mov ah,dl" parm [ax] [dx] value [ax] modify exact [ax dx];
extern u16 dv(u16 h,u16 l,u16 c); /* (h:l)/c, h<c */
#pragma aux dv = "div bx" parm [dx] [ax] [bx] value [ax] modify exact [ax dx];
extern void fillw(u16 seg,u16 at,u16 v,u16 n);
#pragma aux fillw = "rep stosw" parm [es] [di] [ax] [cx] modify exact [cx di];
#define FAR(s,o) (((u32)(u16)(s)<<16)|(u16)(o))
#define P8(s,o) ((u8 __far*)FAR(s,o))
#define P16(s,o) ((u16 __far*)FAR(s,o))
extern volatile u16 flip,shown; extern u16 cam,g1,g2; extern s16 col_dx[160],col_dy[160]; extern u8 proj[48*256];
extern u16 sp_u,sp_du,sp_row,sp_map,fl_x,fl_y,fl_dx,fl_dy;
extern void unpack(u16 from,u16 to,u16 n); extern void paint(u16 from,u16 to,const u16* c,u16 n); extern void land(u16 page,u16 x,u16 y);
#pragma aux land parm [ax] [dx] [bx];
extern void span1(u16 seg,u16 at,u16 n),span2(u16 seg,u16 at,u16 n),wall(u16 seg,u16 x4,u16 h),floors(u16 seg,u16 line,u16 light);
#define sn(a) (SINE[(a)&1023])
#define cs(a) (SINE[((a)+256)&1023])
static u16 rs; static u16 rnd(void) { rs^=rs<<7; rs^=rs>>9; rs^=rs<<8; return rs&0x7FFF; }
static volatile u16 tick;
#define WORK 0x3000u	/* 316 KB for the scene that runs */
#define VIDEO() outw(0x152,0x5400)
#define SPRITES() outw(0x152,0x5100)
static u16 back,page; /* the page being drawn: 0 or 2, and its segment */

/* ---- the picture processor: a list of copies in memory, 16 words each */
#define LIST 48
static u16 list[LIST*16+10]; static u8 scratch[64]; static u16 used; static u16 clip_l,clip_r;
static u16 self; extern u16 my_cs(void);
#pragma aux my_cs = "mov ax,cs" value [ax] modify exact [ax];
static void ready(void) { while (inb(0x506)&1); }
static void go(void) { u32 a; u16 *q=list+3+used*16; if (!used) return; *q=1; ready(); a=((u32)self<<4)+(u16)list; outw(0x500,(u16)a); outw(0x502,(u16)(a>>16)); outb(0x506,1); used=0; ready(); }
/* w by h points from (seg:at), a line there is step points long, to x, y of the page; through: colour 0 lets the ground show */
static void put(u16 seg,u16 at,s16 step,s16 x,s16 y,s16 w,s16 h,u16 through) { u16* q; u32 a,s; if (x<(s16)clip_l) { a=clip_l-x; w-=(s16)a; at+=(u16)a*2; x=clip_l; } if (x+w>(s16)clip_r) w=clip_r-x; if (w<=0) return; s=((u32)seg<<4)+at; if (y<0) { h+=y; while (y) { s+=step*2; ++y; } } if (y+h>200) h=200-y; if (h<=0) return;
	q=list+3+used*16; *q++=4; *q++=3; *q++=w; *q++=h; *q++=step*2; *q++=(u16)s; *q++=(u16)(s>>16); *q++=5; *q++=3; *q++=w; *q++=h; *q++=640; a=0x200000ul+((u32)back<<16)+x*2; a+=(u32)(((u16)y<<2)+(u16)y)<<7; *q++=(u16)a; *q++=(u16)(a>>16); *q++=7; *q++=through?0x0105:0x0005; if (++used==LIST) go(); }

/* ---- things in up to 8 sizes, painted for the scene */
typedef struct { u16 seg[8]; const u8* size; u8 kinds,sizes; } Set;
static u16 work; /* next free segment */
/* kinds pictures of each size; sizes from the largest; the packed ones are unpacked to where they are painted last and overwritten from behind */
static void set_in(Set* s,u16 big,u16 bytes,const u8* size,u8 sizes,u8 kinds,const u16* c) { u16 raw=0x7F00-(bytes>>4)-1,i,n; unpack(big,raw,bytes); s->size=size; s->sizes=sizes; s->kinds=kinds; for (i=0;i<sizes;++i) { n=(u16)size[i]*size[i]*kinds; s->seg[i]=work; paint(raw,work,c,n); raw+=0; work+=(n>>3)+1; { u16 k=n>>4,r=n&15; raw+=k; if (r) { /* the next size begins inside a paragraph: move it up */ u8 __far* f=P8(raw,r); u8 __far* t=P8(raw,0); u16 m=0,rest=bytes-(n&~15)-r; for (;m<rest;++m) t[m]=f[m]; bytes=rest; } else bytes-=n; } } }
/* the thing nearest to h points high, standing on y */
static u8 pick(const Set* s,s16 h) { u8 i=0; while (i+1<s->sizes&&(s->size[i]+s->size[i+1])>>1>h) ++i; return i; }
static void thing(const Set* s,s16 x,s16 y,s16 h,u8 kind) { u8 i=pick(s,h); u16 n=s->size[i]; put(s->seg[i]+0,(u16)(n*n*2)*kind,n,x-(s16)(n>>1),y-(s16)n,n,n,1); }

/* ---- letters: on the page 8 by 8 points, in the sprites 16 by 16 of the finer ones */
#define WHITE 0xFFFF
#define DARK 0x1865
#define GOLD 0xD3E8
#define SKYBLUE 0xD15F
#define GREY 0xA656
#define GREEN 0xE18F
#define RED 0x63EA
static void letter(s16 x,s16 y,u8 c,u16 col,u8 k) { const u8* s=LETTERS+(c-32)*8; u8 i,j,a,b; for (i=0;i<8;++i) for (a=0;a<k;++a) { u16 __far* d=P16(page+(u16)(y+i*k+a)*40,x*2); for (j=0;j<8;++j) for (b=0;b<k;++b,++d) if (s[i]>>j&1) *d=col; } }
static void words(s16 x,s16 y,const char* t,u16 col,u8 k) { for (;*t;++t,x+=8*k) letter(x,y,*t,col,k); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
/* two sprites lie over the scene: its name and how far it is. 4 bits a point; 1 dark, 2 white, 3 gold, 4 slate */
#define SPR 0xA000u
static void hud_in(u8 n) { u16 i,y,x; const char* t=NAME[n]; u8 __far* d; SPRITES(); fillw(SPR,0x2000,0x1111,2*32*24); for (x=0;*t;++t,++x) for (y=0;y<16;++y) for (i=0;i<16;++i) if (LETTERS[(*t-32)*8+(y>>1)]>>(i>>1)&1) { d=P8(SPR,0x2000+(y+4)*64+((x*16+i+8)>>1)); *d=i&1?(*d&0xF0)|2:(*d&0x0F)|0x20; }
	for (i=0;i<11;++i) for (y=6;y<18;++y) fillw(SPR,0x2600+y*64+4+i*5,0x4444,2); /* 24 lines of 128 points = 1536 bytes */
	fillw(SPR,0,0,128); *P16(SPR,0)=(5u<<10)|0x200|366; *P16(SPR,2)=(15u<<11)|16; *P16(SPR,4)=0x1000; *P16(SPR,8)=(5u<<10)|0x200|366; *P16(SPR,10)=(15u<<11)|496; *P16(SPR,12)=0x1300; VIDEO(); }
static void hud(u16 g) { u16 y; if (!g) return; --g; SPRITES(); for (y=6;y<18;++y) fillw(SPR,0x2600+y*64+4+g*5,0x3333,2); VIDEO(); }
static void hud_off(void) { SPRITES(); fillw(SPR,0,0,128); VIDEO(); }

/* ---- the players */
#define MAX 100
static s16 ax[MAX],ay[MAX],az[MAX],vx[MAX],vy[MAX],vz[MAX],depth_of[MAX]; static u8 kind[MAX],age[MAX],hit[MAX],order[MAX]; static u16 nact,step,turn; static u16 px,pz; static s16 yaw;
static void sort(u16 n) { static const u8 GAP[4]={23,10,4,1}; u16 g,i,j,h; u8 o; s16 k; for (g=0;g<4;++g) { h=GAP[g]; for (i=h;i<n;++i) { o=order[i]; k=depth_of[o]; for (j=i;j>=h&&depth_of[order[j-h]]<k;j-=h) order[j]=order[j-h]; order[j]=o; } } }

/* ---- sound: three voices of the FM chip, three square ones for echo and drums */
static volatile u8 fx,music; static u8 beat,boom,snare,hat;
static void fm(u8 r,u8 v) { u16 n=400; while ((inb(0x44)&0x80)&&--n); outb(0x44,r); inb(0x44); inb(0x44); outb(0x45,v); inb(0x44); inb(0x44); }
static const u8 VOICE[3][25]={ /* algorithm and feedback, then for each operator: multiple, loudness, attack, decay, second decay, level and release */
 {0x2C, 0x31,0x24,0x1F,0x0E,0x06,0x27, 0x01,0x14,0x1F,0x0C,0x05,0x27, 0x32,0x28,0x1F,0x0E,0x06,0x27, 0x71,0x16,0x1F,0x0C,0x05,0x27},
 {0x3A, 0x02,0x26,0x1F,0x10,0x08,0x36, 0x04,0x30,0x1F,0x12,0x08,0x36, 0x01,0x2A,0x1F,0x10,0x08,0x36, 0x02,0x1C,0x1F,0x0E,0x07,0x37},
 {0x30, 0x01,0x1A,0x1F,0x0C,0x02,0x16, 0x00,0x20,0x1F,0x0A,0x02,0x16, 0x03,0x2C,0x1F,0x0C,0x02,0x16, 0x01,0x0E,0x1F,0x08,0x03,0x17}};
static void key(u8 c,u8 on) { fm(0x28,(on?0xF0:0)|c); }
static void play(u8 c,u16 f) { key(c,0); fm(0xA4+c,f>>8); fm(0xA0+c,(u8)f); key(c,1); }
static void sound_on(void) { u8 c,o,i; static const u8 OP[4]={0,8,4,12}; const u8* v; fm(0x27,0x30); fm(7,0xB8); fm(6,10); for (i=8;i<11;++i) fm(i,0); for (c=0;c<3;++c) { key(c,0); v=VOICE[c]; fm(0xB0+c,v[0]); fm(0xB4+c,0xC0); for (o=0;o<4;++o) { for (i=0;i<6;++i) fm(0x30+i*16+OP[o]+c,v[1+o*6+i]); fm(0x90+OP[o]+c,0); } } beat=0; music=1; }
void timer(void) { u8 s=beat>>3&31,t=beat&7; ++tick; if (!music) return; if (fx) { boom=15; fx=0; }
	if (!t) { play(0,TUNE[s]); if (!(s&1)) play(2,BASS[s>>2]); if (!(s&3)) boom=14; if ((s&3)==2) snare=12; hat=s&1?7:9; fm(0,(u8)SQUARE[(s+30)&31]); fm(1,SQUARE[(s+30)&31]>>8); fm(8,9); }
	if (t==4) { play(1,TUNE[(s+3)&31]); fm(8,6); } ++beat;
	if (boom) { u16 p=400+(15-boom)*160; fm(4,(u8)p); fm(5,p>>8); fm(10,boom); --boom; if (!boom) fm(10,0); }
	if (snare||hat) { u8 q=snare>hat?snare:hat; fm(6,snare?14:2); fm(9,q); if (snare) --snare; if (hat>2) hat-=3; else hat=0; if (!snare&&!hat) fm(9,0); } }
static void sound_off(void) { u8 i,o; off(); music=0; for (i=0;i<3;++i) { fm(8+i,0); key(i,0); for (o=0;o<16;o+=4) fm(0x40+i+o,127); } on(); }

static u16 h_seg,c_seg,sky_seg,road_seg,wall_seg,floor_seg; static Set A,B;
/* the sky's lines from 'from' on, at line y; above it the first one again and again */
static void sky(s16 x,s16 from,s16 y,s16 n) { u16 s=sky_seg+(u16)from*64; x&=511; put(s,x*2,512,0,y,512-x,n,0); if (x>192) put(s,0,512,512-x,y,x-192,n,0); if (y>0) { put(s,x*2,0,0,0,512-x,y,0); if (x>192) put(s,0,0,512-x,0,x-192,y,0); } }
static void sky_in(void) { u16 raw=0x7F00-3584; sky_seg=work; unpack(SKY,raw,57344); paint(raw,sky_seg,SKY_C,28672); paint(raw+1792,sky_seg+3584,SKY_C,28672); work+=7168; }

/* FLIGHT: over mountains and lakes, drawn from a map of heights */
#define HORIZON 70
/* the map is kept at 128 by 128; here it becomes 256 by 256, with colours from height, slope and a little chance */
static void land_in(void) { u16 raw=0x7F00-1024,x,y,a,b,c,d,h,o; s16 l; u8 __far* m; u8 __far* t; u8 __far* q; u8 __far* e; h_seg=WORK; c_seg=WORK+4096; rs=77; unpack(HEIGHTS,raw,16384); m=P8(raw,0); t=P8(h_seg,0); q=P8(c_seg,0);
	for (y=0;y<128;++y) for (x=0;x<128;++x) { a=y<<7; b=((y+1)&127)<<7; c=m[a|x]; d=m[a|((x+1)&127)]; h=m[b|x]; o=m[b|((x+1)&127)]; b=y<<9|x<<1; t[b]=c; t[b+1]=(c+d)>>1; t[b+256]=(c+h)>>1; t[b+257]=(c+d+h+o)>>2; }
	e=t; y=0; do { h=t[y]; b=y+1&255|y&0xFF00; a=rnd(); if (h<1) { c=0; l=3+((a&7)<2); } else { c=h<4?1:h<18?2:h<34?3:h<52?4:h<70?5:h<82?6:7; if ((a&15)<2&&c<7) ++c; l=t[y+256]; l+=t[b]; l-=h; l-=h; l=4-(l>>0)+((a>>4&3)==0)-((a>>6&3)==0); if (l<0) l=0; if (l>7) l=7; } q[y]=(c<<3|l)<<1; } while (++y); }
static u16 ground(u16 x,u16 y) { return *P8(h_seg,(y&0xFF00)|x>>8); }
static void flight_in(void) { u16 i,d; s16 v; work+=8192; sky_in(); set_in(&A,SHIP,SHIP_n,SHIP_S,8,3,SHIP_C); set_in(&B,SHIP,SHIP_n,SHIP_S,8,3,SHIP_C+64);
	for (i=0;i<48;++i) for (d=0;d<256;++d) { v=HORIZON+md((s16)d-104,300,STEP_Z[i]); proj[i<<8|d]=v<0?0:v>200?200:v; }
	px=0x2800; pz=0xC000; yaw=0; cam=90; nact=36; for (i=0;i<nact;++i) { ax[i]=rnd()%1600-800; ay[i]=rnd()%360-240; az[i]=130+rnd()%1000; vx[i]=rnd()%9-4; vy[i]=rnd()%5-2; vz[i]=rnd()%13-6; age[i]=rnd(); hit[i]=0; } }
static void flight(void) { u16 i,k,g,r; s16 d; for (i=0;i<3;++i) { yaw+=sn((step*3+i)*4)>>6; px+=sn(yaw); pz-=cs(yaw); } g=ground(px,pz); for (k=1;k<5;++k) { r=ground(px+sn(yaw)*4*k,pz-cs(yaw)*4*k); if (r>g) g=r; } d=(s16)(g+30-cam)/3; cam+=d;
	for (i=0;i<nact;++i) { age[i]+=3; ax[i]+=vx[i]*3+(sn((u16)age[i]<<2)>>5); ay[i]+=vy[i]*2; az[i]+=vz[i]*2; d=az[i]+100; if (ax[i]>d) vx[i]=-1-(rnd()&3); if (ax[i]<-d) vx[i]=1+(rnd()&3); if (ay[i]>d>>4) vy[i]=-1-(rnd()&1); if (ay[i]<-(d>>1)) vy[i]=1+(rnd()&1); if (az[i]<130) vz[i]=2+(rnd()&3); if (az[i]>1200) vz[i]=-3-(rnd()&3);
		for (k=i+1;k<nact;++k) { d=az[i]-az[k]; if (d>60||d<-60) continue; d=ax[i]-ax[k]; if (d>70||d<-70) continue; d=ay[i]-ay[k]; if (d>50||d<-50||hit[i]||hit[k]) continue; d=vx[i]; vx[i]=vx[k]; vx[k]=d; d=vy[i]; vy[i]=vy[k]; vy[k]=d; hit[i]=hit[k]=10; fx=1; } if (hit[i]) --hit[i]; } }
static void flight_out(void) { u16 i,n; s16 S=sn(yaw),C=cs(yaw),q,z,h; q=md(cam,300,715)-36; if (q<0) sky(yaw>>1,-q,0,112+q); else sky(yaw>>1,0,q,112); go(); for (i=0;i<160;++i) { q=(s16)i*2-159; col_dx[i]=S+md(C,q,160); col_dy[i]=md(S,q,160)-C; } g1=h_seg; g2=c_seg; { u16 c=cam; cam=c+104; land(page,px,pz); cam=c; }
	for (i=0;i<nact;++i) { depth_of[i]=az[i]; order[i]=i; } sort(nact); for (n=0;n<nact;++n) { i=order[n]; z=az[i]; h=(s16)(9600/z); thing(i%5&1?&B:&A,160+md(ax[i],138,z),HORIZON+md(ay[i],138,z)+(h>>1),h,vx[i]>1?2:vx[i]<-1?0:1); } go(); }

/* RACE: a road that bends, road and grass from pictures seen from the side, point by point */
#define ROADTOP 100
#define CARS 10
#define TREES 26
static u16 pos; static s16 bend,off_[100];
static void race_in(void) { u16 i; sky_in(); road_seg=work; work+=2048; unpack(ROAD_T,road_seg,16384); unpack(GRASS_T,road_seg+1024,16384); set_in(&A,CAR,CAR_n,CAR_S,8,1,CAR_C); set_in((Set*)&B,TREE,TREE_n,TREE_S,8,1,TREE_C); pos=0; bend=0; nact=CARS+TREES;
	for (i=0;i<nact;++i) { if (i<CARS) { ax[i]=(rnd()&63)-32; az[i]=i*(1024/CARS); vz[i]=5+(rnd()&3); } else { ax[i]=76+(rnd()&63); if (!(i&1)) ax[i]=-ax[i]; az[i]=(i-CARS)*39; vz[i]=0; } ay[i]=vx[i]=vy[i]=0; hit[i]=0; age[i]=rnd(); } }
static Set C2;
static void race(void) { u16 i,k; s16 d; pos+=14; bend=(sn(pos>>2)+(sn(pos>>1)>>1))>>2; for (i=0;i<CARS;++i) { az[i]=(az[i]+vz[i])&1023; for (k=0;k<CARS;++k) if (k!=i) { d=(az[k]-az[i])&1023; if (d<24) { d=ax[k]-ax[i]; if (d>-26&&d<26) { ax[i]+=d>0?-3:3; if (!hit[i]) { hit[i]=20; fx=1; } } } } if (ax[i]>46) ax[i]=46; if (ax[i]<-46) ax[i]=-46; if (hit[i]) --hit[i]; } }
static void race_out(void) { s16 i,n,h=0,o=0,w,c,l,r,z,x,y; u16 v,far_,st,gs,at,seg; const u16* m; sky((pos>>3)+(bend>>4),12,0,100); go(); for (i=100;i--;) { h+=bend+(i<53?bend:0); o+=h>>8; off_[i]=o/18; } g1=road_seg;
	for (i=0;i<100;++i) { w=(i+3)*2+(i+3)/3; c=160-off_[i]; l=c-w; r=c+w; z=3200/(i+3); v=(u16)(z+pos)*3>>1&63; far_=z>500?7:z>280?6:z>180?5:z>130?4:z>95?3:z>70?2:z>50?1:0; m=ROAD_C+far_*64; sp_map=(u16)m; st=(256u<<7)/(u16)w; gs=st>>1; if (l<0) l=0; if (l>320) l=320; if (r>320) r=320; if (r<l) r=l; l&=~1; r=(r+1)&~1; seg=page+4000+i*40; at=0;
		sp_row=v*256+16384; sp_du=gs*2; sp_u=(u16)(0-c)*gs; if (l) span2(seg,0,l>>1); if (r<320) { sp_u=(u16)(r-c)*gs; span2(seg,r*2,(320-r)>>1); } sp_row=v*256; sp_du=st; sp_u=(u16)(l-(c-w))*st; if (r>l) span1(seg,l*2,r-l); }
	for (i=0;i<(s16)nact;++i) { depth_of[i]=(az[i]-pos)&1023; order[i]=i; } sort(nact);
	for (n=0;n<(s16)nact;++n) { i=order[n]; z=depth_of[i]; if (z<36||z>800) continue; y=3200/z-3; if (y<0) y=0; w=6400/z; x=160-off_[y>99?99:y]+md(ax[i],w,60); if (i>=CARS) { x+=md(ax[i],w,90); thing(&B,x,ROADTOP+y,md(w,3,4),0); } else thing(i&1?&A:&C2,x,ROADTOP+y,md(w,27,64),0); } thing(&A,160+(sn(step*18)>>5),197,80,0); go(); }

/* CROWD: animals in front of a garden that glides both ways: all of it copies of the picture processor */
static void crowd_in(void) { u16 i,raw=0x6F00; h_seg=work; work+=8192; unpack(GARDEN,raw,0); paint(raw,h_seg,GARDEN_C,32768u); paint(raw+2048,h_seg+4096,GARDEN_C,32768u); set_in(&A,CRITTER,CRITTER_n,CRITTER_S,3,4,CRITTER_C); set_in(&B,CRITTER,CRITTER_n,CRITTER_S,3,4,CRITTER_C+64); set_in(&C2,GEM,GEM_n,GEM_S,1,4,GEM_C);
	nact=64; for (i=0;i<nact;++i) { ax[i]=(rnd()%352-16)<<4; ay[i]=(rnd()%125)<<4; vx[i]=rnd()%60-30; if (vx[i]>-6&&vx[i]<6) vx[i]=20; vy[i]=0; az[i]=vz[i]=0; kind[i]=rnd()%3; age[i]=rnd()&63; hit[i]=0; } }
static void crowd(void) { u16 i,k; s16 d; for (i=0;i<nact;++i) { ax[i]+=vx[i]; if (ax[i]<-20*16) ax[i]=340*16; if (ax[i]>340*16) ax[i]=-20*16; vy[i]+=4; ay[i]+=vy[i]; d=(156+(s16)kind[i]*18)<<4; if (ay[i]>d) { ay[i]=d; vy[i]=-(s16)(50+(rnd()&63)); } ++age[i]; if (hit[i]) { --hit[i]; continue; }
		for (k=i+1;k<nact;++k) { d=ax[k]-ax[i]; if (d>260||d<-260) continue; d=ay[k]-ay[i]; if (d>260||d<-260||hit[k]) continue; d=vx[i]; vx[i]=vx[k]; vx[k]=d; vy[i]-=16; hit[i]=hit[k]=36; if (!(rnd()&15)) fx=1; break; } } }
static void crowd_out(void) { s16 x=-(s16)(step*2&255),y,t,i; for (;x<320;x+=256) for (y=-(s16)((step+(sn(step*6)>>4))&255);y<200;y+=256) { put(h_seg,0,256,x,y,256,128,0); put(h_seg+4096,0,256,x,y+128,256,128,0); }
	for (t=0;t<3;++t) for (i=0;i<(s16)nact;++i) if (kind[i]==t) thing(i%3?&A:&B,ax[i]>>4,(ay[i]>>4)+18,(s16)CRITTER_S[2-t],hit[i]>24?1:age[i]>>2&3); for (i=0;i<10;++i) thing(&C2,(s16)((step*3+i*87)%352)-16,40+i*15+(sn(step*12+i*160)>>5),28,(step>>1)+i&3); go(); }

/* BATTLE: through a maze with walls, floor and ceiling */
#define RAYS 160
#define ROBS 40
#define MIDDLE 100
static u16 depth[RAYS]; static s16 rayang[RAYS],fish[RAYS]; static u16 inv[257];
#define solid(x,y) MAZE[((y)>>4&0xF0|(x)>>8&15)]
static u16 way(s16 a);
static void battle_in(void) { u16 k,i,raw=0x7F00-1024; const u16* c; wall_seg=work; work+=8192; unpack(WALLS,raw,16384); for (k=0;k<4;++k) paint(raw,wall_seg+k*2048,WALL_C+k*256,16384); floor_seg=work; work+=4096; unpack(FLOORS,raw,8192); for (k=0;k<4;++k) paint(raw,floor_seg+k*1024,WALL_C+k*256,8192);
	raw=0x7F00-2100; set_in(&A,ROBOT,ROBOT_n,ROBOT_S,8,1,ROBOT_C); set_in(&B,SPARK,SPARK_n,SPARK_S,5,1,SPARK_C); inv[0]=inv[1]=0xFFFF; for (i=2;i<257;++i) inv[i]=dv(1,0,i); for (k=0;k<RAYS;++k) { rayang[k]=md((s16)k*2-RAYS+1,85,160); fish[k]=cs(rayang[k]); }
	px=0x180; pz=0x180; yaw=way(0)>way(256)?0:256; turn=0; nact=ROBS+12; for (k=0;k<nact;++k) { u16 x,y; hit[k]=age[k]=0; vx[k]=vy[k]=ay[k]=0; kind[k]=0; vz[k]=0; ax[k]=az[k]=0; if (k<ROBS) { do { x=rnd()&15; y=rnd()&15; } while (MAZE[y<<4|x]||x+y<5); ax[k]=x<<8|128; az[k]=y<<8|128; kind[k]=rnd()&3; } } }
static u8 walk(u16* x,u16* y,s16 a,u8 sh,s16 m) { s16 dx=cs(a)>>sh,dy=sn(a)>>sh; u16 n; u8 t=0; n=*x+dx+(dx>2?m:dx<-2?-m:0); if (solid(n,*y)) t=1; else *x+=dx; n=*y+dy+(dy>2?m:dy<-2?-m:0); if (solid(*x,n)) t=1; else *y+=dy; return t; }
/* how many fields are free that way */
static u16 way(s16 a) { u16 n=0,x=px,y=pz; for (;;) { x+=cs(a); y+=sn(a); if (solid(x,y)) return n; ++n; } }
static s16 around;
static void battle(void) { u16 i,k; s16 d; if (turn) { --turn; yaw=(yaw+around)&1023; } else if (walk(&px,&pz,yaw,2,125)) { i=way(yaw+256); k=way(yaw-256); around=i>=k?64:-64; turn=i||k?4:8; }
	for (i=0;i<nact;++i) { if (i<ROBS) { if (walk((u16*)&ax[i],(u16*)&az[i],(s16)kind[i]<<8,3,70)) kind[i]=rnd()&3; if (hit[i]) { --hit[i]; continue; } d=ax[i]-px; if (d>700||d<-700) continue; d=az[i]-pz; if (d>700||d<-700) continue; hit[i]=14; fx=1; for (k=ROBS;k<nact;++k) if (!age[k]) { ax[k]=ax[i]; az[k]=az[i]; vx[k]=(rnd()&127)-64; vy[k]=(rnd()&127)-64; age[k]=7+(rnd()&3); kind[k]=rnd()&63; if ((rnd()&255)<60) break; } }
		else if (age[i]) { --age[i]; ax[i]+=vx[i]; az[i]+=vy[i]; if (solid(ax[i],az[i])) { vx[i]=-vx[i]; vy[i]=-vy[i]; } } } }
/* a thing behind the walls: only the columns that are nearer than the wall there */
static void behind(const Set* s,s16 x,s16 y,s16 h,u16 z) { u8 i=pick(s,h); s16 n=s->size[i],a,b,e; x-=n>>1; a=x<0?0:x>>1; e=(x+n+1)>>1; if (e>RAYS) e=RAYS; while (a<e) { while (a<e&&depth[a]<=z) ++a; b=a; while (b<e&&depth[b]>z) ++b; if (a<b) { clip_l=a*2; clip_r=b*2; put(s->seg[i],0,n,x,y-n,n,n,1); } a=b; } clip_l=0; clip_r=320; }
static void battle_out(void) { static u16 high[RAYS],tex[RAYS]; static u8 light[RAYS]; u16 r,i,n=0,small=200,d,u,ix,iy,tx,ty,mx,my,h; s16 S=sn(yaw),C=cs(yaw),dx,dy,z,x,y,j; s8 sx,sy; u8 side,w;
	for (r=0;r<RAYS;++r) { dx=cs(yaw+rayang[r]); dy=sn(yaw+rayang[r]); mx=px>>8; my=pz>>8; if (dx<0) { sx=-1; ix=inv[-dx]; tx=mu(px&255,ix); } else { sx=1; ix=inv[dx]; tx=mu(256-(px&255),ix); } if (dy<0) { sy=-1; iy=inv[-dy]; ty=mu(pz&255,iy); } else { sy=1; iy=inv[dy]; ty=mu(256-(pz&255),iy); }
		for (;;) { if (tx<ty) { d=tx; tx+=ix; if (tx<ix) tx=0xFFFF; mx+=sx; side=0; } else { d=ty; ty+=iy; if (ty<iy) ty=0xFFFF; my+=sy; side=1; } if ((w=MAZE[(my<<4|mx&15)&255])!=0) break; }
		u=side?px+m8(d,dx):pz+m8(d,dy); u=(u&255)>>2; d=m8(d,fish[r]); if (d<48) d=48; depth[r]=d+20; h=47872u/d; high[r]=h; if (h<small) small=h; w=(w-1)&3; tex[r]=((u16)w<<13)|u<<7; i=(d>>10)+side; light[r]=i>3?3:i; }
	for (i=small>>1;i<100;++i) { z=23936/(s16)(i+1); if (z>5000) z=5000; d=z>>10; fl_dx=md(-S,z,279); fl_dy=md(C,z,558); /* 0.57 of the depth to each side */ fl_x=(u16)(px+m8(C,z))*128-(u16)fl_dx*80; fl_y=(u16)(pz+m8(S,z))*64-(u16)fl_dy*80; floors(page,i,floor_seg+(d>3?3:d)*1024); }
	for (r=0;r<RAYS;++r) { h=high[r]; g1=wall_seg+(u16)light[r]*2048; sp_row=tex[r]; sp_du=(u16)(32768u/h); wall(page,r*4,h); }
	for (i=0;i<nact;++i) { if (i>=ROBS&&!age[i]) continue; x=ax[i]-px; y=az[i]-pz; if (x>1800||x<-1800||y>1800||y<-1800) continue; z=m8(x,C)+m8(y,S); if (z<(i<ROBS?200:120)) continue; depth_of[i]=z; vz[i]=m8(y,C)-m8(x,S); order[n++]=i; } sort(n);
	for (j=0;j<(s16)n;++j) { i=order[j]; z=depth_of[i]; x=160+md(vz[i],278,z); if (x<-90||x>410) continue; if (i<ROBS) behind(&A,x,MIDDLE+(s16)(23936/z),(s16)(27000/z),z); else behind(&B,x,MIDDLE+md(32-(s16)kind[i],225,z)+(s16)(2000/z),(s16)(4000/z),z); } go(); }

/* ---- pages */
static void text(u16 x,u16 y,const char* t,u16 col) { words(24+x*8,y*8,t,col,1); }
static void number(u16 x,u16 y,u16 v,u16 point) { char b[8]; u16 n=7,k=0; b[7]=0; do { b[--n]='0'+v%10; v/=10; if (++k==point) b[--n]='.'; } while (v||k<=point); text(x-(7-n),y,b+n,WHITE); }
static void hex(u16 x,u16 y,u16 v) { char b[5]; u16 i=4; b[4]=0; while (i) { b[--i]="0123456789ABCDEF"[v&15]; v>>=4; } text(x,y,b,WHITE); }
static void big(u16 y,const char* t) { u16 n=0; while (t[n]) ++n; words(160-n*8,y*8,t,GOLD,2); }
static void clear(u16 v) { fillw(page,0,v,32000); fillw(page+4000,0,v,32000); }
static void other(void) { back^=2; page=0xA000+(back<<12); }
static void show(void) { flip=1; while (flip); other(); }
static u16 check_a,check_b,fps[4],low[4];
static void mix(u16 v) { check_a=(check_a<<5|check_a>>11)^v; check_b=check_b*31+(check_a^v>>3); }
static void scene(u8 n) { u16 start=tick,from,last,worst=600/TICKS[n],i=0,t,f,due,g=0,k,group=60/TICKS[n]; clear(0); show(); clear(0); show(); rs=n*7919+1; step=0; work=WORK; hud_in(n); if (n==0) flight_in(); else if (n==1) { race_in(); set_in(&C2,CAR,CAR_n,CAR_S,8,1,CAR_C+64); } else if (n==2) crowd_in(); else battle_in();
#ifdef TIME
	page=0xA000+(back<<12); from=tick; for (;step<STEPS[n];++step) { if (n==0) { flight(); flight_out(); } else if (n==1) { race(); race_out(); } else if (n==2) { crowd(); crowd_out(); } else { battle(); battle(); battle_out(); } t=tick-last; last=tick; if (step&&t>g) g=t; } t=tick-from; hud_off(); clear(DARK); number(10,5,md(t,100,STEPS[n]),2); number(10,8,g,0); number(10,11,from-start,0); number(20,11,work,0); show(); for (;;);
#endif
	while (tick-start<SETUP); from=last=tick; due=last+TICKS[n]-1; start=last-SETUP;
	for (;step<STEPS[n];++step) { if (n==0) { flight(); flight_out(); } else if (n==1) { race(); race_out(); } else if (n==2) { crowd(); crowd_out(); } else { battle(); battle(); battle_out(); } k=(step+1)*11/STEPS[n]; while (g<k&&g<11) hud(++g);
		while ((s16)(tick-due)<0); show(); last=tick; due+=TICKS[n]; if ((s16)(last-due)>0) due=last; if (++i==group) { t=last-from; f=md(600,group,t?t:1); if (step>=group*2&&f<worst) worst=f; from=last; i=0; } }
	t=tick-start-SETUP; f=md(600,STEPS[n],t); fps[n]=f>600/TICKS[n]?600/TICKS[n]:f; low[n]=worst; for (i=0;i<nact;++i) { mix(ax[i]); mix(ay[i]); mix(az[i]); mix(vx[i]); mix(age[i]); } mix(px); mix(pz); while (tick-start<SLOT); }
static void open_page(void) { other(); other(); clear(DARK); }
static void title(void) { open_page(); big(2,"PC-88 VA"); big(5,"BENCHMARK"); text(2,9,"FOUR SCENES, 11 SECONDS EACH.",WHITE); text(2,11,"IT PLAYS BY ITSELF,",WHITE); text(2,13,"NOTHING TO PRESS.",WHITE); text(2,16,"TAKE THE TIME WITH A WATCH",SKYBLUE); text(2,18,"FROM THE FIRST SCENE TO THE",SKYBLUE); text(2,20,"RESULTS.",SKYBLUE); text(2,23,"VERSION",GREY); number(11,23,VERSION,0); show(); }
static void result(void) { u16 i,ok; sound_off(); hud_off(); open_page(); big(1,"RESULTS"); text(2,4,"SCENE     GAME FPS  LOWEST",GREY); for (i=0;i<4;++i) { text(2,6+i*2,NAME[i],WHITE); number(20,6+i*2,fps[i],1); number(28,6+i*2,low[i],1); } text(2,14,"SCORE = 44000 / SECONDS FROM",SKYBLUE); text(2,16,"THE FIRST SCENE TO THIS PAGE",SKYBLUE); text(2,18,"SAME RUN CHECK",WHITE); hex(17,18,check_a); hex(21,18,check_b); ok=check_a==EXPECT_A&&check_b==EXPECT_B; text(2,20,ok?"AS IT SHOULD BE":"DIFFERENT FROM VERSION 1!",ok?GREEN:RED); text(2,22,"VERSION",GREY); number(11,22,VERSION,0); show(); }

static void idp(u8 c,u8 n,const u8* p) { u16 k=0; while ((inb(0x142)&5)&&++k); outb(0x142,c); while (n--) { k=0; while ((inb(0x142)&1)&&++k); outb(0x146,*p++); } }
int main(void) { u16 i; static const u8 TABLE[3]={0,0,0xF8},DSP[3]={0x80,0,0}; static const u16 PAL[5]={0,0x1865,0xFFFF,0xD3E8,0x4530}; self=my_cs(); list[0]=3; clip_l=0; clip_r=320; { u32 a=((u32)self<<4)+(u16)scratch; list[1]=(u16)a; list[2]=(u16)(a>>16); }
	outw(0x100,0xB422); outw(0x102,0x0013); outw(0x106,0x0009); outw(0x108,0x0008); outb(0x10A,0); outw(0x10C,0x0100); outw(0x10E,0); outb(0x110,0); outb(0x111,0xF0); outw(0x12E,1); outb(0x148,0x09); for (i=0;i<64;++i) outw(0x200+i*2,0);
	outw(0x204,640); outw(0x206,199); outw(0x212,200); shown=2; back=0; page=0xA000; outw(0x210,2); for (i=0;i<16;++i) outw(0x300+i*2,i<5?PAL[i]:0); SPRITES(); for (i=0;i<32768u;i+=2) *P16(SPR,i)=0; for (i=0;i<32768u;i+=2) *P16(SPR+0x800,i)=0; VIDEO(); outb(0x580,0x10); idp(0x12,3,DSP); idp(0x82,3,TABLE);
	outb(0x188,0x11); outb(0x18A,8); outb(0x18A,0x80); outb(0x18A,1); outb(0x184,0x11); outb(0x186,0x10); outb(0x186,7); outb(0x186,1); outb(0x186,0xDF); outb(0x18A,0x7B); outb(0x1A8,0x81); sound_on(); clear(0); on(); title(); i=tick; if (PART<=0) land_in(); /* takes some seconds, FLIGHT comes first */ if (PART>=0) for (;;) { scene(PART); if (!PART) land_in(); }; while (tick-i<240); for (i=0;i<4;++i) scene(i); result(); for (;;); return 0; }
