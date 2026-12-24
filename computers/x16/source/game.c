/* X16 Benchmark: four scenes that always play the same, for the Commander X16. It uses the hardware only, never the system's ROM. */
#ifndef PART
#define PART -1
#endif
#define VERSION 1
#define EXPECT 0x6B1C1CB6ul
static const unsigned int STEPS[4]={200,300,300,150}; static const unsigned char TICKS[4]={3,2,2,4}, SECOND[4]={20,30,30,15};
#define SLOT 630
#define SETUP 28
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16; typedef unsigned long u32;
#define P(a) (*(volatile u8*)(a))
extern volatile u16 tick; extern u16 sx,sy,sa,cx,cy,base,yaw; extern u8 sf,sz,vc,vs,lines;
#pragma zpsym("tick")
#pragma zpsym("sx")
#pragma zpsym("sy")
#pragma zpsym("sa")
#pragma zpsym("cx")
#pragma zpsym("cy")
#pragma zpsym("base")
#pragma zpsym("yaw")
#pragma zpsym("sf")
#pragma zpsym("sz")
#pragma zpsym("vc")
#pragma zpsym("vs")
#pragma zpsym("lines")
extern u8 l_x[60],l_h[60],l_v[60],depth[160];
#define hgt ((u8*)0xB800)
#define st_lo ((u8*)0xBA00)
#define st_hi ((u8*)0xBB00)
void __fastcall__ unpack(const u8*); void clear(void); void __fastcall__ store(u8 bank); void __fastcall__ fetch(u8 bank); void squares(void); s16 __fastcall__ smul(s8); void spr_go(void); void spr(void); void spr_end(void); void ground(void); void walls_in(void); void rays(void); u16 now(void);
extern const u8 letters[],names[],sky_t[],sky_m[],land_t[],ships[],pal_flight[],road_t[],road_m[],car[],tree[],pal_race[],ground_t[],ground_m[],crowd_s[],pal_crowd[],walls[],pal_battle[],robot[],spark[],maze[],sine[],tune[],bass[];
#define sn(a) ((s8)sine[(u8)(a)])
#define cs(a) ((s8)sine[(u8)((a)+64)])
static u16 rs; static u8 rnd(void) { rs=rs*13+0x3DB5; rs^=rs>>9; return (u8)rs^(rs>>8); }

static void at(u16 a32,u8 inc) { P(0x9F25)=0; P(0x9F20)=(u8)a32<<5; P(0x9F21)=a32>>3; P(0x9F22)=(u8)(a32>>11)|inc<<4; } /* video address / 32 */
static void load(const u8* p,u16 a32,u16 n) { sa=a32; cx=n; unpack(p); }
static void wipe(u16 a32,u16 n) { sa=a32; cx=n; clear(); }
static void get(u8 bank,u16 a32,u16 n) { sa=a32; cx=n; fetch(bank); }
static void palette(const u8* p) { load(p,0x1FA00ul>>5,512); }
static void blank(void) { u16 q=now(); while (now()==q); /* between two pictures: emulators keep the rest of a layer that goes off in the middle of a line */ P(0x9F25)=0; lines=0; P(0x9F26)=1; P(0x9F29)=1; P(0x9F2D)=P(0x9F2F)=P(0x9F30)=P(0x9F31)=P(0x9F32)=P(0x9F33)=0; P(0x9F2E)=16; }

/* things in all their sizes, from the large picture: 64 48 36 27 20 15 11 8, each standing on the middle of the lower edge of its square */
static const u8 LARGE[8]={64,48,36,27,20,15,11,8}; static const u8 BOX[8]={64,64,64,32,32,16,16,8}; static const u8 PLACE[8]={0,64,128,192,208,224,228,232}; static const u8 SF[8]={0xF0,0xF0,0xF0,0xA0,0xA0,0x50,0x50,0x00};
static void sizes(const u8* p,u8 bank) { u8 k,x,y,n,b,v,w,l; u16 st,yy,xx,r; wipe(0,7680); load(p,0,2048); for (k=1;k<8;++k) { n=LARGE[k]; b=BOX[k]; st=16384/n; yy=st>>1; l=b-n>>1; for (y=b-n;y<b;++y,yy+=st) { r=((u16)PLACE[k]<<5)+(u16)y*(b>>1)+(l>>1); P(0x9F25)=0; P(0x9F20)=r; P(0x9F21)=r>>8; P(0x9F22)=0x10; r=(u16)(yy>>8)<<5; P(0x9F25)=1; P(0x9F21)=r>>8; P(0x9F22)=0; xx=st>>1; w=0; for (x=l&1;x<n+(l&1);++x,xx+=st) { v=xx>>8; P(0x9F20)=(u8)r|v>>1; v=v&1?P(0x9F24)&15:P(0x9F24)>>4; if (x&1) { P(0x9F23)=w|v; w=0; } else w=v<<4; } if (x&1) P(0x9F23)=w; P(0x9F25)=0; } } sa=0; cx=7456; store(bank); }

/* ---- sound: a tune on the 16 simple voices, drums and bells on the FM chip; one step of it with every step of the scene */
static u16 beat; static u8 fx,lead,bell;
static void psg(u8 v,u16 f,u8 vol,u8 wave) { P(0x9F25)=0; P(0x9F20)=0xC0+(v<<2); P(0x9F21)=0xF9; P(0x9F22)=0x11; P(0x9F23)=f; P(0x9F23)=f>>8; P(0x9F23)=0xC0|vol; P(0x9F23)=wave; }
static void ym(u8 r,u8 v) { u8 n=0; while ((P(0x9F41)&0x80)&&++n); P(0x9F40)=r; asm("nop"); asm("nop"); asm("nop"); asm("nop"); asm("nop"); asm("nop"); P(0x9F41)=v; }
static const u8 PATCH[2][6][4]={{{0x01,0x01,0x04,0x01},{0x20,0x28,0x1C,0x04},{0x1F,0x1F,0x1F,0x1F},{0x0A,0x0A,0x0C,0x08},{0,0,0,0},{0x27,0x27,0x37,0x47}},{{0x00,0x01,0x00,0x00},{0x10,0x18,0x10,0x02},{0x1F,0x1F,0x1F,0x1F},{0x12,0x12,0x12,0x10},{0,0,0,0},{0x18,0x18,0x18,0x1A}}};
static void sound_on(void) { u8 c,i,o; for (c=0;c<8;++c) { ym(0x08,c); ym(0x20+c,c<4?0xC4:0xFB); ym(0x38+c,0); for (i=0;i<6;++i) for (o=0;o<4;++o) ym(0x40+(i<<5)+(o<<3)+c,PATCH[c>>2][i][o]); } for (c=0;c<16;++c) psg(c,0,0,0); beat=0; }
static void sound_off(void) { u8 c; for (c=0;c<16;++c) psg(c,0,0,0); for (c=0;c<8;++c) ym(0x08,c); }
static const u8 KC[12]={0x0E,0x10,0x11,0x12,0x14,0x15,0x16,0x18,0x19,0x1A,0x1C,0x1D};
static void sound(void) { u8 s=beat>>2&31,t=beat&3; u16 f=*(u16*)(tune+(s<<1)),b=*(u16*)(bass+(s>>2<<1));
	if (!t) { lead=60; ym(0x08,bell); ym(0x28+bell,0x40|KC[(s*7)%12]); ym(0x08,0x78|bell); bell=bell+1&3; if (!(s&3)) { ym(0x08,4); ym(0x2C,0x1E); ym(0x08,0x7C); } if ((s&3)==2) { ym(0x08,5); ym(0x2D,0x4E); ym(0x08,0x7D); } }
	psg(0,f,lead,0x20); psg(1,f+3,lead>>1,0x90); psg(2,f<<1,lead>>2,0x80); psg(3,b,54,0x30); psg(4,b+2,44,0x40); psg(5,b<<1,s&1?40:28,0x18); psg(6,20000+(rnd()<<6),t?0:s&1?46:36,0xC0); if (lead>8) lead-=9;
	if (fx) { fx--; psg(7,3000+fx*400,fx*3+20,0x40); psg(8,fx*900,fx*2+20,0xC0); if (!fx) { psg(7,0,0,0); psg(8,0,0,0); } } ++beat; }

/* ---- the players */
#define MAX 100
static s16 ax[MAX],ay[MAX]; static s8 vx[MAX],vy[MAX]; static u8 kind[MAX],timer[MAX],hit[MAX]; static u8 nact; static s16 px,pz; static u8 step2; static u16 step; static u8 heading,flip;
#define NAMES (0x1F000ul>>5)
#define BAR (0x1F800ul>>5)
static void hud(u8 n,u8 low) { u8 i,w; u16 done=n==0?step+(step>>1):n==3?step<<1:step; if (!step) { at(BAR,1); for (i=0;i<255;++i) P(0x9F23)=0; for (w=0;w<8;++w) { at(BAR+w,1); for (i=0;i<32;++i) P(0x9F23)=w==0||w==7?0:w==1||w==6||!i||i==31?0x22:0x66; } }
	if (done%10<TICKS[n]-1) { w=done/10+1; if (w<31) for (i=2;i<6;++i) { at(BAR+i,1); P(0x9F20)+=w; P(0x9F23)=0x33; } }
	sz=0x0C; sf=0x70; sa=NAMES+n*16; sx=2; sy=low?103:222; spr(); sf=0x30; sa=BAR; sx=low?94:254; sy=low?106:228; spr(); }

/* FLIGHT: over a turning land */
#define SKYT (0x0000>>5)
#define SKYM (0x2000>>5)
#define LANDT (0x4000>>5)
#define LANDM (0x8000>>5)
#define SHIPS (0x1D000ul>>5)
static void sky(u8 layer1) { load(sky_t,SKYT,6624); wipe(SKYM,4096); load(sky_m,SKYM,2048); if (layer1) { P(0x9F34)=0x12; P(0x9F35)=0x2000>>9; P(0x9F36)=0; P(0x9F39)=P(0x9F3A)=0; } else { P(0x9F2D)=0x12; P(0x9F2E)=0x2000>>9; P(0x9F2F)=0; P(0x9F32)=176; P(0x9F33)=0; { u16 i; at(SKYM,1); base=P(0x9F23); i=P(0x9F23); at(SKYM+64,1); for (sx=0;sx<1024;++sx) { P(0x9F23)=base; P(0x9F23)=i; } } } }
static void flight_in(void) { u8 x,y; sky(1); load(land_t,LANDT,16384); at(LANDM,1); for (y=0;y<32;++y) for (x=0;x<32;++x) P(0x9F23)=(y&15)<<4|(x&15); load(ships,SHIPS,7808); palette(pal_flight); P(0x9F2D)=7; P(0x9F2F)=0; P(0x9F31)=0; px=0; pz=0; heading=0; flip=0; step2=0;
	nact=24; for (x=0;x<nact;++x) { ax[x]=(s16)(rnd()&255)+16; ay[x]=60+(rnd()&63); vx[x]=(s8)rnd()>>6; vy[x]=(s8)rnd()>>6; kind[x]=x<5?0:x<12?1:2; timer[x]=rnd(); hit[x]=0; } wipe(0xA000ul>>5,0x8C00); wipe(0x13000ul>>5,0x8C00); }
static void flight(void) { u8 i,k; s16 d; heading+=step&1; heading+=sn(step)>64?1:0; vc=cs(heading); vs=sn(heading); px+=(s8)vc*2; pz+=(s8)vs*2;
	for (i=0;i<nact;++i) { timer[i]+=2; ax[i]+=vx[i]+(sn(timer[i])>>6); ay[i]+=vy[i]; if (ax[i]<-10||ax[i]>270) vx[i]=ax[i]<0?1+(rnd()&1):-1-(rnd()&1); if (ay[i]<20) vy[i]=1; if (ay[i]>140) vy[i]=-1; k=i+1; if (k==nact) k=0; d=ax[i]-ax[k]; if (d<20&&d>-20) { d=ay[i]-ay[k]; if (d<20&&d>-20&&!hit[i]) { d=vx[i]; vx[i]=vx[k]; vx[k]=d; hit[i]=16; if (!(rnd()&3)) fx=12; } } if (hit[i]) hit[i]--; } }
static const u8 HF[4]={0x33,0x34,0x35,0x36};
static void flight_out(void) { u8 i,b,k; u16 v; cx=px; cy=pz; base=flip?0x130:0xA0; sf=LANDT>>6<<2; sz=LANDM>>6<<2; ground(); v=heading*2+(u16)0; spr_go(); hud(0,0);
	for (i=0;i<nact;++i) { k=kind[i]; b=vx[i]>1?2:vx[i]<-1?0:1; if (hit[i]&2) b=(b+1)%3; sz=0x0C; sx=ax[i]; sy=ay[i]; if (k==0) { sa=SHIPS+b*64; sf=0xF0; } else if (k==1) { sa=SHIPS+192+b*16; sf=0xA0; } else { sa=SHIPS+240; sf=0x50; } sf|=HF[i&3]&15; spr(); }
	{ u16 q=now(); while (now()==q); } P(0x9F37)=v; P(0x9F38)=v>>8&1; P(0x9F2F)=(flip?0x9000>>9:0)&0xFC; flip^=1; spr_end(); P(0x9F29)=0x71; }

/* RACE: a road that bends, drawn new at every second line by an interrupt */
#define ROADT (0x8000>>5)
#define ROADM (0x6000>>5)
#define CARS (0x10000ul>>5)
#define TREES (0x12000ul>>5)
static u16 pos; static s16 bend; static s16 off[56]; static u8 ytab[300]; static u8 zl[56];
static void race_in(void) { u8 i; u16 z; sky(1); load(road_t,ROADT,7392); wipe(ROADM,4096); load(road_m,ROADM,1792); { u16 i; u8 c; for (i=0;i<896;++i) { sa=0x6000+i*2; P(0x9F25)=1; P(0x9F20)=sa; P(0x9F21)=sa>>8; P(0x9F22)=0x10; sa+=1792; P(0x9F25)=0; P(0x9F20)=sa; P(0x9F21)=sa>>8; P(0x9F22)=0x10; P(0x9F23)=P(0x9F24); c=P(0x9F24); P(0x9F23)=c^0x50; } } get(12,CARS,7456); get(13,TREES,7456); palette(pal_race); P(0x9F2D)=0x12; P(0x9F2E)=0x6000>>9; P(0x9F2F)=0x8000>>9; P(0x9F33)=0;
	for (z=0;z<300;++z) { i=z<8?111:1792/(z*2)>114?111:1792/(z*2)<4?0:1792/(z*2)-3; ytab[z]=i; } for (i=0;i<56;++i) { z=1792/(i*2+3); zl[i]=z>255?255:z; }
	pos=0; bend=0; nact=36; for (i=0;i<nact;++i) { if (i<10) { kind[i]=0; ax[i]=(s16)(rnd()&63)-32; ay[i]=i*50; vy[i]=3+(rnd()&3); } else { kind[i]=1; ax[i]=(i&1?1:-1)*(s16)(76+(rnd()&31)); ay[i]=(i-10)*20; vy[i]=0; } vx[i]=0; timer[i]=rnd(); hit[i]=0; } lines=0; }
static void race(void) { u8 i,k; s16 d; pos+=8; bend=(s16)sn(pos>>5)+(sn(pos>>4)>>1); bend>>=2; for (i=0;i<10;++i) { ay[i]=ay[i]+vy[i]&511; for (k=0;k<10;++k) if (k!=i) { d=ay[k]-ay[i]&511; if (d<24) { d=ax[k]-ax[i]; if (d>-26&&d<26) { ax[i]+=d>0?-2:2; if (!hit[i]) { hit[i]=30; fx=9; } } } } if (ax[i]>46) ax[i]=46; if (ax[i]<-46) ax[i]=-46; if (hit[i]) hit[i]--; } }
static void race_out(void) { static u8 nl[56],nh[56],nv[56]; u8 i,k,y,s; s16 h,x; u16 z; signed long c; c=0; h=0;
	/* from near to far the bend adds up twice */ for (i=55;i<56;--i) { h+=bend; if (i<30) h+=bend; c=(s16)(h>>4); off[i]=i<55?off[i+1]+(s16)(h>>8):0; x=96-off[i]; nl[i]=x; nh[i]=x>>8&15; nv[i]=(u8)(zl[i]+(u8)pos)&32?240:128; }
	spr_go(); hud(1,0); sa=CARS; sf=0xF4; sz=0x0C; sx=128+(sn(step*3)>>3); sy=172; spr();
	for (k=0;k<8;++k) for (i=0;i<nact;++i) { z=ay[i]-pos&511; if ((u8)(z>>6)!=k||z<12) continue; y=ytab[z>>1]; if (y<1) continue; s=y>70?0:y>52?1:y>39?2:y>28?3:y>20?4:y>14?5:y>9?6:7; cx=ax[i]>>1; x=smul(y>>1)>>4; x=x*3; if (kind[i]) x+=x>>1; h=BOX[s]; sx=160+off[y>>1]+(x>>1)-(h>>1); sy=128+y-h; if ((s16)sx<-64||(s16)sx>320) continue; sz=0x0C|(kind[i]?i>>1&1:0); sf=SF[s]|(kind[i]?8+(i>>2&1):3+(i&3)); sa=(kind[i]?TREES:CARS)+PLACE[s]; spr(); }
	z=now(); while (now()==z); for (i=0;i<56;++i) { l_x[i]=nl[i]; l_h[i]=nh[i]; l_v[i]=nv[i]; } P(0x9F37)=z=(pos>>4)+(bend>>1); P(0x9F38)=z>>8&1; lines=56; spr_end(); P(0x9F29)=0x71; }

/* CROWD: 112 figures and crystals */
#define GRT (0x4000>>5)
#define GRM (0x6000>>5)
#define CRS (0x8000>>5)
static void crowd_in(void) { u8 i; sky(0); load(ground_t,GRT,5600); wipe(GRM,4096); load(ground_m,GRM+88,1024); load(crowd_s,CRS,2560); palette(pal_crowd); P(0x9F34)=0x12; P(0x9F35)=0x6000>>9; P(0x9F36)=0x4000>>9; P(0x9F39)=P(0x9F3A)=0; pos=0;
	nact=96; for (i=0;i<nact;++i) { ax[i]=(s16)rnd()+(rnd()&63); ay[i]=(s16)(rnd()&127)<<3; vx[i]=(s8)rnd()>>5; if (!vx[i]) vx[i]=2; vy[i]=0; kind[i]=rnd()&3; timer[i]=rnd(); hit[i]=0; } }
static const s16 FLOOR[4]={1416,1464,1512,1560};
static void crowd(void) { u8 i,k; s16 d; ++pos; for (i=0;i<nact;++i) { d=ax[i]+vx[i]; if (d<-32) d=320; if (d>320) d=-32; ax[i]=d; if (vy[i]<110) vy[i]+=4; d=ay[i]+vy[i]; if (d>FLOOR[kind[i]]) { d=FLOOR[kind[i]]; vy[i]=-(s8)(50+(rnd()&63)); } ay[i]=d; ++timer[i]; if (hit[i]) { hit[i]--; continue; } k=i+1+(step&7); if (k>=nact) k-=nact; if (hit[k]) continue; d=ax[k]-ax[i]; if (d>18||d<-18) continue; d=ay[k]-ay[i]; if (d>150||d<-150) continue; d=vx[i]; vx[i]=vx[k]; vx[k]=d; hit[i]=hit[k]=15; if (!(k&7)) fx=8; } }
static void crowd_out(void) { u8 i,t; spr_go(); hud(2,0); for (i=0;i<16;++i) { sa=CRS+64+(step+i*5>>2&3)*4; sx=(i*41+(pos>>1)*3&511)-32; sy=40+(sn(step*3+i*20)>>2)+(i&3)*12; sz=0x0C; sf=0x57; spr(); }
	for (t=3;t<4;--t) for (i=t;i<nact;i+=4) { sa=CRS+(hit[i]>8?1:timer[i]>>2&3)*16; sx=ax[i]; sy=(ay[i]>>3)-22; sz=0x0C|(vx[i]<0?1:0); sf=0xA3+(i>>2&3); spr(); }
	{ u16 z=now(); while (now()==z); } P(0x9F30)=pos>>1; P(0x9F31)=0; P(0x9F37)=pos<<1; P(0x9F38)=pos>>7&1; spr_end(); P(0x9F29)=0x71; }

/* BATTLE: through a maze, one ray for every column */
#define ROBO (0x13000ul>>5)
#define wall(x,y) maze[(u8)((y)<<4|(x))]
static u8 turn;
static void battle_in(void) { u8 k; load(walls,0,4096); walls_in(); { u8 x,y; at(0x17000ul>>5,1); for (y=0;y<32;++y) for (x=0;x<32;++x) P(0x9F23)=(x&28)<<2|(y&3)<<2|(x&3); } wipe(0,0x9600); wipe(0x9800>>5,0x9600); get(14,ROBO,7456); load(spark,ROBO+240,32); palette(pal_battle); P(0x9F2D)=7; P(0x9F2F)=0; P(0x9F31)=0; 
	px=0x180; pz=0x180; yaw=256; turn=0; flip=0; nact=40; for (k=0;k<nact;++k) { hit[k]=0; timer[k]=0; vx[k]=vy[k]=0; kind[k]=0; if (k<16) { u8 x,y; do { x=rnd()&15; y=rnd()&15; } while (wall(x,y)||x+y<5); ax[k]=x<<8|128; ay[k]=y<<8|128; timer[k]=rnd()&0xC0; } } }
static u8 go(s16* x,s16* y,u8 a,u8 sh) { s16 m=sh==1?120:60; s16 dx=cs(a)>>sh,dy=sn(a)>>sh,n; u8 t=0; n=*x+dx+(dx>2?m:dx<-2?-m:0); if (wall(n>>8,*y>>8)) t=1; else *x+=dx; n=*y+dy+(dy>2?m:dy<-2?-m:0); if (wall(*x>>8,n>>8)) t=1; else *y+=dy; return t; }
static void battle(void) { u8 i,k,a=yaw>>2; s16 d; if (turn) { --turn; yaw=yaw+16&1023; } else if (go(&px,&pz,a,1)) { yaw=yaw+32&0x300; a=yaw>>2; turn=wall((px+(s16)sn(a)*3)>>8,(pz-(s16)cs(a)*3)>>8)?16:48; if (wall((px-(s16)sn(a)*3)>>8,(pz+(s16)cs(a)*3)>>8)==0) turn=16; }
	for (i=0;i<nact;++i) { if (i<16) { if (go(&ax[i],&ay[i],timer[i],3)) timer[i]=rnd()&0xC0; if (hit[i]) { hit[i]--; continue; } d=ax[i]-px; if (d>700||d<-700) continue; d=ay[i]-pz; if (d>700||d<-700) continue; hit[i]=30; fx=16; for (k=16;k<nact;++k) if (!timer[k]) { ax[k]=ax[i]; ay[k]=ay[i]; vx[k]=(s8)rnd()>>2; vy[k]=(s8)rnd()>>2; timer[k]=16+(rnd()&15); kind[k]=rnd()&63; if (rnd()<30) break; } } else if (timer[i]) { timer[i]--; ax[i]+=vx[i]; ay[i]+=vy[i]; } } }
static void battle_out(void) { u8 i,s,j,n,f; s16 x,y,z,l,o; static u8 ord[44]; static s16 dz[44],dl[44]; s8 c=cs(yaw>>2),e=sn(yaw>>2); cx=px; cy=pz; base=flip?0x98:0; rays(); spr_go(); hud(3,1); n=0;
	for (i=0;i<nact;++i) { if (i>=16&&!timer[i]) continue; x=ax[i]-px>>4; y=ay[i]-pz>>4; if (x>120||x<-120||y>120||y<-120) continue; cx=(u8)c; z=smul(x); cx=(u8)e; z+=smul(y); z>>=7; if (z<5) continue; l=-smul(x); cx=(u8)c; l+=smul(y); l>>=4; dz[i]=z; dl[i]=l; for (j=n;j&&dz[ord[j-1]]>z;--j) ord[j]=ord[j-1]; ord[j]=i; ++n; }
	for (j=0;j<n;++j) { i=ord[j]; z=dz[i]; l=dl[i]; o=80+l*20/z; if (o<0||o>159) continue; f=(u8)z; if (depth[o]+2<f) continue; sz=0x0C; if (i<16) { s=z<14?0:z<19?1:z<25?2:z<34?3:z<46?4:z<62?5:z<84?6:7; sa=ROBO+PLACE[s]; sf=SF[s]|(hit[i]>22&&hit[i]&2?5:3); x=BOX[s]; sx=o-(x>>1); y=48+(s16)(720/z>60?60:720/z); sy=y-x; if (sy>=0&&y>98) sy=98-x; } else { sa=ROBO+240; sf=0x04; sx=o-4; sy=44+(s16)(32-(s16)kind[i])*14/z; } spr(); }
	{ u16 q=now(); while (now()==q); } P(0x9F2F)=flip?(0x9800>>9)&0xFC:0; flip^=1; spr_end(); P(0x9F29)=0x51; }

/* ---- pages with letters */
#define LET (0x1E000ul>>5)
#define PAGE (0x1C000ul>>5)
static u8 colour;
static void text(u8 x,u8 y,const char* t) { at(PAGE+y*4,1); P(0x9F20)+=x<<1; while (*t) { P(0x9F23)=*t++-32; P(0x9F23)=colour; } }
static void number(u8 x,u8 y,u32 v,u8 point) { /* ends at x */ char b[12]; u8 n=11,k=0; b[11]=0; do { b[--n]='0'+(u8)(v%10); v/=10; if (++k==point) b[--n]='.'; } while (v||k<=point); text(x-(11-n),y,b+n); }
static void hex(u8 x,u8 y,u32 v) { char b[9]; u8 i=8,d; b[8]=0; while (i) { d=(u8)v&15; b[--i]=d<10?'0'+d:'A'+d-10; v>>=4; } text(x,y,b); }
static void big(u8 x,u8 y,const char* t,u8 from) { /* twice as large: four new signs each */ u8 k,r,q,v; const u8* f; char b[3]; b[2]=0; for (;*t;++t,from+=4,x+=2) { f=letters+((u16)(*t-32)<<3); at(LET+(from>>2),1); for (q=0;q<4;++q) for (r=0;r<4;++r) { v=f[(q&2?4:0)+r]; if (q&1) v<<=4; for (k=0;k<2;++k) P(0x9F23)=(v&128?0xC0:0)|(v&64?0x30:0)|(v&32?0x0C:0)|(v&16?3:0); } b[0]=from+32; b[1]=from+33; text(x,y,b); b[0]=from+34; b[1]=from+35; text(x,y+1,b); } }
static void page(void) { u16 i; blank(); wipe(0x1FC00ul>>5,1024); palette(pal_flight); at(LET,1); for (i=0;i<512;++i) P(0x9F23)=letters[i]; at(PAGE,1); for (i=0;i<2048;++i) { P(0x9F23)=0; P(0x9F23)=0x21; } P(0x9F2A)=P(0x9F2B)=64; P(0x9F2C)=2; P(0x9F34)=0x10; P(0x9F35)=0x1C000ul>>9; P(0x9F36)=(0x1E000ul>>11)<<2; P(0x9F37)=P(0x9F38)=P(0x9F39)=P(0x9F3A)=0; at(0x1FA40ul>>5,1); P(0x9F20)+=4; at(0x1FA00ul>>5,1); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static u32 check; static u16 fps[4]; static u8 low[4];
static void scene(u8 n) { u16 start=now(),from,last; u8 worst=30,i=0; u16 t,f; blank(); wipe(0x1FC00ul>>5,1024); rs=n*7919+1; step=0; P(0x9F2A)=P(0x9F2B)=n==3?32:64; P(0x9F2C)=0; if (n==0) flight_in(); else if (n==1) race_in(); else if (n==2) crowd_in(); else battle_in(); load(names,NAMES,2048);
	while (now()-start<SETUP); from=last=now(); start=PART<0?start:last-SETUP; for (;step<STEPS[n];++step) { if (n==0) { flight(); sound(); flight_out(); } else if (n==1) { race(); sound(); race_out(); } else if (n==2) { crowd(); sound(); crowd_out(); } else { battle(); sound(); battle_out(); }
		while (now()-last<TICKS[n]); last=now(); if (++i==SECOND[n]) { t=last-from; f=60*SECOND[n]/(t?t:1); if (step>30&&f<worst) worst=f; from=last; i=0; } }
	t=now()-start-SETUP; fps[n]=(u32)STEPS[n]*600/t; if (fps[n]>SECOND[n]*10) fps[n]=SECOND[n]*10; low[n]=worst; for (i=0;i<nact;++i) { check=(check<<5|check>>27)^(u16)ax[i]; check=check*31+(u16)ay[i]; check=(check<<7|check>>25)+(u8)vx[i]+timer[i]; } check+=(u16)px; check^=(u32)(u16)pz<<8;
	while (now()-start<SLOT); }
static void title(void) { page(); colour=0x23; big(17,5,"X16",64); big(11,8,"BENCHMARK",76); colour=0x21; text(4,14,"FOUR SCENES, 10 SECONDS EACH."); text(4,16,"IT PLAYS BY ITSELF, NOTHING TO"); text(4,18,"PRESS."); colour=0x24; text(4,21,"TAKE THE TIME WITH A WATCH FROM"); text(4,23,"THE FIRST SCENE TO THE RESULTS."); colour=0x25; text(4,27,"VERSION"); number(13,27,VERSION,0); P(0x9F29)=0x21; }
static void result(void) { u8 i; sound_off(); page(); colour=0x23; big(12,2,"RESULTS",64); colour=0x25; text(3,7,"SCENE       GAME FPS    LOWEST"); colour=0x21; for (i=0;i<4;++i) { text(3,9+i*2,NAME[i]); number(23,9+i*2,fps[i],1); number(33,9+i*2,low[i],0); } colour=0x24; text(3,18,"SCORE = 42000 / SECONDS FROM THE"); text(3,20,"FIRST SCENE TO THIS PAGE"); colour=0x21; text(3,23,"SAME RUN CHECK"); hex(18,23,check); colour=check==EXPECT?0x28:0x27; text(3,25,check==EXPECT?"AS IT SHOULD BE":"DIFFERENT FROM VERSION 1!"); colour=0x25; text(3,27,"VERSION"); number(12,27,VERSION,0); P(0x9F29)=0x21; for (;;); }
void main(void) { u16 i,v; u8 k; squares(); for (i=0;i<512;++i) { v=i?2850/i:255; hgt[i]=v>250?250:v<1?1:v; } st_lo[0]=0; st_hi[0]=16; for (i=1;i<256;++i) { v=4095/i; st_lo[i]=v; st_hi[i]=v>>8; } for (i=0xB000;i<0xC000;++i) { P(0)=1; k=P(i); P(0)=2; P(i)=k; } P(0)=1; blank(); sizes(car,12); sizes(tree,13); sizes(robot,14); sound_on(); title(); i=now(); if (PART>=0) for (;;) scene(PART); while (now()-i<240); for (k=0;k<4;++k) scene(k); result(); }
