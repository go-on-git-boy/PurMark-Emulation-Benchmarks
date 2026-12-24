/* PC-9821 Benchmark: four scenes that always play the same, for the NEC PC-9821 with 640 by 400 points in 256 colours and 4 MB. The start sector asks the BIOS to load it, then it uses the hardware only */
#ifndef PART
#define PART -1
#endif
#define VERSION 1
#ifndef EXPECT
#define EXPECT 0x380B1F13u
#endif
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned int u32; typedef int s32;
#include "assets.h"
/* the screen shows 56.4 pictures a second; TICKS: how many of them each step may take */
#ifndef T0
#define T0 8
#define T1 9
#define T2 6
#define T3 11
#endif
#define HZ10 564
#define SLOT 620
#define SETUP 56
static const u8 TICKS[4]={T0,T1,T2,T3}; static const u16 STEPS[4]={560/T0,560/T1,560/T2,560/T3};
static inline void out(u32 p,u32 v) { __asm__ volatile("outb %b0,%w1"::"a"(v),"Nd"(p)); }
static inline u32 in(u32 p) { u8 v; __asm__ volatile("inb %w1,%b0":"=a"(v):"Nd"(p)); return v; }
static inline void copy(void* d,const void* s,u32 n) { __asm__ volatile("rep movsl":"+D"(d),"+S"(s),"+c"(n)::"memory"); }
static inline void fill(void* d,u32 v,u32 n) { __asm__ volatile("rep stosl":"+D"(d),"+c"(n):"a"(v):"memory"); }
#define sn(a) ((s32)SINE[(a)&1023])
#define cs(a) ((s32)SINE[((a)+256)&1023])
static u32 rs; static u32 rnd(void) { rs=rs*1664525+1013904223; return rs>>16&0x7FFF; }
static volatile u32 tick; static u32 now(void) { return tick; }

/* ---- picture: two pages of 640 by 400 with a byte for each point, seen in one piece at F00000 */
#define LINE 640
#define PAGE(n) ((u8*)0xF00000+(n)*0x40000)
static u8* scr; static u32 back; static volatile u32 flip_wanted;
static void colours(const u8* p) { u32 i; for (i=0;i<256;++i,p+=3) { out(0xA8,i); out(0xAA,p[1]); out(0xAC,p[0]); out(0xAE,p[2]); } }
static void dark(void) { u32 i; for (i=0;i<256;++i) { out(0xA8,i); out(0xAA,0); out(0xAC,0); out(0xAE,0); } }
static s32 clip_top,clip_low; static const u16* limits; /* for the maze: how far each second column is free */
/* a thing of h lines standing on y in the middle of x: scaled from the nearest larger one of its three sizes */
static void thing(s32 x,s32 y,s32 h,const u8* img,const u8* ext,const u8* map,s32 z) { s32 n=128,j,top=y-h,left=x-(h>>1),end=y>clip_low?clip_low:y; u32 st,inv,v; if (h<2||left>=640||left+h<=0) return; if (h<=64) { img+=16384; ext+=256; n=64; if (h<=32) { img+=4096; ext+=128; n=32; } }
	st=((u32)n<<16)/h; inv=((u32)h<<16)/n; j=top<clip_top?clip_top-top:0; v=st*j+(st>>1);
	for (j+=top;j<end;++j,v+=st) { const u8 *e=ext+(v>>16)*2,*s=img+(v>>16)*n; s32 a=(e[0]*inv+0x8000)>>16,b=(e[1]*inv+0x7FFF)>>16; u32 u; u8 *d,*q; if (left+a<0) a=-left; if (left+b>640) b=640-left; if (a>=b) continue; u=a*st+(st>>1); d=scr+j*LINE+left+a; q=d+(b-a);
		if (z) { const u16* l=limits+0; u32 c=left+a; for (;d<q;++d,++c,u+=st) { u32 k=s[u>>16]; if (k&&l[c>>1]>z) *d=map[k]; } }
		else if (st==65536) { s+=a; for (;d<q;++d) { u32 k=*s++; if (k) *d=map[k]; } }
		else for (;d<q;++d,u+=st) { u32 k=s[u>>16]; if (k) *d=map[k]; } } }
#define ALL 21504
#define ROWS 448

/* ---- letters, 16 by 16 or larger */
static void letter(s32 x,s32 y,u32 c,u32 col,u32 k) { const u8* s=LETTERS+(c-32)*8; u32 i,j,a,b; for (i=0;i<8;++i) for (j=0;j<8;++j) if (s[i]>>j&1) for (a=0;a<k;++a) for (b=0;b<k;++b) scr[(y+i*k+a)*LINE+x+j*k+b]=col; }
static void words(s32 x,s32 y,const char* t,u32 col,u32 k) { for (;*t;++t,x+=8*k) letter(x,y,*t,col,k); }
#define WHITE 250
#define DARK 251
#define GOLD 252
#define SKYBLUE 253
#define GREY 254
#define SLATE 255
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};

#ifdef TIME
#define PERIOD 43574u
#endif
#ifdef TIME /* how long the parts of a step take, in 256ths of a picture of the screen: the timer chip counts */
static u32 spent[8],most[8],mark,first_mark; static u32 clock_(void) { u32 a,t; do { t=now(); out(0x77,0); a=in(0x71); a|=in(0x71)<<8; } while (t!=now()); return a; }
static u32 total,last_c,last_t; static u32 stamp(void) { u32 c=clock_(),d=(last_c-c)&0xFFFF,e=(now()-last_t)*PERIOD; while (d+32768<e) d+=65536; last_c=c; last_t=now(); total+=d; return total; }
static void time_at(u32 k) { u32 b=stamp(),d; if (!k) { mark=first_mark=b; return; } d=b-(k==7?first_mark:mark); spent[k]+=d; if (d>most[k]) most[k]=d; mark=b; }
#else
#define time_at(k)
#endif
/* ---- the players */
#define MAX 200
static s32 ax[MAX],ay[MAX],az[MAX],vx[MAX],vy[MAX],vz[MAX]; static u32 kind[MAX],timer[MAX],hit[MAX],nact; static s32 px,pz,yaw; static u32 step,turn;
static s32 depth_of[MAX]; static u32 order[MAX];
static void sort(u32 n) { static const u8 GAP[5]={57,23,10,4,1}; u32 g,i,j; for (g=0;g<5;++g) { u32 h=GAP[g]; for (i=h;i<n;++i) { u32 o=order[i]; s32 k=depth_of[o]; for (j=i;j>=h&&depth_of[order[j-h]]<k;j-=h) order[j]=order[j-h]; order[j]=o; } } }

/* ---- sound: a tune on the FM chip, drums from the 86 board, mixed by the processor */
static volatile u32 fx,music; static u32 beat,echo,board;
static void nap(u32 n) { while (n--) in(0x5F); }
static void reg(u32 p,u32 r,u32 v) { u32 n=500; while (in(0x188)&0x80&&--n); out(p,r); nap(4); out(p+2,v); nap(6); }
#define fm(r,v) reg(0x188,r,v)
static void fmc(u32 c,u32 r,u32 v) { if (c<3) reg(0x188,r+c,v); else reg(0x18C,r+c-3,v); }
static const u8 VOICE[4][26]={ /* algorithm and feedback, sides, then for each operator: multiple, loudness, attack, decay, second decay, level and release */
 {0x2C,0xC0, 0x31,0x24,0x1F,0x0E,0x06,0x27, 0x01,0x14,0x1F,0x0C,0x05,0x27, 0x32,0x28,0x1F,0x0E,0x06,0x27, 0x71,0x16,0x1F,0x0C,0x05,0x27},
 {0x3A,0x80, 0x02,0x26,0x1F,0x10,0x08,0x36, 0x04,0x30,0x1F,0x12,0x08,0x36, 0x01,0x2A,0x1F,0x10,0x08,0x36, 0x02,0x1C,0x1F,0x0E,0x07,0x37},
 {0x30,0xC0, 0x01,0x1A,0x1F,0x0C,0x02,0x16, 0x00,0x20,0x1F,0x0A,0x02,0x16, 0x03,0x2C,0x1F,0x0C,0x02,0x16, 0x01,0x0E,0x1F,0x08,0x03,0x17},
 {0x04,0x40, 0x0E,0x28,0x1F,0x14,0x0A,0x48, 0x02,0x1C,0x1F,0x12,0x0A,0x48, 0x07,0x30,0x1F,0x14,0x0A,0x48, 0x04,0x20,0x1F,0x12,0x0A,0x48}};
static const u8 USES[6]={0,1,2,3,1,2};
static void key(u32 c,u32 on) { fm(0x28,(on?0xF0:0)|(c<3?c:c+1)); }
static void play(u32 c,u32 f) { key(c,0); fmc(c,0xA4,f>>8); fmc(c,0xA0,f&255); key(c,1); }
static struct { const s8* at; u32 left; s32 l,r; } drums[4];
static void drum(u32 c,const s8* s,u32 n,s32 l,s32 r) { drums[c].at=s; drums[c].left=n; drums[c].l=l; drums[c].r=r; }
/* the board keeps 32 KB waiting; whenever less than about two pictures' worth is left, more is mixed */
static void mix(void) { static s16 sum[640]; u32 i,k,n; if (!board) return; for (k=0;k<3;++k) { if (!(in(0xA468)&0x10)) return; fill(sum,0,320); for (i=0;i<4;++i) { const s8* s=drums[i].at; s32 l=drums[i].l,r=drums[i].r; s16* q=sum; n=drums[i].left; if (n>320) n=320; drums[i].left-=n; drums[i].at+=n; for (;n;--n,q+=2) { s32 v=*s++; q[0]+=v*l; q[1]+=v*r; } }
		for (i=0;i<640;++i) { s32 v=sum[i]>>9; out(0xA46C,v>127?127:v<-127?-127:v); } out(0xA468,0xA4&~0x10); out(0xA468,0xB4); } }
static void sound_on(void) { u32 i,c,o; static const u8 OP[4]={0,8,4,12}; const u8* v; i=in(0xA460); board=i!=0xFF; if (board) out(0xA460,i|1); fm(0x29,0x80); fm(0x27,0x30); fm(0x22,0x0A); fm(7,0xBF); for (i=8;i<11;++i) fm(i,0);
	for (c=0;c<6;++c) { key(c,0); v=VOICE[USES[c]]; fmc(c,0xB0,v[0]); fmc(c,0xB4,(c==4?0x40:v[1])|(c<2?2:0)); for (o=0;o<4;++o) for (i=0;i<6;++i) fmc(c,0x30+i*16+OP[o],v[2+o*6+i]+(i==1&&(o==3||(o==1&&(v[0]&7)==4))?11:0)); for (o=0;o<4;++o) fmc(c,0x90+OP[o],0); }
	if (board) { out(0xA466,0xA0); out(0xA468,0x0C); out(0xA468,0x04); out(0xA46A,0xF2); out(0xA468,0x24); out(0xA46A,9); for (i=0;i<1600;++i) out(0xA46C,0); out(0xA468,0xA4); out(0xA468,0xB4); } beat=0; music=1; }
static void sound(void) { u32 s=beat>>3&31,t=beat&7,f; if (fx) { if (fx>1) drum(3,S_BOOM,S_BOOM_n,fx>8?200:130,fx&1?190:110); fx=0; }
	if (music) { if (!t) { f=TUNE[s]; play(0,f); play(3,f+0x800); play(4,echo); echo=f; if (!(s&1)) { play(2,BASS[s>>2]+0x800); play(5,BASS[s>>2]); }
			if (!(s&3)) drum(0,S_KICK,S_KICK_n,200,200); if ((s&3)==2) drum(1,S_SNARE,S_SNARE_n,150,150); drum(2,S_HAT,S_HAT_n,s&1?50:110,s&1?110:50); }
		if (t==4) play(1,TUNE[(s+3)&31]); ++beat; } mix(); }
static void sound_off(void) { u32 i; music=0; for (i=0;i<6;++i) { key(i,0); fmc(i,0x40,127); fmc(i,0x44,127); fmc(i,0x48,127); fmc(i,0x4C,127); } for (i=0;i<4;++i) drums[i].left=0; }

void picture_begins(void) { if (flip_wanted) { out(0xA4,back); flip_wanted=0; } ++tick; sound(); out(0x64,0); out(0,0x20); }
extern void irq_picture(void),irq_other(void);
static u32 idt[128]; static void gate(u32 n,void (*f)(void)) { u32 a=(u32)f; idt[n*2]=8<<16|(a&0xFFFF); idt[n*2+1]=(a&0xFFFF0000)|0x8E00; }
static void irq_on(void) { u32 i; struct { u16 n; u32 at; } __attribute__((packed)) t={sizeof(idt)-1,(u32)idt}; for (i=0;i<64;++i) gate(i,irq_other); gate(0x22,irq_picture); __asm__ volatile("lidt %0"::"m"(t));
	out(0,0x11); nap(1); out(2,0x20); nap(1); out(2,0x80); nap(1); out(2,0x1D); nap(1); out(8,0x11); nap(1); out(10,0x28); nap(1); out(10,7); nap(1); out(10,9); nap(1); out(10,0xFF); out(2,0xFB); out(0x64,0); __asm__ volatile("sti"); }

/* the bar below the scene's name */
static void hud(u32 n) { u32 i,y,g=step*TICKS[n]*11/560,y0=clip_low==400?372:366; for (y=0;y<24;++y) fill(scr+(y0+y)*LINE+16,DARK*0x01010101u,28); words(24,y0+4,NAME[n],WHITE,2); for (y=0;y<24;++y) fill(scr+(y0+y)*LINE+496,DARK*0x01010101u,33); for (i=0;i<11;++i) for (y=6;y<18;++y) fill(scr+(y0+y)*LINE+500+i*12,(i<g?GOLD:SLATE)*0x01010101u,2); }

/* FLIGHT: over mountains and lakes, drawn from a map of heights, a column of two points at a time */
#define HORIZON 150
#define VIEW 352
#define FAR_STEPS 100
static u16 twice[8*128]; static u8 sky[1024*224]; static s32 cam;
static void sky_in(const u8* map) { u32 i; for (i=0;i<1024*224;++i) sky[i]=map[SKY[i]]; }
static void sky_out(u32 y,u32 n,u32 x,u32 from) { x&=1020; for (;n;--n,++y,++from) { const u8* s=sky+from*1024; u8* d=scr+y*LINE; u32 a=1024-x; if (a>=640) copy(d,s+x,160); else { copy(d,s+x,a>>2); copy(d+a,s,(640-a)>>2); } } }
static s32 ground(s32 x,s32 y) { return LAND[(y>>7&511)<<9|(x>>7&511)]>>8; }
static void flight_in(void) { u32 i; sky_in(SKY_F); for (i=0;i<512;++i) twice[i]=LAND_C[i]*257u; clip_top=0; clip_low=VIEW; px=40<<8; pz=200<<8; yaw=0; cam=150;
	nact=60; for (i=0;i<nact;++i) { ax[i]=(s32)(rnd()%2400)-1200; ay[i]=(s32)(rnd()%500)-300; az[i]=120+rnd()%1400; vx[i]=(s32)(rnd()%9)-4; vy[i]=(s32)(rnd()%5)-2; vz[i]=(s32)(rnd()%13)-6; timer[i]=rnd(); hit[i]=0; } }
static void flight(void) { u32 i,k; s32 d,r; for (r=0;r<3;++r) { yaw+=sn((step*3+r)*4)>>6; px+=sn(yaw)*3/2; pz-=cs(yaw)*3/2; } d=ground(px,pz); for (k=1;k<5;++k) { r=ground(px+sn(yaw)*8*k,pz-cs(yaw)*8*k); if (r>d) d=r; } d+=60; cam+=(d-cam)/4;
	for (i=0;i<nact;++i) { timer[i]+=11; ax[i]+=vx[i]*3+(sn(timer[i])>>5); ay[i]+=vy[i]*2; az[i]+=vz[i]*2; d=az[i]+100; if (ax[i]>d) vx[i]=-1-(rnd()&3); if (ax[i]<-d) vx[i]=1+(rnd()&3); if (ay[i]>d>>3) vy[i]=-1-(rnd()&1); if (ay[i]<-(d>>1)) vy[i]=1+(rnd()&1); if (az[i]<130) vz[i]=2+(rnd()&3); if (az[i]>1500) vz[i]=-3-(rnd()&3);
		for (k=i+1;k<nact;++k) { d=az[i]-az[k]; if (d>60||d<-60) continue; d=ax[i]-ax[k]; if (d>70||d<-70) continue; d=ay[i]-ay[k]; if (d>50||d<-50||hit[i]||hit[k]) continue; d=vx[i]; vx[i]=vx[k]; vx[k]=d; d=vy[i]; vy[i]=vy[k]; vy[k]=d; hit[i]=hit[k]=10; fx=12; } if (hit[i]) --hit[i]; } }
static void landscape(void) { s32 c,S=sn(yaw),C=cs(yaw); sky_out(0,200,yaw,0);
	for (c=0;c<320;++c) { s32 q=c*2-319,dx=(S*320+C*q)/320,dy=(S*q-C*320)/320; u32 at,x=px+dx,y=pz+dy,sx=dx>>1,sy=dy>>1,i; s32 low=VIEW; u16* to=(u16*)(scr+VIEW*LINE+c*2);
		for (i=0;i<FAR_STEPS;++i) { u32 v; s32 h; if (i==20||i==50||i==80) { sx<<=1; sy<<=1; } at=(y<<2&0x3FE00)|(x>>7&511); v=LAND[at]; h=HORIZON+(((cam-(s32)(v>>8))*(s32)land_steps[i*2])>>8); x+=sx; y+=sy; if (h<low) { v=twice[land_steps[i*2+1]+(v&63)]; if (h<0) h=0; do { to-=LINE/2; *to=v; } while (--low>h); if (!low) break; } } } }
static void flight_out(void) { u32 i,n; landscape(); time_at(2); for (i=0;i<nact;++i) { depth_of[i]=az[i]; order[i]=i; } sort(nact);
	for (n=0;n<nact;++n) { s32 z,x,y,h; u32 b,c; i=order[n]; z=az[i]; h=(s32)20500/z; x=320+ax[i]*276/z; y=HORIZON+ay[i]*276/z; b=vx[i]>1?2:vx[i]<-1?0:1; c=hit[i]&2?4:i&3; thing(x,y+(h>>1),h,SHIP+b*ALL,SHIP_E+b*ROWS*1,SHIP_C+c*64,0); } time_at(3); }

/* RACE: a road that bends, grass and road through pictures seen from the side, point by point */
#define ROADTOP 200
#define CARS 18
#define TREES 40
static s32 pos,bend; static s16 off[200];
static void race_in(void) { u32 i; for (i=0;i<512;++i) twice[i]=ROAD_C[i]*257u; sky_in(SKY_R); clip_top=0; clip_low=400; pos=0; bend=0; nact=CARS+TREES; for (i=0;i<nact;++i) { if (i<CARS) { kind[i]=0; ax[i]=(s32)(rnd()&63)-32; az[i]=i*1024/CARS; vz[i]=5+(rnd()&3); } else { kind[i]=1; ax[i]=(i&1?1:-1)*(s32)(76+(rnd()&63)); az[i]=(i-CARS)*1024/TREES; vz[i]=0; } vx[i]=0; hit[i]=0; timer[i]=rnd(); } }
static void race(void) { u32 i,k; s32 d; pos+=14; bend=(sn(pos>>2)+(sn(pos>>1)>>1))>>2; for (i=0;i<CARS;++i) { az[i]=(az[i]+vz[i])&1023; for (k=0;k<CARS;++k) if (k!=i) { d=(az[k]-az[i])&1023; if (d<24) { d=ax[k]-ax[i]; if (d>-26&&d<26) { ax[i]+=d>0?-3:3; if (!hit[i]) { hit[i]=20; fx=7; } } } } if (ax[i]>46) ax[i]=46; if (ax[i]<-46) ax[i]=-46; if (hit[i]) --hit[i]; } }
static void race_out(void) { u32 i,n; s32 h=0,o=0; u32 far_x=(pos>>3)+(bend>>4),near_x=(pos>>2)+(bend>>2); sky_out(0,120,far_x,24); sky_out(120,80,near_x,144);
	time_at(2); for (i=200;i--;) { h+=bend+(i<107?bend:0); o+=h>>9; off[i]=o/18; }
	for (i=0;i<200;++i) { s32 w=(i+6)*2+(i+6)/3,c=320-off[i],l=c-w,r=c+w,x; u32 z=6400/(i+6),v=(z+pos)*3/2,st=(256u<<16)/(u32)(w*2),u,gs; const u8 *t=ROADTOP_T+(v&63)*256,*g=GRASS_T+(v&63)*128,*m; const u16* mm; u32 far=(z>500?7:z>280?6:z>180?5:z>130?4:z>95?3:z>70?2:z>50?1:0)*64; u8 *d=scr+(ROADTOP+i)*LINE,*e; m=ROAD_C+far; mm=twice+far; gs=st>>1; if (l<0) l=0; if (l>640) l=640; if (r>640) r=640; if (r<l) r=l;
		u=(u32)(0-c)*gs; for (e=d+l,gs*=2;d<e;d+=2,u+=gs) *(u16*)d=mm[g[u>>16&127]]; d=e; u=(u32)(l-(c-w))*st; for (e+=r-l;d<e;++d,u+=st) *d=m[t[u>>16&255]]; if ((r&1)&&r<640) { *d++=m[2]; ++r; } x=r-c; u=(u32)x*(gs/2); for (e+=640-r;d<e;d+=2,u+=gs) *(u16*)d=mm[g[u>>16&127]]; }
	time_at(3); for (i=0;i<nact;++i) { depth_of[i]=(az[i]-pos)&1023; order[i]=i; } sort(nact);
	for (n=0;n<nact;++n) { s32 z,y,x,w; i=order[n]; z=depth_of[i]; if (z<42||z>800) continue; y=6400/z-6; if (y<0) y=0; w=12800/z; x=320-off[y>199?199:y]+ax[i]*w/60; if (kind[i]) x+=ax[i]*w/90; if (kind[i]) thing(x,ROADTOP+y,w*7/10,TREE,TREE_E,TREE_C+(i>>2&1)*64,0); else thing(x,ROADTOP+y,w*21/50,CAR,CAR_E,CAR_C+(1+i%3)*64,0); } thing(320+(sn(step*18)>>4),396,164,CAR,CAR_E,CAR_C,0); time_at(4); }

/* CROWD: animals in front of a garden of 1024 by 512 points that glides both ways, every point drawn anew */
static void crowd_in(void) { u32 i; clip_top=0; clip_low=400; nact=56; for (i=0;i<nact;++i) { ax[i]=((s32)(rnd()%704)-32)<<4; ay[i]=(s32)(rnd()%250)<<4; vx[i]=(s32)(rnd()%120)-60; if (vx[i]>-12&&vx[i]<12) vx[i]=40; vy[i]=0; kind[i]=rnd()&3; timer[i]=rnd()&63; hit[i]=0; } }
static void crowd(void) { u32 i,k; s32 d; for (i=0;i<nact;++i) { ax[i]+=vx[i]; if (ax[i]<-32*16) ax[i]=672*16; if (ax[i]>672*16) ax[i]=-32*16; vy[i]+=12; ay[i]+=vy[i]; d=(300+(s32)kind[i]*20)<<4; if (ay[i]>d) { ay[i]=d; vy[i]=-(s32)(120+(rnd()&127)); } ++timer[i]; if (hit[i]) { --hit[i]; continue; }
		for (k=i+1;k<nact;++k) { d=ax[k]-ax[i]; if (d>560||d<-560) continue; d=ay[k]-ay[i]; if (d>560||d<-560||hit[k]) continue; d=vx[i]; vx[i]=vx[k]; vx[k]=d; vy[i]-=40; hit[i]=hit[k]=24; if (!(rnd()&7)) fx=6; break; } } }
static void crowd_out(void) { u32 i,x=step*4&1020,y=step*2+(sn(step*3)>>2); s32 t; for (i=0;i<400;++i) { const u8* s=GARDEN+((y+i)&511)*1024; u8* d=scr+i*LINE; u32 a=1024-x; if (a>=640) copy(d,s+x,160); else { copy(d,s+x,a>>2); copy(d+a,s,(640-a)>>2); } }
	time_at(2); for (t=0;t<4;++t) for (i=0;i<nact;++i) if (kind[i]==(u32)t) { u32 f=hit[i]>16?1:timer[i]>>2&3; thing(ax[i]>>4,(ay[i]>>4)+64-8,64,CRITTER+f*ALL,CRITTER_E+f*ROWS,CRITTER_C+i%3*64+(hit[i]>20?(3-i%3)*64:0),0); }
	for (i=0;i<10;++i) { u32 f=(step>>1)+i&3; thing((s32)((step*5+i*173)%704)-32,60+i*32+(sn(step*12+i*160)>>4),48,GEM+f*ALL,GEM_E+f*ROWS,GEM_C,0); } time_at(3); }

/* BATTLE: through a maze with walls, floor and ceiling, point by point */
#define RAYS 320
#define ROBOTS 28
static u16 depth[RAYS]; static s16 rayang[RAYS],fish[RAYS];
#define wall(x,y) MAZE[((y)>>8<<4|(x)>>8)&255]
static void battle_in(void) { u32 k; for (k=0;k<1024;++k) twice[k]=WALL_C[k]*257u; clip_top=0; clip_low=VIEW; limits=depth; for (k=0;k<RAYS;++k) { rayang[k]=((s32)k*2-RAYS+1)*85/320; fish[k]=cs(rayang[k]); }
	px=0x180; pz=0x180; yaw=256; turn=0; nact=ROBOTS+16; for (k=0;k<nact;++k) { hit[k]=timer[k]=0; vx[k]=vy[k]=0; kind[k]=0; if (k<ROBOTS) { s32 x,y; do { x=rnd()&15; y=rnd()&15; } while (MAZE[y<<4|x]||x+y<5); ax[k]=x<<8|128; az[k]=y<<8|128; timer[k]=(rnd()&3)<<8; } } }
static u32 go(s32* x,s32* y,s32 a,u32 sh) { s32 m=70,dx=cs(a)>>sh,dy=sn(a)>>sh,n; u32 t=0; n=*x+dx+(dx>2?m:dx<-2?-m:0); if (wall(n,*y)) t=1; else *x+=dx; n=*y+dy+(dy>2?m:dy<-2?-m:0); if (wall(*x,n)) t=1; else *y+=dy; return t; }
static void battle(void) { u32 i,k; s32 d; if (turn) { --turn; yaw=(yaw+24)&1023; if (!turn) yaw=(yaw+32)&0x300; } else if (go(&px,&pz,yaw,2)) { yaw=(yaw+128)&0x300; turn=wall(px+sn(yaw),pz-cs(yaw))?11:32; if (!wall(px-sn(yaw),pz+cs(yaw))) turn=11; yaw&=0x300; }
	for (i=0;i<nact;++i) { if (i<ROBOTS) { if (go(&ax[i],&az[i],timer[i],3)) timer[i]=(rnd()&3)<<8; if (hit[i]) { --hit[i]; continue; } d=ax[i]-px; if (d>700||d<-700) continue; d=az[i]-pz; if (d>700||d<-700) continue; hit[i]=25; fx=16; for (k=ROBOTS;k<nact;++k) if (!timer[k]) { ax[k]=ax[i]; az[k]=az[i]; vx[k]=(s32)(rnd()&127)-64; vy[k]=(s32)(rnd()&127)-64; timer[k]=12+(rnd()&7); kind[k]=rnd()&63; if ((rnd()&255)<30) break; } }
		else if (timer[i]) { --timer[i]; ax[i]+=vx[i]; az[i]+=vy[i]; if (wall(ax[i],az[i])) { vx[i]=-vx[i]; vy[i]=-vy[i]; } } } }
static void battle_out(void) { static struct { const u8* tex; s32 h; const u16* light; } cols[RAYS]; s32 small=VIEW; u32 i,j,n=0,r; s32 S=sn(yaw),C=cs(yaw); for (r=0;r<RAYS;++r) { s32 a=yaw+rayang[r],dx=cs(a),dy=sn(a),mx=px>>8,my=pz>>8,sx,sy,side=0,d,u,w; u32 ix,iy,tx,ty; ix=dx?65536/(dx<0?-dx:dx):0x100000; iy=dy?65536/(dy<0?-dy:dy):0x100000; if (dx<0) { sx=-1; tx=(px&255)*ix>>8; } else { sx=1; tx=(256-(px&255))*ix>>8; } if (dy<0) { sy=-1; ty=(pz&255)*iy>>8; } else { sy=1; ty=(256-(pz&255))*iy>>8; }
		for (;;) { if (tx<ty) { d=tx; tx+=ix; mx+=sx; side=0; } else { d=ty; ty+=iy; my+=sy; side=1; } if ((w=MAZE[(my<<4|mx)&255])) break; }
		u=side?px+(d*dx>>8):pz+(d*dy>>8); u=(u&255)>>1; d=d*fish[r]>>8; if (d<24) d=24; depth[r]=d+20; a=(d>>9)+side*2; cols[r].tex=WALLS+((w-1)<<14)+(u<<7); cols[r].h=(374<<8)/d; cols[r].light=twice+(a>7?7:a)*128; if (cols[r].h<small) small=cols[r].h; }
	time_at(2); /* floor and ceiling as far as a wall may leave them free, two points at a time */
	for (i=VIEW/2+(small>>1);i<VIEW;++i) { s32 z=(374*128)/((s32)i-VIEW/2+1),a=z>>9,x0,y0,dx,dy; const u16* m=twice+(a>7?7:a)*128; u16 *f=(u16*)(scr+i*LINE),*g=(u16*)(scr+(VIEW-1-i)*LINE); /* 85 of 1024 parts of a turn to each side of the middle: 0.57 of the depth */
		dx=-S*z*37/64/160; dy=C*z*37/64/160; x0=(px<<8)+C*z-dx*160; y0=(pz<<8)+S*z-dy*160; for (r=0;r<RAYS;++r) { u32 k=((u32)y0>>10&63)<<6|((u32)x0>>10&63); f[r]=m[FLOOR_T[k]]; g[r]=m[CEIL_T[k]]; x0+=dx; y0+=dy; } }
	time_at(3); for (r=0;r<RAYS;++r) { s32 h=cols[r].h,c=h,y=0; u32 st=(128u<<16)/(u32)h,v=st>>1; const u8* t=cols[r].tex; const u16* m=cols[r].light; u16* d; if (h>VIEW) { v+=(u32)(h-VIEW)/2*st; c=VIEW; } else y=(VIEW-h)>>1; d=(u16*)(scr+y*LINE)+r; for (;c;--c,d+=LINE/2,v+=st) *d=m[t[v>>16]]; }
	time_at(4); for (i=0;i<nact;++i) { s32 x,y,z; if (i>=ROBOTS&&!timer[i]) continue; x=ax[i]-px; y=az[i]-pz; z=(x*C+y*S)>>8; if (z<(i<ROBOTS?240:120)) continue; depth_of[i]=z; vz[i]=(y*C-x*S)>>8; order[n++]=i; } sort(n);
	for (j=0;j<n;++j) { s32 z,x; i=order[j]; z=depth_of[i]; x=320+vz[i]*277/z; if (i<ROBOTS) thing(x,VIEW/2+(187<<8)/z,75000/z,ROBOT,ROBOT_E,ROBOT_C+(hit[i]>20&&hit[i]&2?64:0),z); else thing(x,VIEW/2+(s32)(32-(s32)kind[i])*450/z+4000/z,8000/z>56?56:8000/z,SPARK,SPARK_E,SPARK_C,z); } time_at(5); }

/* ---- pages */
static void text(u32 x,u32 y,const char* t,u32 col) { words(64+x*16,y*16,t,col,2); }
static void number(u32 x,u32 y,u32 v,u32 point) { char b[12]; u32 n=11,k=0; b[11]=0; do { b[--n]='0'+v%10; v/=10; if (++k==point) b[--n]='.'; } while (v||k<=point); text(x-(11-n),y,b+n,WHITE); }
static void hex(u32 x,u32 y,u32 v) { char b[9]; u32 i=8; b[8]=0; while (i) { b[--i]="0123456789ABCDEF"[v&15]; v>>=4; } text(x,y,b,WHITE); }
static void big(u32 y,const char* t) { u32 n=0; while (t[n]) ++n; words(320-n*16,y*16,t,GOLD,4); }
static void blank(void) { u32 q=now(); while (now()==q); dark(); fill(PAGE(0),0,64000); fill(PAGE(1),0,64000); }
static void page(void) { blank(); out(0xA4,0); back=1; scr=PAGE(0); }
static u32 check,fps[4],low[4];
static void scene(u32 n) { static const u8* const PAL[4]={FLIGHT_P,RACE_P,CROWD_P,BATTLE_P}; u32 start=now(),from,last,worst=HZ10/TICKS[n],i=0,t,f,shown=0,group=56/TICKS[n]+(TICKS[n]>4?56/TICKS[n]:0); blank(); rs=n*7919+1; step=0; if (n==0) flight_in(); else if (n==1) race_in(); else if (n==2) crowd_in(); else battle_in();
	while (now()-start<SETUP); from=last=now(); start=last-SETUP;
	for (;step<STEPS[n];++step) { scr=PAGE(back);
#ifdef TIME
		time_at(0);
#endif
		if (n==0) { flight(); time_at(1); flight_out(); } else if (n==1) { race(); time_at(1); race_out(); } else if (n==2) { crowd(); time_at(1); crowd_out(); } else { battle(); time_at(1); battle_out(); } hud(n);
#ifdef TIME
		time_at(7); if (step==STEPS[n]-1) { page(); for (i=1;i<8;++i) { number(14,2+i*2,spent[i]/STEPS[n]*100/PERIOD,2); number(24,2+i*2,most[i]*100/PERIOD,2); } colours(PAGE_P); for (;;); }
#endif
		while (now()-last<TICKS[n]-1u); flip_wanted=1; while (flip_wanted); back^=1; last=now(); if (!shown) { shown=1; colours(PAL[n]); } if (++i==group) { t=last-from; f=HZ10*group/(t?t:1); if (step>=group*2&&f<worst) worst=f; from=last; i=0; } }
	t=now()-start-SETUP; fps[n]=(u32)STEPS[n]*HZ10/t; if (fps[n]>(u32)HZ10/TICKS[n]) fps[n]=HZ10/TICKS[n]; low[n]=worst; for (i=0;i<nact;++i) { check=(check<<5|check>>27)^(u32)ax[i]; check=check*31+(u32)ay[i]+(u32)az[i]; check=(check<<7|check>>25)+(u32)vx[i]+timer[i]; } check+=px; check^=(u32)pz<<8;
	while (now()-start<SLOT); }
static void title(void) { page(); big(2,"PC-9821"); big(5,"BENCHMARK"); text(2,9,"FOUR SCENES, 11 SECONDS",WHITE); text(2,11,"EACH. IT PLAYS BY ITSELF,",WHITE); text(2,13,"NOTHING TO PRESS.",WHITE); text(2,16,"TAKE THE TIME WITH A WATCH",SKYBLUE); text(2,18,"FROM THE FIRST SCENE TO THE",SKYBLUE); text(2,20,"RESULTS.",SKYBLUE); text(2,23,"VERSION",GREY); number(11,23,VERSION,0); colours(PAGE_P); }
static void result(void) { u32 i; __asm__ volatile("cli"); sound_off(); __asm__ volatile("sti"); page(); big(1,"RESULTS"); text(2,4,"SCENE     GAME FPS  LOWEST",GREY); for (i=0;i<4;++i) { text(2,6+i*2,NAME[i],WHITE); number(20,6+i*2,fps[i],1); number(28,6+i*2,low[i],1); } text(2,14,"SCORE = 44000 / SECONDS FROM",SKYBLUE); text(2,16,"THE FIRST SCENE TO THIS PAGE",SKYBLUE); text(2,18,"SAME RUN CHECK",WHITE); hex(17,18,check); text(2,20,check==EXPECT?"AS IT SHOULD BE":"DIFFERENT FROM VERSION 1!",check==EXPECT?2:1); text(2,23,"VERSION",GREY); number(11,23,VERSION,0); colours(PAGE_P); for (;;); }
int main(void) { u32 i; out(0x6A,1); out(0x6A,7); out(0x6A,0x21); out(0x6A,6); *(volatile u16*)0xE0100=0; *(volatile u16*)0xE0102=1; dark(); fill(PAGE(0),0,64000); fill(PAGE(1),0,64000); out(0xA4,0); out(0xA2,0x0D);
#ifdef TIME
	out(0x77,0x34); out(0x71,0); out(0x71,0);
#endif
	sound_on(); irq_on(); title(); i=now(); if (PART>=0) for (;;) scene(PART); while (now()-i<226); for (i=0;i<4;++i) scene(i); result(); return 0; }
