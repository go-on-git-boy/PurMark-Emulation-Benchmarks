/* PurMark Emulation Benchmarks, Game Boy Advance: four scenes that always play the same. It uses the hardware only: no library, and of the console's own program only the pause until the next picture.
   Every scene is 600 steps, 60 a second; each step is one picture. How heavy it is: load.h */
#ifndef PART
#define PART -1
#endif
#include "game.h"
#include "load.h"
#include "build/assets.h"
#define STEPS 600
#define SLOT 630
#define SETUP 28
#define TILES(n) (VRAM+(n)*0x4000)
#define MAP(n) (VRAM+(n)*0x800)
#define THINGS 0x06010000 /* drawings of the things, 32 bytes for each number */
#define PAL 0x05000000
typedef long long s64; volatile u32 tick; static int flip;
void* memset(void* d,int c,u32 n) { u8* p=d; while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,u32 n) { u8* p=d; const u8* q=s; while (n--) *p++=*q++; return d; }
static void stop(void); static void copy(u32 to,const void* from,u32 n) { R32(0xD4)=(u32)from; R32(0xD8)=to; R32(0xDC)=0x84000000|n>>2; }
#define SEND(to,what) copy(to,what,sizeof what)
static void wipe(u32 to,u32 n) { static volatile u32 nil; nil=0; R32(0xD4)=(u32)&nil; R32(0xD8)=to; R32(0xDC)=0x85000000|n>>2; }
static void frame(void) { __asm__ volatile("mov r0,#1\nmov r1,#1\nswi 0x50000":::"r0","r1","r2","r3","memory","cc"); }
static void until(u32 t) { while ((s32)(tick-t)<0) frame(); }
static u32 rs; static __attribute__((always_inline)) inline u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>16&0x7FFF; }
#define sn(a) ((int)sine[(a)&255])
#define cs(a) ((int)sine[(a)+64&255])

/* ---- the music goes from the cartridge to the two sound channels by itself; at: which 60th of a second */
static void music(int at) { R16(0xC6)=0; R16(0xD2)=0; R16(0x102)=0; if (at<0) return; R16(0x84)=0x80; R16(0x82)=0x9A00; R32(0xBC)=(u32)music_l+at*448; R32(0xC0)=0x040000A0; R32(0xC8)=(u32)music_r+at*448; R32(0xCC)=0x040000A4; R32(0xC4)=0xB6400000; R32(0xD0)=0xB6400000; R16(0x100)=65536-627; R16(0x102)=0x80; }

/* ---- the 128 things in front. The console can draw about 1200 points of things in a line: `used` counts them, 8 lines at a time */
static EW u16 oam[512]; static int no,nm; static u8 mat[129]; static int step,sc; static u16 used[21];
IW static void things(void) { no=nm=0; for (int i=0;i<129;++i) mat[i]=255; for (int i=0;i<21;++i) used[i]=0; }
IW static int obj(int x,int y,int shape,int size,int tile,int pal,int more0,int more1) { if (no>=128||x>=240||x<=-128||y>=160||y<=-128) return -1; u16* o=oam+no*4; o[0]=(y&255)|shape<<14|more0; o[1]=(x&511)|size<<14|more1; o[2]=tile|pal<<12; return no++; }
IW static void hide(void) { for (int i=no;i<128;++i) oam[i*4]=0x200; }
IW static int fits(int y,int h,int cost) { int a=y<0?0:y>>3,b=y+h-1>>3; if (b>20) b=20; for (int i=a;i<=b;++i) if (used[i]+cost>1200) return 0; for (int i=a;i<=b;++i) used[i]+=cost; return 1; }

#define HUD 1012 /* the bar: how far the scene is, 6 tiles; then a dot in three sizes, a small eye, and what a car leaves behind */
#define DOT 1018
#define LOOKER 1021
#define PUFF 1008 /* 2 by 2 */
static EW u32 bar[48];
NI static void hud(void) { obj(184,3,1,1,HUD,15,0,0); obj(216,3,1,0,HUD+4,15,0,0); int n=1+step*42/STEPS; static int was; if (n==was&&step) return; was=n; for (int t=0;t<6;++t) for (int y=2;y<5;++y) { u32 v=0; for (int x=7;x>=0;--x) { int X=t*8+x-3; v=v<<4|(X<0||X>43?0:X<=n?3:2); } bar[t*8+y]=v; } for (int i=0;i<48;++i) ((volatile u32*)(THINGS+HUD*32))[i]=bar[i]; }

#ifdef TIME
static EW u32 prof[4][8]; static u32 pt=61000; NI static void PR(int k) { u32 t=tick*228+(R16(6)+68)%228; if (k>=0) prof[sc][k]+=t-pt; pt=t; }
#else
#define PR(k)
#endif
/* ---- what all scenes share */
static u32 disp; /* what the scene shows; until all is loaded nothing, which is black */
typedef struct { u32 bg0,bg1,bg2,bg3; s16 pa,pb,pc,pd; s32 x,y; u32 no[4]; u32 win,winv,in,mosaic,blend; } Line; static EW Line lines[2][161]; static EW u16 back[2][162]; static EW u32 roll[2][161];
static void stop(void) { R16(0xBA)=0; R16(0xDE)=0; }
/* one value or more for every line: the first line by hand, the others by the copier while the beam goes back */
static void perline0(const void* t,u32 to,int words) { R16(0xBA)=0; const u32* p=t; for (int i=0;i<words;++i) ((volatile u32*)to)[i]=p[i]; R32(0xB0)=(u32)(p+words); R32(0xB4)=to; R32(0xB8)=0xA6600000|words; }
static void perline3(const void* t,u32 to) { const u16* p=t; R16(0xDE)=0; *(volatile u16*)to=p[0]; R32(0xD4)=(u32)(p+1); R32(0xD8)=to; R32(0xDC)=0xA2600001; }
#define show_things() copy(0x07000000,oam,1024)
/* what has to be sent before the next picture starts */
static struct { u32 from,to,n; } load[32]; static int nload;
IW static void later(u32 to,const void* from,u32 n) { load[nload].from=(u32)from; load[nload].to=to; load[nload++].n=n; }
IW static void send(void) { for (int i=0;i<nload;++i) copy(load[i].to,(const void*)load[i].from,load[i].n); nload=0; }

/* the figures: pictures cut out of the Dreamcast version, a new one every few steps. In between they follow the way they take there, point by point */
typedef struct { s16 first,every,n,at,pal,npal,anchor,cel,prio,no[3]; } Fig; typedef struct { u32 t; u16 nt,np; u32 p,c; } Cel;
static const Fig* fig; static const Cel* cels; static const s16 *piece,*path; static const u8 *figt; static int ways; static s16 now[16];
static void figures_in(const void* f,const void* c,const s16* p,const void* t,const s16* w,int n) { fig=f; cels=c; piece=p; figt=(const u8*)t; path=w; ways=n*2; for (int i=0;i<16;++i) now[i]=-1; }
#define FIGURES(n) figures_in(f##n##_fig,f##n##_cel,f##n##_p,f##n##_t,path##n,PATH##n)
NI static void figure(int i) { const Fig* f=fig+i; int s=step-f->first,k=0; if (s>0) { s=s*(s32)(65536/f->every+1)>>16; k=s>=f->n?f->n-1:s; } const Cel* c=cels+f->cel+k; if (now[i]!=k) { now[i]=k; if (c->nt) { later(THINGS+f->at*32,figt+c->t,c->nt*32); } }
	const s16 *a=path+step*ways+f->anchor*2,*b=path+(f->first+k*f->every)*ways+f->anchor*2; int x=a[0]-b[0]+8>>4,y=a[1]-b[1]+8>>4; if (x>60||x<-60||y>60||y<-60) x=y=0; const s16* p=piece+c->p; for (int n=c->np;n;--n,p+=4) { u32 q=(u16)p[2],t=(u16)p[3]; int X=p[0]+x,Y=p[1]+y,w=0; if (no>=128||X>=240||X<=-64||Y>=160||Y<=-64) continue; u16* o=oam+no++*4; o[0]=(Y&255)|(q&0xC000)|0x2000; o[1]=(X&511)|(q&0x3000)<<2; o[2]=f->at+t|f->prio<<10; } }

/* where a place of the scene is on the screen: the camera of the Dreamcast version, step by step. Places are 1/256 */
static s32 cam[12]; static s32 sx,sy,sd; IW static void camera(const u32* c) { c+=step*12; for (int i=0;i<12;++i) cam[i]=c[i]; }
IW static int seen(s32 x,s32 y,s32 z) { const s32* c=cam; s32 d=c[8]*x+c[9]*y+c[10]*z+(c[11]<<8)>>16; if (d<24||d>4095) return 0; u32 i=inverse[d]; s32 X=c[0]*x+c[1]*y+c[2]*z+(c[3]<<8),Y=c[4]*x+c[5]*y+c[6]*z+(c[7]<<8); sx=(s64)X*i>>30; sy=(s64)Y*i>>30; sd=d; return 1; }

/* sparks, drops and dust: up to 96, each pushes all others away */
typedef struct { s32 x,y,z,vx,vy,vz; int life; } Bit; static Bit bits[96]; static u8 alive[97]; static int nalive;
static const s16 FALL[4]={131,-393,-131,-459};
/* turns: only one of so many gets pushed in each step, by that much more */
IW static void push(int part) { static const u8 TURNS[4]={PUSH0,PUSH1,PUSH2,PUSH3}; const u16* t=part==3?push_:(const u16*)0x03005400; int n=nalive,turns=TURNS[part]; static s16 at[96][4]; for (int a=0;a<n;++a) { Bit* p=bits+alive[a]; at[a][0]=p->x>>11; at[a][1]=p->y>>11; at[a][2]=p->z>>11; }
	int a=step; if (turns==1) a=0; else if (turns==2) a&=1; else while (a>=turns) a-=turns; for (;a<n;a+=turns) { Bit* p=bits+alive[a]; int x=at[a][0],y=at[a][1],z=at[a][2]; s32 vx=0,vy=0,vz=0; const s16* q=at[0]; for (int b=n;b;--b,q+=4) { int dx=q[0]-x,dy=q[1]-y,dz=q[2]-z; u32 d=dx*dx+dy*dy+dz*dz>>5; if (d>1023) continue; int k=t[d]; vx+=dx*k; vy+=dy*k; vz+=dz*k; } p->vx-=(vx>>9)*turns; p->vy-=(vy>>9)*turns; p->vz-=(vz>>9)*turns; } }
NI static void dust(int part) { int most=part==3?72:96,every=part==3?1:part==1?2:4; if (step%every==0) for (int i=0;i<most;++i) if (bits[i].life<=0) { Bit* p=bits+i; int a=(int)(rnd()*2)-32768,b=(int)(rnd()*2)-32768,c=rnd()*2; p->life=118; p->vx=a>>3; p->vz=b>>3; if (part==0) { p->x=a*30+(3<<16); p->y=(3<<16)+c*10; p->z=b*30+(6<<16); p->vy=3277; } else if (part==1) { p->x=(rnd()&1?3<<16:-(3<<16))+a; p->y=104858; p->z=-(2<<16)+(rnd()*2)*20; p->vy=5243+(c>>3); p->vz=-6554; } else if (part==2) { p->x=a*14; p->y=c*9+(3<<16); p->z=b*8+(4<<16); p->vy=0; } else { p->x=((int)(rnd()&3)*2-3)*209715+a; p->y=32768; p->z=12<<16; p->vy=11141+(c>>3); } break; }
	nalive=0; for (int i=0;i<most;++i) { Bit* p=bits+i; if (p->life<=0) continue; p->x+=p->vx; p->y+=p->vy; p->z+=p->vz; p->vy+=FALL[part]; if (p->y<6554) { p->y=6554; p->vy=-(p->vy*5>>3); } if (--p->life>0) alive[nalive++]=i; } push(part); }
IW static void dust_out(int part) { for (int i=0;i<nalive;++i) { Bit* p=bits+alive[i]; if (!seen(p->x>>8,p->y>>8,p->z>>8)) continue; int l=p->life+sd/12*(part!=0); obj(sx-4,sy-4,0,0,DOT+(part==1||part==2?l>60?1:2:l>80?0:l>40?1:2),15,0,0x0400*0); } }

/* clouds: 256 points wide, two layers of noise that drift against each other, added, four points at a time. `part` of `parts` in each step */
/* 0x03005400: free in all scenes but the last */
#define noise ((u32(*)[64][16])0x03005C00)
#define pushes ((u16*)0x03005400)
 static u32 made;
IW static void clouds(u32 at,int y0,int rows,const u8* edges,int cutoff) { static const u32 dither[4]={0x01090802,0x0D050E06,0x030B020A,0x0F070C04}; u32 t=made,sb=(t>>2&3)*8,rb=31-sb; u32* to=(u32*)at;
	for (int y=y0,n=rows;n;--n,++y) { const u32 *a=noise[0][y&63],*b=noise[1][y-(t>>5)&63]; u32 ib=t>>4&15,pb=b[ib],d=dither[y&3],edge=0x01010101*edges[y]; u32* o=to+(y>>3)*256+(y&7);
#define FOUR(k,v) { u32 q=a[k&15]+edge,h; ib=ib+1&15; h=b[ib]; q+=pb>>sb|h<<1<<rb; pb=h; if (cutoff) { q+=d; h=q&0x80808080; h-=h>>7; q=(q&h)>>2; } else q=q+d>>4; q&=0x0F0F0F0F; q|=q>>4; v=(q&255)|(q>>8&0xFF00); }
		for (int x=0;x<64;x+=2) { u32 v,w; FOUR(x,v) FOUR(x+1,w) *o=v|w<<16; o+=8; } } }
static EW u8 edges[160]; static u32 began; static int row;
/* the clouds get all time that is left until the next picture, four lines at a time. They never change the SAME RUN CHECK */
IW static void fill(u32 at,int rows,int cutoff) { for (;;) { clouds(at,row,4,edges,cutoff); row+=4; if (row>=rows) { row=0; made=step; } int v=R16(6)+68; if (v>=228) v-=228; if (v>FULL||tick!=began) return; } }
 static void small(void) { static const u32 D[4][8]={{0,0,0,0x00656000,0x00545000,0x00656000,0,0},{0,0,0,0x00066000,0x00065000,0,0,0},{0,0,0,0,0x00006000,0,0,0},{0,0,0x00EEEE00,0x0E9889E0,0x0E9889E0,0x00EEEE00,0,0}}; copy(THINGS+DOT*32,D,sizeof D); static EW u32 p[32]; for (int y=0;y<16;++y) for (int k=0;k<2;++k) { u32 v=0; for (int x=7;x>=0;--x) { int X=k*8+x,d=(X*2-15)*(X*2-15)+(y*2-15)*(y*2-15),c=(240-d)/17; v=v<<4|(c<0?0:c>13?13:c); } p[(y>>3)*16+k*8+(y&7)]=v; } copy(THINGS+PUFF*32,p,128); }
static void sky_map(int at,int pal,int rows) { static EW u16 q[32]; for (int y=0;y<32;++y) { int r=y<rows?y:rows-5+(y-rows)%5,p=y*8/rows; for (int x=0;x<32;++x) q[x]=(r*32+x)|(pal+(p>7?7:p))<<12; copy(MAP(at)+y*64,q,64); } for (int y=0;y<160;++y) { int p=(y>>3)*8/rows; edges[y]=y<rows*8?34+(y*2-p*rows*2)*2:34; } }
static void land_map(int at,int wide) { static EW u8 m[1024]; for (int y=0;y<32;++y) for (int x=0;x<32;++x) m[y*32+x]=wide==64?y*8+(x&7):(y&15)*16+(x&15); copy(MAP(at),m,1024); }
/* a layer that changes every few steps */
static s16 shown[2]; IW static int plate(int n,int first,int every,int count,const u32* i,const void* t,const void* m,u32 tto,u32 mto,int row,int rows,int wide) { int k=step<first?0:(step-first)/every; if (k>=count) k=count-1; if (shown[n]!=k) { shown[n]=k; i+=k*4; later(tto,(const u8*)t+i[0],i[1]*32); const u8* q=(const u8*)m+i[2]; later(mto+row*64,q,rows*64); if (wide) later(mto+0x800+row*64,q+rows*64,rows*64); } return k; }

/* ======== FLIGHT: a cat falls upward out of its own mouth, over a land of loudspeakers */
OVB0 static s16 zs[160]; 
OV0 static s32 hill(s32 x,s32 z) { int a=(x*234>>10)+163,b=z*208>>10,c=x*547+z*339>>10; return (666*(fine[a&1023]*fine[(b&1023)+256]>>14)+307*fine[c&1023])>>14; } /* x, z: 1/64, height: 1/256 */
static void flight_in(void) { FIGURES(0); SEND(TILES(0),land_t); land_map(31,64); sky_map(28,2,15); wipe(TILES(1),0x4000); SEND(PAL,pal0); SEND(PAL+512,obj0); SEND(THINGS+AMPS*32,amps_t); R16(0x08)=0x5D0B; R16(0x0A)=0x1C07; R16(0x0C)=0x7F82; disp=1|0x40|0x1000|0x2000|0x0700;
	for (int f=0;f<2;++f) for (int i=0;i<161;++i) { Line* l=&lines[f][i]; wipe((u32)l,sizeof *l); l->win=240; l->winv=160; l->in=0x00130013; l->blend=0x2044; } made=row=0; copy((u32)noise,noise_t,sizeof noise_t); copy((u32)pushes,push_,sizeof push_); for (int y=0;y<120;y+=30) clouds(TILES(1),y,30,edges,0); }
OV0 static void land(void) { Line* l=lines[flip]; u16* bk=back[flip]; const s32* c=cam; int a=fine[(step*874>>10)&1023]; s32 cx=192+(a*192>>14),travel=step*64/15; /* 1/64 */ int top=160; s32 h0=0,t0=0; int slope=c[8]*256/c[10];
	for (s32 t=13*64;t<170*64&&top>90;t+=t>>4) { s32 x=cx+(t*slope>>8),z=t-17*64,h=hill(x,z+travel); s32 d=(c[8]*x+c[10]*z>>6)+(c[9]*h>>8)+c[11]>>6; if (d<64) continue; s32 y=((c[4]*x+c[6]*z>>6)+(c[5]*h>>8)+c[7])*(s64)inverse[d>>2]>>22; if (y<top&&t0) { int sh=(h-h0)*(int)inverse[t-t0+1]>>14; /* how steep it goes up, 1/256 */ int light=58+(sh>>3); int fog=d<40*64?0:(d-40*64)*63>>14; if (fog>32) fog=32; int ea=(32-fog)*light>>7; ea=ea<0?0:ea>16?16:ea; int pa=d*226>>10,lv=d<24*64?0:d<44*64?1:d<84*64?2:3,yy=y<0?0:y,n=top-yy; s32 dz=(t-t0)*(int)inverse[n]>>20,zt=t0+z-t+travel; for (int q=top-1;q>=yy;--q) { zt+=dz; Line* m=l+q; m->in=0x00340034; m->pa=pa; m->x=(x*983>>5)-120*pa; m->y=(((zt*2458>>14)&63)+lv*64)<<8; m->blend=0x2044|(ea|16<<8)<<16; bk[q]=haze0[fog]; } top=yy; } if (y<=top) { h0=h; t0=t; } }
	for (int q=top-1;q>=0;--q) { l[q].in=0x00130013; bk[q]=0; } { const s16 *a=path0+step*16+14,*b=path0+(6+shown[0]*12)*16+14; u32 f=(40-(a[0]-b[0]>>4)&511)|(-(a[1]-b[1]>>4)&511)<<16,k=step>>4; for (int q=0;q<160;++q) { l[q].bg0=f; l[q].bg1=k; } } l[160]=l[159]; bk[160]=bk[159]; }
OVB0 static s16 order[17*13][4]; OVB0 static s8 next[221],bin[64];
OV0 static void amps_in(void) { s32 travel=step*64/15; int base=travel/(6*64); int n=0; for (int i=0;i<64;++i) bin[i]=-1;
	const s16* w=world+base*13*7; for (int i=0;i<17*13;++i,w+=7) { s32 z=w[1]-travel,x=w[0]; if (x<6*64&&x>-6*64&&z<22*64) continue; if (z<-12*64||z>90*64) continue; s32 h=w[6]-77; if (z<14*64&&x<14*64&&x>-14*64) h-=(14*64-z)*430>>8<<2; if (!seen(x<<2,h,z<<2)) continue; int b=fine[(step*10+w[5]*4)&1023]; int s=(u32)w[2]*inverse[sd]*35>>20; int hh=s*(w[4]+(b>>10))>>8; if (sx<-32||sx>272||sy<60||sy-hh>160) continue; order[n][0]=sx; order[n][1]=sy; order[n][2]=s+hh>>1; order[n][3]=w[3]|sd<<2; int k=sd>>5; if (k>63) k=63; next[n]=bin[k]; bin[k]=n++; }
	}
OV0 static void amps(int nearby) { static const u8 SZ[8]={6,8,11,14,19,24,30,40},BX[8]={8,8,16,16,32,32,32,64};
	for (int k=nearby?0:15;k<(nearby?15:64);++k) for (int i=bin[k];i>=0;i=next[i]) { int s=order[i][2],q=0; if (s<5) continue; while (q<7&&s*2>SZ[q]+SZ[q+1]) ++q; int b=BX[q],X=order[i][0]-(b>>1),Y=order[i][1]-b+1; if (X>239||X<-b||Y>159||!fits(Y+b-SZ[q]<0?0:Y+b-SZ[q],SZ[q],b)) continue; int d=order[i][3]>>2,p=obj(X,Y,0,q<2?0:q<4?1:q<7?2:3,amps_at[(order[i][3]&3)*8+q],AMPS_PAL+(d<45*16?0:d<75*16?1:2),0,0); if (p>=0) oam[p*4+2]|=0x800; } }
OV0 static void flight_out(void) { PR(0); things(); hud(); PR(1); camera((const u32*)cam0); amps_in(); amps(1); PR(2); for (int i=0;i<7;++i) figure(i); PR(3); amps(0); PR(2); dust_out(0); PR(4); hide(); plate(0,6,12,50,far_i,far_t,far_m,TILES(2),MAP(29),0,16,1); land(); PR(5); { fill(TILES(1),120,0); PR(6); } }
static void flight_show(void) { stop(); show_things(); send(); perline0(&lines[flip][0].bg0,0x04000010,17); perline3(back[flip],PAL); flip^=1; }

/* ======== RACE: a road made of tongue between teeth, every car is driven by a smaller car */
static void race_in(void) { FIGURES(1); SEND(TILES(0),road_t); land_map(31,128); sky_map(28,4,15); wipe(TILES(1),0x4000); SEND(PAL,pal1); SEND(PAL+512,obj1); R16(0x08)=0x5D09; R16(0x0A)=0x1C07; R16(0x0C)=0x7F82; disp=1|0x40|0x1000|0x2000|0x0700;
	for (int f=0;f<2;++f) for (int i=0;i<161;++i) { Line* l=&lines[f][i]; wipe((u32)l,sizeof *l); l->winv=160; l->in=0x00130035; l->blend=0x3744; back[f][i]=0; l->bg0=40; } made=row=0; copy((u32)noise,noise_t,sizeof noise_t); copy((u32)pushes,push_,sizeof push_); for (int y=0;y<120;y+=30) clouds(TILES(1),y,30,edges,0); }
OV1 static void race_out(void) { PR(0); things(); hud(); PR(1); camera((const u32*)cam1); { const s16* p=puffs+step*30; for (int i=0;i<10;++i,p+=3) { int s=p[2]&255; if (s<9) continue; obj(p[0]-8,p[1]-8,0,1,PUFF,14,0x400,0); } } for (int i=0;i<8;++i) figure(i); PR(3); dust_out(1); PR(4); hide();
	Line* l=lines[flip]+ROAD_TOP; u16* bk=back[flip]+ROAD_TOP; const s16* r=road+ROAD_TOP*8; int sway=-(fine[step*2272>>10&1023]*307>>14); /* 1/256 */ s32 travel=step*(22*64*64/14)/60; int turn=step*(22*1024/1.4*.525*4/60/4); s32 first=0;
	for (int q=ROAD_TOP;q<160;++q,++l,r+=8) { int s=sway*r[4]>>10; int xl=(r[0]+s)>>4,xr=(r[1]+s)>>4; int a=xl<0?0:xl,b=xr>240?240:xr; l->win=a<b?a<<8|b:0; int pa=r[2]; l->pa=pa; l->x=-(r[0]+s)*pa>>4; l->y=((r[3]+travel>>6&63)+(r[5]>1?64:0))<<8; int w=fine[(r[6]+turn)&1023]>>11,ea=(16-r[5])*(120+w)>>7; l->blend=0x3744|(ea|16<<8)<<16; *bk++=haze1[r[5]*2]; l->bg0=40-(s>>4)&511; l->bg1=step>>3; if (q==ROAD_TOP) first=l->bg0; } l[0]=l[-1]; for (int q=0;q<ROAD_TOP;++q) lines[flip][q].bg0=first,lines[flip][q].bg1=step>>3;
	PR(5); { fill(TILES(1),120,0); PR(6); }
	{ int k=(step*22*8/(60*3))%20; const u32* i=teeth_i+k*4; later(TILES(2),(const u8*)teeth_t+i[0],i[1]*32); const u8* m=(const u8*)teeth_m+i[2]; later(MAP(29)+256,m,1024); later(MAP(30)+256,m+1024,1024); } }
static void race_show(void) { stop(); show_things(); send(); perline0(&lines[flip][0].bg0,0x04000010,17); perline3(back[flip],PAL); flip^=1; }

/* ======== CROWD: the microphone tells the jokes, the comedian is its stand */
static void crowd_in(void) { FIGURES(2); static EW u16 q[32]; for (int y=0;y<32;++y) { for (int x=0;x<32;++x) q[x]=y<8?(256+y*32+x)|13<<12:512; copy(MAP(31)+y*64,q,64); for (int x=0;x<32;++x) if (y<8) q[x]^=0x400; copy(MAP(28)+y*64,q,64); } wipe(TILES(1)+0x2000,0x2000); wipe(MAP(29),4096); wipe(TILES(2),32); SEND(PAL,pal2); SEND(PAL+512,obj2); R16(0x08)=0x5D09; R16(0x0A)=0x1F04; R16(0x0E)=0x0B03; R16(0x0C)=0x1C04; disp=0x40|0x1000|0x0F00; R16(0x50)=0x3D46; R16(0x52)=0x0E05; made=row=0; copy((u32)noise,noise_t,sizeof noise_t); copy((u32)pushes,push_,sizeof push_); for (int y=0;y<64;++y) { int e=y<32?y:63-y; edges[y]=e>20?60:e*3; } }
OV2 static void crowd_out(void) { PR(0); things(); hud(); PR(1); camera((const u32*)cam2); if ((step>198&&step<300)||step>552) for (int i=0;i<14;++i) { int t=(step*32/60+i*64/14)&63; /* an eye flies from the laughter to the stage: 0 to 63 */ if (seen(1946-t*36+(fine[i*379&1023]*3>>6),1178+t*20+(fine[(i*717+step*3)&1023]>>6),1280-t*16)) obj(sx-4,sy-4,0,0,LOOKER,15,0,0); }
	PR(2); dust_out(2); PR(4); figure(1); figure(0); hide(); PR(3); plate(0,0,8,75,room_i,room_t,room_m,TILES(0),MAP(11),0,21,0); int k=plate(1,2,4,150,cats_i,cats_t,cats_m,TILES(2),MAP(29),12,9,1);
	/* the rows of cats move past each other as the camera moves */ int s0=2+k*4; const s16 *a=path2+step*6+4,*b=path2+s0*6+4; int d11=a[0]-b[0],dy=a[1]-b[1]>>4; int dc=(fine[(step*1049>>10)&1023]-fine[(s0*1049>>10)&1023])*614>>14; /* 1/256 */ u32* o=roll[flip]; for (int y=0;y<160;++y) { int s=0; if (y>88) s=d11-(dc*((y-90)*61-1843)>>12); o[y]=(40-(s>>4)&511)|(-dy&511)<<16; } o[160]=o[159];
	PR(5); fill(TILES(1)+0x2000,64,1); PR(6); }
static void crowd_show(void) { stop(); show_things(); send(); { const s16 *a=path2+step*6+4,*b=path2+shown[0]*8*6+4; R16(0x1C)=8-(a[0]-b[0]>>4)&511; R16(0x1E)=-(a[1]-b[1]>>4)&511; } R16(0x14)=-(step>>2)&511; R16(0x16)=-36&511; R16(0x18)=step>>3&511; R16(0x1A)=-62&511; perline0(roll[flip],0x04000010,1); flip^=1; }

/* ======== BATTLE: a band plays its own funeral, the strings of the guitar hold seven small cats */
#define CH 104 /* the picture with the strings: 240 by 104 points, column of tiles after column */
#define TOP 8
static u32 seed; OVB3 static u32 heat[FIRE+2][65]; OVB3 static u32 net[30*CH];
/* fire: each place is made of the four below it, four places at a time */
OV3 static void fires(u32* to) { int half=(step&1)*32; const s16* p=path+step*ways+24; for (int y=FIRE;y<FIRE+2;++y) { u32* f=heat[y]; for (int x=0;x<65;++x) f[x]=0; for (int k=0;k<4;++k) { int m=p[k*2]>>6; for (int x=m-4;x<m+4;++x) { seed^=seed<<13; seed^=seed>>17; seed^=seed<<5; if ((u32)x<64) f[x]=(x<m-2||x>m+1?0x2F2F2F2F:0x4F4F4F4F)|(seed&0x30303030); } } }
	for (int y=0;y<FIRE;++y) { u32 *o=heat[y],*a=heat[y+1],*b=heat[y+2],last=half?a[31]:0; seed=seed*69069+1; u32 cool=0x03030303+(seed>>7&0x01010101); u32* t=to+(y>>3)*256+(y&7); for (int x=half,e=half+32;x<e;++x) { u32 m=a[x],r=a[x+1]; if (!(m|r|last|b[x])) { o[x]=0; last=m; if (!(x&1)) t[(x>>1)*8]=0; else t[(x>>1)*8]&=0xFFFF; continue; } u32 l=m<<8|last>>24; r=m>>8|r<<24; last=m; u32 s=(l>>1&0x3F3F3F3F)+(r>>1&0x3F3F3F3F),u=(m>>1&0x3F3F3F3F)+(b[x]>>1&0x3F3F3F3F); s=(s>>1&0x3F3F3F3F)+(u>>1&0x3F3F3F3F)+0x01010101; s=(s|0x80808080)-cool; u=s&0x80808080; u-=u>>7; s&=u; o[x]=s; s=s>>3&0x0F0F0F0F; s|=s>>4; s=(s&255)|(s>>8&0xFF00); if (!(x&1)) t[(x>>1)*8]=s; else t[(x>>1)*8]=(t[(x>>1)*8]&0xFFFF)|s<<16; } } }
OV3 static void thread(int ax,int ay,int bx,int by,int gold) { int dx=bx-ax,dy=by-ay,lx=dx<0?-dx:dx,ly=dy<0?-dy:dy,len=(lx>ly?lx:ly)>>4; if (len<1) len=1; s32 st=inverse[len],X=ax<<12,Y=ay<<12,DX=(s64)dx*st>>8,DY=(s64)dy*st>>8; u32 c0=gold==2?1:gold?3:1,c1=gold==2?5:gold?4:2; for (int n=0;n<=len;++n,X+=DX,Y+=DY) { int x=X>>16,y=(Y>>16)-TOP; if ((u32)x>239||(u32)y>=CH) continue; int s=(x&7)*4; u32* p=net+(x>>3)*CH+y; *p=*p&~(15u<<s)|((x+y)&2?c0:c1)<<s; } }
OV3 static void strings(void) { wipe((u32)net,sizeof net); const s16* w=path+step*ways; const u8* l=loose+step*7; for (int i=0;i<7;++i) { const s16* a=w+40+i*6; int x=a[0],y=a[1]; for (int k=1;k<=12;++k) { int m=12-k,X=m*m*a[0]+2*m*k*a[2]+k*k*a[4],Y=m*m*a[1]+2*m*k*a[3]+k*k*a[5]; X=X*455>>16; Y=Y*455>>16; thread(x,y,X,Y,i==0); x=X; y=Y; }
		if (l[i]&&!(i&1)) { const s16* e=w+82; int q=i*171; thread(e[0]+((e[4]-e[0])*q>>10),e[1]+((e[5]-e[1])*q>>10),e[2]+((e[6]-e[2])*q>>10),e[3]+((e[7]-e[3])*q>>10),2); } } }
static void battle_in(void) { FIGURES(3); wipe((u32)heat,sizeof heat); seed=777; static EW u16 q[32]; for (int y=0;y<32;++y) { for (int x=0;x<32;++x) q[x]=x<30&&y<13?(x*13+y)|14<<12:447; copy(MAP(29)+y*64,q,64); for (int x=0;x<32;++x) q[x]=y<FIRE/8?(448+y*32+x)|15<<12:447; copy(MAP(30)+y*64,q,64); } wipe(TILES(2),0x5000); wipe(TILES(1)+0x2000,32); for (int y=0;y<64;++y) { for (int x=0;x<32;++x) q[x]=256; copy(MAP(27)+y*64,q,64); } SEND(PAL,pal3); SEND(PAL+512,obj3); R16(0x08)=0x5B04; R16(0x0A)=0x1D09; R16(0x0C)=0x1E0A; R16(0x0E)=0x0B03; disp=0x40|0x1000|0x0F00; R16(0x50)=0x2844; R16(0x52)=0x1010; R32(0x18)=0; R32(0x14)=(u32)(-TOP&511)<<16; }
OV3 static void battle_out(void) { PR(0); things(); hud(); PR(1); camera((const u32*)cam3); for (int i=0;i<11;++i) figure(i); PR(3); dust_out(3); PR(4); hide(); PR(-1); strings(); PR(5); fires((u32*)(TILES(2)+448*32)); PR(6); later(TILES(2),net,sizeof net); plate(0,0,6,100,back_i,back_t,back_m,TILES(0),MAP(11),0,21,0); plate(1,1,3,200,pit_i,pit_t,pit_m,TILES(1)+0x2000,MAP(27),16,5,1); }
static void battle_show(void) { stop(); show_things(); send(); const s16 *w=path3+step*ways,*b=path3+shown[0]*6*ways; R16(0x1C)=8-(w[22]-b[22]>>4)&511; R16(0x1E)=-(w[23]-b[23]>>4)&511; R16(0x10)=40; R16(0x12)=0; R16(0x18)=0; R16(0x1A)=-((w[27]>>4)-FIRE+2)&511; }

/* ======== the two pages */
static EW u8 paper[240*160]; /* a point: a colour number */
static void letter(int x,int y,int c,int colour) { const u8* f=letters+(c-32)*8; for (int j=0;j<8;++j) for (int i=0;i<8;++i) if (f[j]>>i&1) paper[(y+j)*240+x+i]=colour; }
static int text(int x,int y,const char* t,int colour) { for (;*t;++t,x+=6) letter(x,y,*t,colour); return x; }
static char* num(char* e,u32 v,int point) { *--e=0; int k=0; do { *--e='0'+v%10; v/=10; if (++k==point) *--e='.'; } while (v||k<=point); return e; }
static void right(int x,int y,u32 v,int point,int colour) { char b[12],*p=num(b+12,v,point); text(x-(b+11-p)*6,y,p,colour); }
static u32 check; static u16 fps[4],low[4]; static u32 total;
#ifdef TIME
static u16 most[4]; static u32 mean[4];
#endif
static void quiet(void) { frame(); stop(); R16(0)=0; R16(0x50)=0; *(volatile u16*)PAL=0; wipe(0x07000000,1024); }
static void scene(int n) { u32 start,from,last; u32 worst=99; int i=0; frame(); stop(); start=tick; music(240+n*SLOT); R16(0)=0; R16(0x50)=0; *(volatile u16*)PAL=0; wipe(0x07000000,1024); wipe(VRAM,0x18000); sc=n; rs=n*7919+1; step=0; flip=0; nload=0; shown[0]=shown[1]=-1; nalive=0; extern u32 _ov0_from[],_ov1_from[],_ov2_from[],_ov3_from[],_ov[],_ov0_n[],_ov1_n[],_ov2_n[],_ov3_n[]; copy((u32)_ov,n==0?_ov0_from:n==1?_ov1_from:n==2?_ov2_from:_ov3_from,(u32)(n==0?_ov0_n:n==1?_ov1_n:n==2?_ov2_n:_ov3_n)); wipe((u32)bar,sizeof bar); wipe((u32)bits,sizeof bits); small(); 
	if (n==0) flight_in(); else if (n==1) race_in(); else if (n==2) crowd_in(); else battle_in(); { static const u16 C[4][4]={{0x5F9F,0x4B1A,0x3A54,0x258D},{0x6B5F,0x5EBF,0x565F,0x4DFD},{0x639F,0x4B1A,0x3654,0x1D8C},{0x3BBF,0x1EBF,0x15D7,0x0CEE}}; copy(PAL+512+15*32+8,C[n],8); static const u16 E[2]={0x1C40,0x5EF7},E2[1]={0x3DEF}; *(volatile u16*)(PAL+512+15*32+28)=E2[0]; R16(0)=0; copy(PAL+512+15*32+16,E,4); }
	#define OUT() if (n==0) flight_out(); else if (n==1) race_out(); else if (n==2) crowd_out(); else battle_out()
	#define SHOW() if (n==0) flight_show(); else if (n==1) race_show(); else if (n==2) crowd_show(); else battle_show()
	OUT(); until(start+SETUP-1); SHOW(); OUT(); until(start+SETUP); from=last=tick; R16(0)=disp;
	for (;step<STEPS;++step) { began=tick; PR(-1); SHOW(); PR(7); dust(n); OUT();
#ifdef TIME
		{ u32 l=((R16(6)+68)%228)+(tick-last)*228; if (step>2&&l>most[n]) most[n]=l; mean[n]+=l; }
#endif
		check=(check<<5|check>>27)^nalive+no; for (int k=0;k<nalive;k+=7) check=check*31+bits[alive[k]].x; until(last+1); if (tick-last>1&&R16(6)<160) frame(); last=tick; if (++i==60) { u32 t=last-from,f=3600/t; if (f<worst) worst=f; from=last; i=0; } }
	stop(); R16(0)=0; *(volatile u16*)PAL=0; u32 t=tick-start-SETUP; fps[n]=(STEPS*600u+t/2)/t; low[n]=worst; for (i=0;i<96;++i) { Bit* a=&bits[i]; check=(check<<5|check>>27)^a->x; check=check*31+a->y; check=(check<<7|check>>25)+a->vx+a->life; } if (PART<0) { until(start+SLOT); total+=tick-start; } }
static void title(void) { quiet(); SEND(VRAM,title_p); SEND(PAL,title_c); music(0); u32 start=tick; frame(); R16(0)=0x0404; until(start+240); R16(0)=0; }
static void result(void) { quiet(); music(-1); wipe(VRAM,0x10000); SEND(TILES(0)+32,mouth_t); SEND(MAP(30),mouth_m); SEND(PAL,pal_page); wipe((u32)paper,sizeof paper); { static const char* const N[4]={"FLIGHT","RACE","CROWD","BATTLE"};
	text(54,19,"YOU HAVE BEEN MEASURED",2); text(42,31,"SCENE",3); text(102,31,"GAME FPS",3); text(162,31,"LOWEST",3); for (int i=0;i<4;++i) { text(42,41+i*9,N[i],1); right(150,41+i*9,fps[i],1,2); right(198,41+i*9,low[i],0,1); }
	text(63,80,"THAT IS ALL OF YOU.",4); text(42,93,"FULL SPEED",1); right(150,93,total*1000/5973,1,2); text(156,93,"SECONDS",3); text(42,102,"YOUR SPEED",1); { char b[12],*p=num(b+12,total*100000/59727,0); int x=text(108,102,p,2); text(x+5,102,"/ SECONDS",2); }
	text(42,114,"SAME RUN CHECK",1); { char h[9]; for (int i=0;i<8;++i) { int q=check>>(28-i*4)&15; h[i]=q<10?'0'+q:'A'+q-10; } h[8]=0; text(150,114,h,2); } text(42,123,check==EXPECT?"AS IT SHOULD BE":"NOT AS IT SHOULD BE",check==EXPECT?5:6); text(39,135,"GAME BOY ADVANCE, VERSION 4",3); }
#ifdef TIME
	wipe((u32)paper,sizeof paper); for (int i=0;i<4;++i) { right(80+i*38,2,most[i],0,6); right(80+i*38,150,mean[i]/STEPS,0,6); for (int k=0;k<8;++k) right(20+k*28,41+i*9,prof[i][k]/STEPS,0,5); }
#endif
	{ u16* m=(u16*)MAP(31); u32* o=(u32*)TILES(2); for (int y=0;y<20;++y) for (int x=0;x<32;++x) { m[y*32+x]=x<30?(y*30+x)|0xB000:0; if (x<30) for (int j=0;j<8;++j) { u32 w=0; for (int i=7;i>=0;--i) w=w<<4|paper[(y*8+j)*240+x*8+i]; *o++=w; } } }
	R32(0x10)=0; R32(0x14)=0; R16(0x08)=0x1F08; R16(0x0A)=0x1E01; frame(); R16(0)=0x0300; }
int main(void) { R16(0)=0; R16(0x208)=0; extern void irq(void); *(volatile u32*)0x03007FFC=(u32)irq; R16(4)=8; R16(0x200)=1; R16(0x208)=1; check=total=0; if (PART>=0) for (;;) scene(PART);
	title(); for (int k=0;k<4;++k) scene(k); result(); for (;;) frame(); }
