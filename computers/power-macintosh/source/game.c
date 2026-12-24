/* Power Macintosh Benchmark: four scenes that always play the same, for Macintosh computers with a PowerPC and Open Firmware (New World). Open Firmware loads it from the disc and says where the picture is; from then on the processor does everything alone. No part of Mac OS is needed or used */
#ifndef PART
#define PART -1
#endif
#define VERSION 1
#ifndef EXPECT
#define EXPECT 0x4774CA13u
#endif
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned int u32; typedef int s32; typedef unsigned long long u64;
#include "assets.h"
#define RATE 30 /* steps a second in every scene */
#define STEPS 330
void* memcpy(void* d,const void* s,unsigned long n) { u8* a=d; const u8* b=s; while (n--) *a++=*b++; return d; }
void* memset(void* d,int c,unsigned long n) { u8* a=d; while (n--) *a++=c; return d; }
static inline void fill(u32* d,u32 v,u32 n) { while (n--) *d++=v; }
#define sn(a) ((s32)SINE[(a)&1023])
#define cs(a) ((s32)SINE[((a)+256)&1023])
static u32 rs; static u32 rnd(void) { rs=rs*1664525+1013904223; return rs>>16&0x7FFF; }

/* ---- the clock in the processor, its speed is known to Open Firmware */
static u32 clock_hz; static u64 now(void) { u32 a,b,c; do { __asm__ volatile("mftbu %0; mftb %1; mftbu %2":"=r"(a),"=r"(b),"=r"(c)); } while (a!=c); return (u64)a<<32|b; }
static u32 divide(u64 a,u32 b) { u64 r=0; u32 q=0,i; for (i=0;i<64;++i) { r=r<<1|a>>63; a<<=1; q<<=1; if (r>=b) { r-=b; q|=1; } } return q; }

/* ---- Open Firmware */
extern int firmware(void*); static const u8 *screen; static u32 sw,sh,sd,sl;
static u32 ask(const char* what,u32 in,u32 out,u32 a,u32 b,u32 c,u32 d) { u32 l[12]={(u32)what,in,out,a,b,c,d,0,0,0,0,0}; if (in>4) l[7]=0; if (firmware(l)==-1) return ~0u; return l[3+in]; }
static u32 property(u32 node,const char* name,u32 other) { u32 v[8]={0}; u32 n=ask("getprop",4,1,node,(u32)name,(u32)v,32); return n==~0u||n<4?other:v[0]; }
static void find_screen(void) { u32 n=ask("finddevice",1,1,(u32)"screen",0,0,0),cpu,i; if (n==~0u) n=ask("finddevice",1,1,(u32)"/screen",0,0,0); if (n==~0u) { u32 h=property(ask("finddevice",1,1,(u32)"/chosen",0,0,0),"stdout",0); n=ask("instance-to-package",1,1,h,0,0,0); }
	sw=property(n,"width",0); sh=property(n,"height",0); sd=property(n,"depth",8); if (sd==15||sd==24) sd=sd==15?16:32; sl=property(n,"linebytes",sw*sd/8); screen=(u8*)property(n,"address",0); if (!screen) screen=(u8*)property(n,"assigned-addresses",0);
	cpu=ask("finddevice",1,1,(u32)"/cpus/@0",0,0,0); if (cpu==~0u) cpu=ask("child",1,1,ask("finddevice",1,1,(u32)"/cpus",0,0,0),0,0,0); clock_hz=property(cpu,"timebase-frequency",25000000);
	if (sd==8) { u32 h=ask("open",1,1,(u32)"screen",0,0,0); if (h!=~0u&&h) for (i=0;i<216;++i) { u32 l[12]={(u32)"call-method",6,1,(u32)"color!",h,1+i,i%6*51,i/6%6*51,i/36*51,0,0,0}; firmware(l); } } }

/* ---- picture: 640 by 480 in real colours, drawn in memory and then sent to the screen */
#define LINE 640
#define HIGH 480
static u32 buffer[LINE*HIGH] __attribute__((aligned(32))); static u32 *scr=buffer;
static void show(void) { u32 x,y,ox=(sw-640)/2,oy=(sh-480)/2; const u32* s=buffer; for (y=0;y<HIGH;++y) { u8* q=(u8*)screen+(oy+y)*sl; if (sd==32) { volatile u32* d=(u32*)q+ox; for (x=0;x<640;x+=4,d+=4,s+=4) { d[0]=s[0]; d[1]=s[1]; d[2]=s[2]; d[3]=s[3]; } } else if (sd==16) { volatile u32* d=(u32*)((u16*)q+ox); for (x=0;x<640;x+=2,s+=2) { u32 a=s[0],b=s[1]; *d++=((a>>9&0x7C00)|(a>>6&0x3E0)|(a>>3&31))<<16|(b>>9&0x7C00)|(b>>6&0x3E0)|(b>>3&31); } } else { volatile u8* d=q+ox; for (x=0;x<640;++x) { u32 a=*s++; *d++=1+((a>>16)*6>>8)*36+((a>>8&255)*6>>8)*6+((a&255)*6>>8); } } } }
static s32 clip_top,clip_low; static const s32* limits; /* for the maze: how far each column is free */
/* a thing of h lines standing on y in the middle of x: scaled from the nearest larger one of its three sizes. half: half of what's behind it shines through */
static void thing(s32 x,s32 y,s32 h,const u8* img,const u8* ext,const u32* map,s32 z,u32 half) { s32 n=128,j,top=y-h,left=x-(h>>1),end=y>clip_low?clip_low:y; u32 st,inv,v; if (h<2||left>=640||left+h<=0) return; if (h<=64) { img+=16384; ext+=256; n=64; if (h<=32) { img+=4096; ext+=128; n=32; } }
	st=((u32)n<<16)/h; inv=((u32)h<<16)/n; j=top<clip_top?clip_top-top:0; v=st*j+(st>>1);
	for (j+=top;j<end;++j,v+=st) { const u8 *e=ext+(v>>16)*2,*s=img+(v>>16)*n; s32 a=(e[0]*inv+0x8000)>>16,b=(e[1]*inv+0x7FFF)>>16; u32 u,*d,*q; if (left+a<0) a=-left; if (left+b>640) b=640-left; if (a>=b) continue; u=a*st+(st>>1); d=scr+j*LINE+left+a; q=d+(b-a);
		if (z) { const s32* l=limits+left+a; for (;d<q;++d,++l,u+=st) { u32 k=s[u>>16]; if (k&&*l>z) *d=half?(map[k]>>1&0x7F7F7F)+(*d>>1&0x7F7F7F):map[k]; } }
		else if (half) for (;d<q;++d,u+=st) { u32 k=s[u>>16]; if (k) *d=(map[k]>>1&0x7F7F7F)+(*d>>1&0x7F7F7F); }
		else for (;d<q;++d,u+=st) { u32 k=s[u>>16]; if (k) *d=map[k]; } } }
#define ALL 21504
#define ROWS 448

/* ---- letters, 16 by 16 or larger */
#define WHITE 0xFFFFFF
#define DARK 0x101828
#define GOLD 0xFFD040
#define SKYBLUE 0x50D0FF
#define GREY 0x90A0B0
#define SLATE 0x404858
#define RED 0xFF6050
#define GREEN 0x60E080
static void letter(s32 x,s32 y,u32 c,u32 col,u32 k) { const u8* s=LETTERS+(c-32)*8; u32 i,j,a,b; for (i=0;i<8;++i) for (j=0;j<8;++j) if (s[i]>>j&1) for (a=0;a<k;++a) for (b=0;b<k;++b) scr[(y+i*k+a)*LINE+x+j*k+b]=col; }
static void words(s32 x,s32 y,const char* t,u32 col,u32 k) { for (;*t;++t,x+=8*k) letter(x,y,*t,col,k); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};

/* ---- the players */
#define MAX 420
static s32 ax[MAX],ay[MAX],az[MAX],vx[MAX],vy[MAX],vz[MAX]; static u32 kind[MAX],timer[MAX],hit[MAX],nact; static s32 px,pz,yaw; static u32 step,turn;
static s32 depth_of[MAX]; static u32 order[MAX];
static void sort(u32 n) { static const u8 GAP[5]={57,23,10,4,1}; u32 g,i,j; for (g=0;g<5;++g) { u32 h=GAP[g]; for (i=h;i<n;++i) { u32 o=order[i]; s32 k=depth_of[o]; for (j=i;j>=h&&depth_of[order[j-h]]<k;j-=h) order[j]=order[j-h]; order[j]=o; } } }

/* a colour between two, f of 32 parts of the way; one between four */
static inline u32 mix(u32 a,u32 b,u32 f) { u32 p=a&0xFF00FF,q=a&0xFF00; return ((p+((((b&0xFF00FF)-p)*f)>>5))&0xFF00FF)|((q+((((b&0xFF00)-q)*f)>>5))&0xFF00); }
#define HAZE 0xB0C8E2
/* the scene's name and how far it is */
static void box(u32 x,u32 y,u32 w,u32 h,u32 c) { for (;h;--h,++y) fill(scr+y*LINE+x,c,w); }
static void hud(u32 n) { u32 i,g=step*11/STEPS; box(16,446,112,24,DARK); words(24,450,NAME[n],WHITE,2); box(496,446,132,24,DARK); for (i=0;i<11;++i) box(500+i*12,452,8,12,i<g?GOLD:SLATE); }

/* FLIGHT: over mountains and lakes, drawn from a map of heights, a column at a time */
#define HORIZON 190
#define FAR_STEPS 160
static u32 sky[1024*224]; static s32 cam;
static void sky_in(void) { u32 i; for (i=0;i<1024*224;++i) sky[i]=SKY_C[SKY[i]]; }
static void sky_out(u32 y,u32 n,u32 x,u32 from) { for (;n;--n,++y,++from) { const u32* s=sky+from*1024; u32 *d=scr+y*LINE,i; for (i=0;i<640;++i) d[i]=s[(x+i)&1023]; } }
static s32 ground(s32 x,s32 y) { return LAND[(y>>7&511)<<9|(x>>7&511)]>>8; }
static void flight_in(void) { u32 i; sky_in(); clip_top=0; clip_low=HIGH; px=40<<8; pz=200<<8; yaw=0; cam=150;
	nact=240; for (i=0;i<nact;++i) { ax[i]=(s32)(rnd()%2400)-1200; ay[i]=(s32)(rnd()%500)-300; az[i]=160+rnd()%1700; vx[i]=(s32)(rnd()%9)-4; vy[i]=(s32)(rnd()%5)-2; vz[i]=(s32)(rnd()%13)-6; timer[i]=rnd(); hit[i]=0; } }
static void flight(void) { u32 i,k; s32 d,r; yaw+=sn(step*4)>>6; px+=sn(yaw)*3/2; pz-=cs(yaw)*3/2; d=ground(px,pz); for (k=1;k<5;++k) { r=ground(px+sn(yaw)*8*k,pz-cs(yaw)*8*k); if (r>d) d=r; } d+=60; cam+=(d-cam)/8;
	for (i=0;i<nact;++i) { timer[i]+=3; ax[i]+=vx[i]+(sn(timer[i])>>7); ay[i]+=vy[i]; az[i]+=vz[i]; d=az[i]+100; if (ax[i]>d) vx[i]=-1-(rnd()&3); if (ax[i]<-d) vx[i]=1+(rnd()&3); if (ay[i]>d>>3) vy[i]=-1-(rnd()&1); if (ay[i]<-(d>>1)) vy[i]=1+(rnd()&1); if (az[i]<170) vz[i]=2+(rnd()&3); if (az[i]>1860) vz[i]=-3-(rnd()&3);
		for (k=i+1;k<nact;++k) { d=az[i]-az[k]; if (d>40||d<-40) continue; d=ax[i]-ax[k]; if (d>50||d<-50) continue; d=ay[i]-ay[k]; if (d>40||d<-40||hit[i]||hit[k]) continue; d=vx[i]; vx[i]=vx[k]; vx[k]=d; d=vy[i]; vy[i]=vy[k]; vy[k]=d; hit[i]=hit[k]=24; } if (hit[i]) --hit[i]; } }
/* 16 columns at a time stand upright side by side here first: that's kinder to the processor's caches */
static u32 upright[16][HIGH]; static s32 top_of[16];
static void lay_down(u32 c,u32 n) { s32 y,low=HIGH; u32 k; for (k=0;k<n;++k) if (top_of[k]<low) low=top_of[k]; for (y=low;y<HIGH;++y) { u32* d=scr+y*LINE+c; for (k=0;k<n;++k) if (y>=top_of[k]) d[k]=upright[k][y]; } }
static void landscape(void) { s32 c,S=sn(yaw)*256,C=cs(yaw)*256; sky_out(0,224,yaw&1023,0);
	for (c=0;c<640;++c) { s32 q=c*2-639,dx=(S+C/640*q)/8,dy=(S/640*q-C)/8; u32 at,x=(px<<8)+dx*8,y=(pz<<8)+dy*8,sx=dx*3,sy=dy*3,i; s32 low=HIGH; u32* to=upright[c&15];
		for (i=0;i<80;++i) { u32 a,b,d,e,fx=x>>10&31,fy=y>>10&31; s32 h; const u32* l=LAND_C+land_steps[i*2+1]; if (i==40) { sx<<=1; sy<<=1; } at=y>>6&0x3FE00; b=(x>>15)+1&511; a=LAND[at|(x>>15&511)]; d=(at+512)&0x3FE00; e=LAND[d|b]; b=LAND[at|b]; d=LAND[d|(x>>15&511)]; h=((a>>8)*32+((b>>8)-(a>>8))*fx)*(32-fy)+((d>>8)*32+((e>>8)-(d>>8))*fx)*fy; h=HORIZON+(((cam*16-(h>>6))*(s32)land_steps[i*2])>>12); x+=sx; y+=sy; if (h<low) { a=mix(mix(l[a&63],l[b&63],fx),mix(l[d&63],l[e&63],fx),fy); if (h<0) h=0; do to[--low]=a; while (low>h); if (!low) break; } }
		if (low) for (;i<FAR_STEPS;++i) { u32 v; s32 h; if (i==80||i==120) { sx<<=1; sy<<=1; } at=(y>>6&0x3FE00)|(x>>15&511); v=LAND[at]; h=HORIZON+(((cam-(s32)(v>>8))*(s32)land_steps[i*2])>>8); x+=sx; y+=sy; if (h<low) { v=LAND_C[land_steps[i*2+1]+(v&63)]; if (h<0) h=0; do to[--low]=v; while (low>h); if (!low) break; } }
		top_of[c&15]=low; if ((c&15)==15) lay_down(c-15,16); } }
static void flight_out(void) { u32 i,n; landscape(); for (i=0;i<nact;++i) { depth_of[i]=az[i]; order[i]=i; } sort(nact);
	for (n=0;n<nact;++n) { s32 z,x,y,h; u32 b,c; i=order[n]; z=az[i]; h=(s32)20500/z; x=320+ax[i]*276/z; y=HORIZON+ay[i]*276/z; b=vx[i]>1?2:vx[i]<-1?0:1; c=hit[i]&4?4:i&3; thing(x,y+(h>>1),h,SHIP+b*ALL,SHIP_E+b*ROWS,SHIP_C+c*256,0,0); } }

/* RACE: a road that bends, grass and road through pictures seen from the side, point by point */
#define ROADTOP 200
#define ROADROWS 280
#define CARS 24
#define TREES 60
static s32 pos,bend; static s16 off[ROADROWS];
static u32 road[64*256],grass[64*128];
static void race_in(void) { u32 i; sky_in(); for (i=0;i<64*256;++i) road[i]=ROAD_C[ROADTOP_T[i]]; for (i=0;i<64*128;++i) grass[i]=ROAD_C[GRASS_T[i]]; clip_top=0; clip_low=HIGH; pos=0; bend=0; nact=CARS+TREES; for (i=0;i<nact;++i) { if (i<CARS) { kind[i]=0; ax[i]=((s32)(rnd()&63)-32)*4; az[i]=i*4096/CARS; vz[i]=6+(rnd()&3); } else { kind[i]=1; ax[i]=(i&1?1:-1)*(s32)(76+(rnd()&63))*4; az[i]=(i-CARS)*4096/TREES; vz[i]=0; } vx[i]=0; hit[i]=0; timer[i]=rnd(); } }
static void race(void) { u32 i,k; s32 d; pos+=16; bend=(sn(pos>>4)+(sn(pos>>3)>>1))>>2; for (i=0;i<CARS;++i) { az[i]=(az[i]+vz[i])&4095; for (k=0;k<CARS;++k) if (k!=i) { d=(az[k]-az[i])&4095; if (d<96) { d=ax[k]-ax[i]; if (d>-104&&d<104) { ax[i]+=d>0?-3:3; if (!hit[i]) hit[i]=60; } } } if (ax[i]>184) ax[i]=184; if (ax[i]<-184) ax[i]=-184; if (hit[i]) --hit[i]; } }
static void race_out(void) { u32 i,n; s32 h=0,o=0; sky_out(0,120,(pos>>5)+(bend>>4),24); sky_out(120,80,(pos>>4)+(bend>>2),144); for (i=ROADROWS;i--;) { h+=bend+(i<150?bend:0); o+=h>>9; off[i]=o/35; }
	for (i=0;i<ROADROWS;++i) { s32 w=(i+8)*3/2,c=320-off[i],l=c-w,r=c+w; u32 z4=35840/(i+8),v=(z4+pos)*96,st=(256u<<16)/(u32)(w*2),u,gs=st>>1,fv=v>>3&31,far=z4/72,k; const u32 *t=road+(v>>8&63)*256,*t2=road+((v>>8)+1&63)*256,*g=grass+(v>>8&63)*128,*g2=grass+((v>>8)+1&63)*128; u32 *d=scr+(ROADTOP+i)*LINE,*e; far=far>31?25:far*25/31; if (l<0) l=0; if (l>640) l=640; if (r>640) r=640; if (r<l) r=l;
#define POINTS(T,T2,m,s) for (;d<e;++d,u+=s) { u32 a=u>>16&m,b=a+1&m,f=u>>11&31; k=mix(mix(T[a],T[b],f),mix(T2[a],T2[b],f),fv); *d=mix(k,HAZE,far); }
		u=(u32)(0-c)*gs; e=d+l; POINTS(g,g2,127,gs) u=(u32)(l-(c-w))*st; e+=r-l; POINTS(t,t2,255,st) u=(u32)(r-c)*gs; e+=640-r; POINTS(g,g2,127,gs) }
	for (i=0;i<nact;++i) { depth_of[i]=(az[i]-pos)&4095; order[i]=i; } sort(nact);
	for (n=0;n<nact;++n) { s32 z,y,x,w; i=order[n]; z=depth_of[i]; if (z<160||z>3400) continue; y=35840/z-8; if (y<0) y=0; w=53760/z; x=320-off[y>279?279:y]+ax[i]*w/240; if (kind[i]) x+=ax[i]*w/360; if (kind[i]) thing(x,ROADTOP+y,w*7/10,TREE,TREE_E,TREE_C+(i>>2&1)*256,0,0); else thing(x,ROADTOP+y,w*21/50,CAR,CAR_E,CAR_C+(1+i%3)*256,0,0); } thing(320+(sn(step*5)>>4),476,170,CAR,CAR_E,CAR_C,0,0); }

/* CROWD: animals in front of a garden of 1024 by 512 points that glides both ways, every point drawn anew */
static void crowd_in(void) { u32 i; clip_top=0; clip_low=HIGH; nact=420; for (i=0;i<nact;++i) { ax[i]=((s32)(rnd()%704)-32)<<4; ay[i]=(s32)(rnd()%250)<<4; vx[i]=(s32)(rnd()%48)-24; if (vx[i]>-6&&vx[i]<6) vx[i]=16; vy[i]=0; kind[i]=rnd()&3; timer[i]=rnd()&63; hit[i]=0; } }
static void crowd(void) { u32 i,k; s32 d; for (i=0;i<nact;++i) { ax[i]+=vx[i]; if (ax[i]<-32*16) ax[i]=672*16; if (ax[i]>672*16) ax[i]=-32*16; vy[i]+=2; ay[i]+=vy[i]; d=(340+(s32)kind[i]*26)<<4; if (ay[i]>d) { ay[i]=d; vy[i]=-(s32)(64+(rnd()&63)); } ++timer[i]; if (hit[i]) { --hit[i]; continue; }
		for (k=i+1;k<nact;++k) { d=ax[k]-ax[i]; if (d>400||d<-400) continue; d=ay[k]-ay[i]; if (d>400||d<-400||hit[k]) continue; d=vx[i]; vx[i]=vx[k]; vx[k]=d; vy[i]-=12; hit[i]=hit[k]=60; break; } } }
static void crowd_out(void) { u32 i,x=step*2,y=step+(sn(step)>>2); s32 t; for (i=0;i<HIGH;++i) { const u8* s=GARDEN+((y+i)&511)*1024; u32 *d=scr+i*LINE,k; for (k=0;k<640;++k) d[k]=GARDEN_C[s[(x+k)&1023]]; }
	for (t=0;t<4;++t) for (i=0;i<nact;++i) if (kind[i]==(u32)t) { u32 f=hit[i]>40?1:timer[i]>>3&3,h=52+t*8; thing(ax[i]>>4,(ay[i]>>4)+h-4,h,CRITTER+f*ALL,CRITTER_E+f*ROWS,CRITTER_C+i%3*256+(hit[i]>50?(3-i%3)*256:0),0,0); }
	for (i=0;i<60;++i) { u32 f=((step>>3)+i)&3; thing((s32)((step*2+i*173)%736)-48,80+i*61%400+(sn(step*4+i*160)>>4),72,GEM+f*ALL,GEM_E+f*ROWS,GEM_C,0,1); } }

/* BATTLE: through a maze with walls, floor and ceiling, point by point */
#define RAYS 640
#define ROBOTS 60
static s32 depth[RAYS];
#define wall(x,y) MAZE[((y)>>8<<4|(x)>>8)&255]
static void battle_in(void) { u32 k; clip_top=0; clip_low=HIGH; limits=depth; for (k=0;k<65536;++k) sky[k]=WALL_C[WALLS[k]]; for (k=0;k<4096;++k) { sky[65536+k]=WALL_C[FLOOR_T[k]]; sky[69632+k]=WALL_C[CEIL_T[k]]; }
	px=0x180; pz=0x180; yaw=256; turn=0; nact=ROBOTS+80; for (k=0;k<nact;++k) { hit[k]=timer[k]=0; vx[k]=vy[k]=0; kind[k]=0; if (k<ROBOTS) { s32 x,y; do { x=rnd()&15; y=rnd()&15; } while (MAZE[y<<4|x]||x+y<5); ax[k]=x<<8|128; az[k]=y<<8|128; timer[k]=(rnd()&3)<<8; } } }
static u32 go(s32* x,s32* y,s32 a,u32 sh) { s32 m=70,dx=cs(a)>>sh,dy=sn(a)>>sh,n; u32 t=0; n=*x+dx+(dx>2?m:dx<-2?-m:0); if (wall(n,*y)) t=1; else *x+=dx; n=*y+dy+(dy>2?m:dy<-2?-m:0); if (wall(*x,n)) t=1; else *y+=dy; return t; }
static void battle(void) { u32 i,k; s32 d; if (turn) { --turn; yaw=(yaw+8)&1023; if (!turn) yaw=(yaw+32)&0x300; } else if (go(&px,&pz,yaw,4)) { yaw=(yaw+128)&0x300; turn=wall(px+sn(yaw),pz-cs(yaw))?32:96; if (!wall(px-sn(yaw),pz+cs(yaw))) turn=32; yaw&=0x300; }
	for (i=0;i<nact;++i) { if (i<ROBOTS) { if (go(&ax[i],&az[i],timer[i],5)) timer[i]=(rnd()&3)<<8; if (hit[i]) { --hit[i]; continue; } d=ax[i]-px; if (d>700||d<-700) continue; d=az[i]-pz; if (d>700||d<-700) continue; hit[i]=90; for (k=ROBOTS;k<nact;++k) if (!timer[k]) { ax[k]=ax[i]; az[k]=az[i]; vx[k]=(s32)(rnd()&31)-16; vy[k]=(s32)(rnd()&31)-16; timer[k]=40+(rnd()&31); kind[k]=rnd()&63; if ((rnd()&255)<30) break; } }
		else if (timer[i]) { --timer[i]; ax[i]+=vx[i]; az[i]+=vy[i]; if (wall(ax[i],az[i])) { vx[i]=-vx[i]; vy[i]=-vy[i]; } } } }
static void battle_out(void) { static struct { const u32 *tex,*tex2; s32 h; u32 light,part; } cols[RAYS]; s32 small=HIGH; u32 i,j,n=0,r; s32 S=sn(yaw),C=cs(yaw);
	/* each ray is one deep and up to 0.578 to the side; 16384 is one here, 4096 the width of a field of the maze */
	for (r=0;r<RAYS;++r) { s32 q=(s32)r*2-639,dx=C*64-S*q*37/640,dy=S*64+C*q*37/640,mx=px>>8,my=pz>>8,sx,sy,side=0,d,u,w; u32 ix,iy,tx,ty,l; l=dx<0?-dx:dx; ix=l<64?1<<20:(1u<<26)/l; l=dy<0?-dy:dy; iy=l<64?1<<20:(1u<<26)/l; if (dx<0) { sx=-1; tx=(px&255)*ix>>8; } else { sx=1; tx=(256-(px&255))*ix>>8; } if (dy<0) { sy=-1; ty=(pz&255)*iy>>8; } else { sy=1; ty=(256-(pz&255))*iy>>8; }
		for (;;) { if (tx<ty) { d=tx; tx+=ix; mx+=sx; side=0; } else { d=ty; ty+=iy; my+=sy; side=1; } if ((w=MAZE[(my<<4|mx)&255])) break; }
		u=side?px*2+(s32)((long long)d*dx>>17):pz*2+(s32)((long long)d*dy>>17); cols[r].part=(u&3)*8; u=(u&511)>>2; if (d<384) d=384; depth[r]=(d>>4)+20; w=((w-1)<<14)+(u<<7); cols[r].tex=sky+w; cols[r].tex2=sky+(w&~0x3FFF)+(w+128&0x3FFF); n=(u32)d/1200+side*6; cols[r].h=(374<<12)/d; cols[r].light=n>31?7:32-n*25/31; if (cols[r].h<small) small=cols[r].h; } n=0;
	for (i=HIGH/2+(small>>1);i<HIGH;++i) { s32 z=(374*128)/((s32)i-HIGH/2+1),a=z/75,x0,y0,dx,dy; u32 m=a>31?7:32-a*25/31; u32 *f=scr+i*LINE,*g=scr+(HIGH-1-i)*LINE;
		dx=-S*z/64*37/320; dy=C*z/64*37/320; x0=(px<<8)+C*z-dx*320; y0=(pz<<8)+S*z-dy*320; for (r=0;r<RAYS;++r) { u32 ya=((u32)y0>>10&63)<<6,yb=ya+64&4095,xa=(u32)x0>>10&63,xb=xa+1&63,fx=(u32)x0>>5&31,fy=(u32)y0>>5&31; const u32* t=sky+65536; f[r]=mix(0,mix(mix(t[ya|xa],t[ya|xb],fx),mix(t[yb|xa],t[yb|xb],fx),fy),m); t+=4096; g[r]=mix(0,mix(mix(t[ya|xa],t[ya|xb],fx),mix(t[yb|xa],t[yb|xb],fx),fy),m); x0+=dx; y0+=dy; } }
	for (r=0;r<RAYS;r+=16) { s32 y0=HIGH,y1=0,y; for (i=0;i<16;++i) { s32 h=cols[r+i].h,c=h,p=cols[r+i].part,m=cols[r+i].light; u32 st=(128u<<16)/(u32)h,v=0,*d; const u32 *t=cols[r+i].tex,*t2=cols[r+i].tex2; y=0; if (h>HIGH) { v+=(u32)(h-HIGH)/2*st; c=HIGH; } else y=(HIGH-h)>>1; top_of[i]=y; if (y<y0) y0=y; if (y+c>y1) y1=y+c; d=upright[i]+y; for (;c;--c,++d,v+=st) { u32 a=v>>16&127,b=a+1&127,f=v>>11&31; *d=mix(0,mix(mix(t[a],t[b],f),mix(t2[a],t2[b],f),p),m); } }
		for (y=y0;y<y1;++y) { u32* d=scr+y*LINE+r; for (i=0;i<16;++i) if (y>=top_of[i]&&y<top_of[i]+(cols[r+i].h>HIGH?HIGH:cols[r+i].h)) d[i]=upright[i][y]; } }
	for (i=0;i<nact;++i) { s32 x,y,z; if (i>=ROBOTS&&!timer[i]) continue; x=ax[i]-px; y=az[i]-pz; z=(x*C+y*S)>>8; if (z<(i<ROBOTS?150:110)) continue; depth_of[i]=z; vz[i]=(y*C-x*S)>>8; order[n++]=i; } sort(n);
	for (j=0;j<n;++j) { s32 z,x; i=order[j]; z=depth_of[i]; x=320+vz[i]*553/z; if (i<ROBOTS) thing(x,HIGH/2+(187<<8)/z,75000/z,ROBOT,ROBOT_E,ROBOT_C+(hit[i]>70&&hit[i]&4?256:0),z,0); else thing(x,HIGH/2+(s32)(32-(s32)kind[i])*450/z+6000/z,12000/z,SPARK,SPARK_E,SPARK_C,z,1); } }

/* ---- pages */
static void text(u32 x,u32 y,const char* t,u32 col) { words(64+x*16,32+y*16,t,col,2); }
static void number(u32 x,u32 y,u32 v,u32 point) { char b[12]; u32 n=11,k=0; b[11]=0; do { b[--n]='0'+v%10; v/=10; if (++k==point) b[--n]='.'; } while (v||k<=point); text(x-(11-n),y,b+n,WHITE); }
static void hex(u32 x,u32 y,u32 v) { char b[9]; u32 i=8; b[8]=0; while (i) { b[--i]="0123456789ABCDEF"[v&15]; v>>=4; } text(x,y,b,WHITE); }
static void big(u32 y,const char* t) { u32 n=0; while (t[n]) ++n; words(320-n*16,32+y*16,t,GOLD,4); }
static void page(void) { fill(buffer,DARK,LINE*HIGH); }
static u32 check,fps[4],low[4],busy[4]; static u64 first;
/* one scene lasts 11 seconds: 330 steps, none of them earlier than its time */
static void scene(u32 n) { u64 start,next,from,work=0,t; u32 i=0,f,worst=RATE*10,beat=clock_hz/RATE; rs=n*7919+1; step=0; if (n==0) flight_in(); else if (n==1) race_in(); else if (n==2) crowd_in(); else battle_in(); start=from=next=now(); if (!first) first=start;
	for (;step<STEPS;++step) { t=now(); if (n==0) { flight(); flight_out(); } else if (n==1) { race(); race_out(); } else if (n==2) { crowd(); crowd_out(); } else { battle(); battle_out(); } hud(n); show(); work+=now()-t;
		next+=beat; if (now()>next) next=now(); else while (now()<next); if (++i==RATE) { f=divide((u64)clock_hz*RATE*10,(u32)(now()-from)); if (f<worst) worst=f; from=now(); i=0; } }
	t=now()-start; f=divide((u64)clock_hz*STEPS*10,(u32)(t>>4))>>4; fps[n]=f>RATE*10?RATE*10:f; low[n]=worst; busy[n]=divide(work*100,(u32)t); for (i=0;i<nact;++i) { check=(check<<5|check>>27)^(u32)ax[i]; check=check*31+(u32)ay[i]+(u32)az[i]; check=(check<<7|check>>25)+(u32)vx[i]+timer[i]; } check+=px; check^=(u32)pz<<8; }
static void title(void) { page(); big(2,"POWER MACINTOSH"); big(5,"BENCHMARK"); text(2,10,"FOUR SCENES, 11 SECONDS",WHITE); text(2,12,"EACH. IT PLAYS BY ITSELF,",WHITE); text(2,14,"NOTHING TO PRESS.",WHITE); text(2,17,"IT HAS NO SOUND.",SKYBLUE); text(2,22,"VERSION",GREY); number(11,22,VERSION,0); show(); }
static void result(void) { u32 i,ms=divide((now()-first)*1000,clock_hz),score; page(); score=(44000000u+ms/2)/(ms?ms:1); if (score>1000) score=1000; big(1,"RESULTS"); text(0,5,"SCENE     FPS  LOWEST  BUSY %",GREY); for (i=0;i<4;++i) { text(0,7+i*2,NAME[i],WHITE); number(13,7+i*2,fps[i],1); number(21,7+i*2,low[i],1); number(29,7+i*2,busy[i],0); } text(0,16,"SCORE",GOLD); number(13,16,score,0); text(15,16,"OF 1000",GREY); text(0,18,"SECONDS",WHITE); number(13,18,ms/100,1); text(15,18,"44.0 IS FULL",GREY); text(0,21,"SAME RUN CHECK",WHITE); hex(15,21,check); text(0,23,check==EXPECT?"AS IT SHOULD BE":"DIFFERENT FROM VERSION 1!",check==EXPECT?GREEN:RED); text(0,25,"VERSION",GREY); number(9,25,VERSION,0); show(); for (;;); }
int main(void) { u32 i; u64 t; find_screen(); if (!screen||sw<640||sh<480) { ask("exit",0,0,0,0,0,0); for (;;); } for (i=0;i<sh;++i) { u32 x; volatile u8* d=(u8*)screen+i*sl; for (x=0;x<sl;++x) d[x]=0; } title(); t=now(); if (PART>=0) for (;;) scene(PART); while (now()-t<(u64)clock_hz*4); for (i=0;i<4;++i) scene(i); result(); return 0; }
