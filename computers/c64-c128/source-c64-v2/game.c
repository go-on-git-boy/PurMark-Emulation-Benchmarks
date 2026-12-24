/* C64 / C128 Benchmark: four scenes that always play the same. Once loaded it uses the hardware only; of the system's ROM just the letters */
#ifndef PART
#define PART -1
#endif
#define VERSION 2
#include "plat.h"   /* the ticks for a picture in each scene, and the right check number */
#define SLOT 525
#define SETUP 25
static const unsigned char TICKS[4]={T_FLIGHT,T_RACE,T_CROWD,T_BATTLE};
/* how much there is of everything */
#define NSHIP 6
#define NCAR 6
#define NALL 12 /* cars and trees; six of them have a sprite, the nearest ones */
#define NBAND 4
#define NMEN 32
#define NBOT 16
#define NACT 26 /* robots and shots; eight have a sprite */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define P(a) (*(volatile u8*)(a))
extern volatile u16 tick; extern u8 x0,y0,x1,y1,page,vc,song,pos,zon,zx,pi,pyy,pss,pcc,off,far_off; extern u16 pxx,cx,px,pz,yaw,len; extern s16 curve; extern u8 *ras,*src,*dst,*zp;
#pragma zpsym("tick")
#pragma zpsym("x0")
#pragma zpsym("y0")
#pragma zpsym("x1")
#pragma zpsym("y1")
#pragma zpsym("page")
#pragma zpsym("vc")
#pragma zpsym("song")
#pragma zpsym("pos")
#pragma zpsym("zon")
#pragma zpsym("zx")
#pragma zpsym("pi")
#pragma zpsym("pyy")
#pragma zpsym("pss")
#pragma zpsym("pcc")
#pragma zpsym("off")
#pragma zpsym("far_off")
#pragma zpsym("pxx")
#pragma zpsym("zp")
#pragma zpsym("cx")
#pragma zpsym("px")
#pragma zpsym("pz")
#pragma zpsym("yaw")
#pragma zpsym("len")
#pragma zpsym("curve")
#pragma zpsym("ras")
#pragma zpsym("src")
#pragma zpsym("dst")
void wait(void); s16 __fastcall__ smul(s8); u16 __fastcall__ umul(u8); void line(void); void __fastcall__ clear(u8); void rays(void); void hush(void); void __fastcall__ shift(u8); void rows(void); void copy(void); void __fastcall__ same(u8); void put(void); void hills_race(void); void __fastcall__ crowd_rows(u8); void stores(void);
extern const u8 sine[],maze[],race_set[],race_hill[],crowd_set[],crowd_hill[],crowd_map[]; extern u8 depth[32],coarse[12],list_a[400],list_b[400];
extern u8 N_flight0,N_bar0,N_man00,N_car0,N_tree0,N_robot0,N_shot0,N_blast,N_cloud,N_sun,N_gem0; /* numbers of the sprites: their addresses */
#define N(a) ((u8)(u16)&N_##a)
#define sn(a) ((s8)sine[(u8)(a)])
#define cs(a) ((s8)sine[(u8)((a)+64)])
extern u16 rs; u8 rnd(void); extern const u8 ship[];
static u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
static void set(u16 to,u8 v,u16 n) { dst=(u8*)to; len=n; same(v); }
static void move(const u8* a,u16 to,u16 n) { src=(u8*)a; dst=(u8*)to; len=n; copy(); }
static s16 ax[32],ay[32]; static s8 vx[32],vy[32]; static u8 timer[32],hit[32],kind[32],nact; static u16 step,steps; static u8 now_k,second;

/* ---- the list for the way down the screen, twice: one is shown, the other one written */
static u8 *lp,*ln,which; static u8 *at[2][6]; static u8 zones;
static void ent(u8 line) { *lp++=line; ln=lp; *lp++=0; }
static void w(u16 a,u8 v) { *lp++=(u8)a; *lp++=a>>8; *lp++=v; ++*ln; }
/* 8 sprites; screen: where their numbers are. zone() keeps the place, put() changes one, bits() what they share */
static void zone(u8 line,u16 screen) { u8 i; *lp++=line; *lp++=0xFE; *lp++=(screen>>8)+3; at[which][zones++]=lp; for (i=0;i<38;++i) *lp++=0; }
static u8 zm,zw,zh,zb; static const u8 BIT[8]={1,2,4,8,16,32,64,128};
static void zstart(u8 z) { zp=at[which][z]; zx=zon=zw=zh=zb=0; zm=255; }
#define put(i,x,y,s,c) { pi=i; pxx=x; pyy=y; pss=s; pcc=c; put_(); }
#define put_ (put)
static void zend(void) { zp[0]=zon; zp[1]=zx; zp[2]=zm; zp[3]=zw; zp[4]=zh; zp[5]=zb; }
/* the name of the scene and how far it is, below the picture */
static void hud(u16 screen,u8 base) { u8 i; static const u16 X[5]={40,64,152,200,248}; zone(now_k==1?228:218,screen); zstart(zones-1); zm=0; zw=0x1C; for (i=0;i<5;++i) put(i,X[i],now_k==1?240:230,base+(i<2?N(flight0)+now_k*2+i:N(bar0)+i-2),i<2?1:3); zend(); }
static void bar_clear(void) { u8 k,y,b; for (k=0;k<3;++k) for (y=1;y<5;++y) for (b=0;b<3;++b) { u16 a=(N(bar0)+k)*64+y*3+b; P(0x5000+a)=P(0x8000+a)=k==0&&b==0?128:k==2&&b==2?1:0; } }
static void bar(void) { u8 i=step*72/steps,k,b,y; for (k=0;i>=24;++k) i-=24; b=~(0x7F>>(i&7)); { u8 q; u8* d=(u8*)0x5000+(N(bar0)+k)*64+(i>>3); u8* e=d+0x3000; for (y=2;y<4;++y) { d+=3; e+=3; *d|=b; *e|=b; if (i>>3) { d[-1]=e[-1]=255; if (i>>4) d[-2]=e[-2]=255; } if (k) for (q=0;q<3;++q) *(u8*)((u16)0x5000+(N(bar0)+k-1)*64+y*3+q)=*(u8*)((u16)0x8000+(N(bar0)+k-1)*64+y*3+q)=255; } } }
static void begin(u8 w2) { which=w2; lp=w2?list_b:list_a; zones=0; }
static void show(void) { u8* l=which?list_b:list_a; asm("sei"); ras=l; asm("cli"); wait(); which^=1; }
#ifdef C128
#define SLOW w(0xD030,0); w(1,0x77) /* 1 MHz; the video chip sees memory, not the letters in the ROM */
#define ROM w(1,0x73)
#else
#define SLOW
#define ROM
#endif
/* a list in both places, by the same words */
#define BOTH(x) { u8 b_; for (b_=0;b_<2;++b_) { begin(b_); ent(16); SLOW; x; *lp=0; } which=0; }

/* ---- FLIGHT: over hills made of lines */
#define COLS 11
#define ROWS 8
static u8 land[8][COLS],scl[200],first,frac,lx[COLS],ly[COLS],qx[7],qy[7];
static void hills(u8 r) { u8 i,*p=land[r&7]; for (i=0;i<COLS;++i) p[i]=i==COLS/2?rnd()&7:rnd()&31; }
static const u8 FC[20]={0xE6,0xE6,0xE6,0xE6,0xE6,0x36,0x36,0xD0,0xD0,0xD0,0xD0,0x50,0x50,0x50,0x70,0x70,0x70,0x80,0x80,0x80};
static void picture(void) { set(0x6000,0,0x1F40); set(0xA000,0,0x1F40); }
static void flight_in(void) { u8 i; u16 v; picture(); set(0x5C00,0,1000); set(0x8C00,0,1000); for (i=0;i<20;++i) { set(0x5C00+(i+1)*40+4,FC[i],32); set(0x8C00+(i+1)*40+4,FC[i],32); }
	for (i=0;i<200;++i) { v=i<8?255:4000/i; scl[i]=v>255?255:v; } for (i=0;i<8;++i) hills(i); first=0; frac=0; px=0; nact=NSHIP+3; for (i=0;i<NSHIP;++i) { ax[i]=38+i*36; ay[i]=27+(rnd()&31); vx[i]=(rnd()&1)?4:-4; vy[i]=2; timer[i]=rnd(); hit[i]=0; } for (;i<NSHIP+3;++i) { ax[i]=rnd(); ay[i]=62+(rnd()&15); }
	BOTH(w(0xDD00,b_?1:2); w(0xD018,b_?0x38:0x78); w(0xD016,8); w(0xD021,0); w(0xD011,0x3B); zone(24,b_?0x8C00:0x5C00); hud(b_?0x8C00:0x5C00,b_?0:0x40)); page=0x60; }
static void flight(void) { u8 i,k; s16 d; frac+=7; if (frac>23) { frac-=24; ++first; hills(first+7); } px=sn(step*4)>>2; for (i=0;i<NSHIP;++i) { timer[i]+=11; ax[i]+=vx[i]; ay[i]+=vy[i]; if (ax[i]<30||ax[i]>226) vx[i]=-vx[i]; if (ay[i]<26||ay[i]>61) vy[i]=-vy[i]; k=i==NSHIP-1?0:i+1; d=ax[i]-ax[k]; if (d<24&&d>-24) { d=ay[i]-ay[k]; if (d<16&&d>-16&&!hit[i]) { hit[i]=9; vx[i]=-vx[i]; } } if (hit[i]) --hit[i]; } }
static const u8 SL[18]={0,4,4,2,2,5,5,1,0,3,3,1,4,3,3,5,2,3};
static void flight_out(void) { u8 e=1,r,i,s,z,ox,oy,a,b=which?0:0x40; s16 x,y,dd; const u8* p; clear(page);
	for (r=ROWS;r;) { --r; z=r*24+32-frac; s=scl[z]; p=land[first+r&7]; dd=s*20; x=0x800-dd*(COLS/2); cx=s>>1; x-=smul((s8)px);
		for (i=0;i<COLS;++i,x+=dd) { a=x<0?0:x>4095?255:(u8)(x>>4); cx=s; y=48+((u8)(umul(44-p[i])>>6)); if (y>159) y=159;
			x1=a; y1=y; if (i&&!(a==ox&&(a==0||a==255))) { x0=ox; y0=oy; line(); } if (r<ROWS-1&&!(a==lx[i]&&(a==0||a==255))) { x0=lx[i]; y0=ly[i]; x1=a; y1=y; line(); } ox=a; oy=y; lx[i]=a; ly[i]=y; } }
	zstart(0); zm=128|14; zb=0x71; zw=0x70; put(7,290,60,b+N(sun),7); zm=14;
	for (r=0;r<NSHIP;++r) { a=sn(timer[r])>>3; if (hit[r]) { a=hit[r]*28; if (e<4) { put(e,ax[r]+44,ay[r]+48,b+N(blast),7); ++e; } } p=ship+(a>>2)*14; ox=ax[r]; oy=ay[r]; for (i=0;i<7;++i) { qx[i]=ox+*p++; qy[i]=oy+*p++; }
		for (i=0;i<18;) { a=SL[i++]; x0=qx[a]; y0=qy[a]; a=SL[i++]; x1=qx[a]; y1=qy[a]; line(); } }
	for (i=NSHIP;i<NSHIP+3;++i) put(i+4-NSHIP,(u8)(ax[i]-(px>>1))+30,ay[i],b+N(cloud),15);
	zend(); bar(); show(); page^=0xC0; }

/* ---- RACE: a road that bends, the colours and the shift change on every line */
static s16 bend; static u8 ground;
static void race_in(void) { u8 i,r; set(0x5C00,0,1000); set(0xD800,8,1000); set(0xD800,12,400); move(race_set,0x6000,0x500); for (r=0;r<3;++r) set(0x5C00+(22+r)*40,0,40);
	bend=0; curve=0; pos=0; nact=NALL; for (i=0;i<NALL;++i) { kind[i]=i>=NCAR; ax[i]=i<NCAR?(s16)(i%3-1)*30:i&1?84:-84; ay[i]=60+i*33; vy[i]=i<NCAR?3+i%3:9; vx[i]=0; timer[i]=rnd(); hit[i]=0; } ground=0;
	BOTH(w(0xDD00,2); w(0xD018,0x78); w(0xD016,0x10); w(0xD021,14); w(0xD022,11); w(0xD023,1); w(0xD011,0x1B); zone(24,0x5C00); ent(128); w(0xD022,11); *lp++=129; *lp++=0xFF; *lp++=b_?0x97:0x94; ent(227); w(0xD016,0x10); hud(0x5C00,0x40)); }
static void race(void) { u8 i,k; s16 d; if (!(step&15)) bend=(s16)(rnd()&15)*40-300; if (curve<bend) curve+=40; else if (curve>bend) curve-=40; pos+=7; ground+=curve>>6;
	for (i=0;i<NALL;++i) { ay[i]-=vy[i]; if (ay[i]<26) ay[i]+=400; if (i<NCAR) { for (k=0;k<i;++k) { d=ay[k]-ay[i]; if (d<30&&d>-30) { d=ax[k]-ax[i]; if (d<24&&d>-24) { if (!hit[i]) hit[i]=12; if (!hit[k]) hit[k]=12; if (d>0) { vx[i]=-3; vx[k]=3; } else { vx[i]=3; vx[k]=-3; } } } } if (hit[i]) --hit[i]; else if (!(++timer[i]&15)) { vx[i]=(rnd()&1)?2:-2; vy[i]=2+(rnd()&3); } if (step&1) ax[i]+=vx[i]; if (ax[i]>34) { ax[i]=34; vx[i]=-2; } if (ax[i]<-34) { ax[i]=-34; vx[i]=2; } } } }
extern u8 place[96];
static void race_out(void) { u8 i,j,k,y,s,n=2,o[NALL]; s16 x; shift(which?0x97:0x94); 
	for (i=0;i<NALL;++i) { for (j=i;j&&ay[o[j-1]]>ay[i];--j) o[j]=o[j-1]; o[j]=i; }
	zstart(0); zw=zh=0; for (i=0;i<NALL&&n<8;++i) { k=o[i]; if (ay[k]>380) continue; y=2600/ay[k]-6; if (y>93) y=93; x=172-128+place[y]; cx=y+4; x+=smul((s8)ax[k])>>6; s=y>58?0:y>26?0:y>12?1:2; if (x<0||x>343) continue; j=130+y; if (y>58) { zw|=BIT[n]; zh|=BIT[n]; x-=12; j-=42; } else j-=21; put(n++,x,j,0x40+(kind[k]?N(tree0):N(car0))+s,kind[k]?5:k==0?7:k==1?4:6); }
	put(0,172+(s8)(curve>>4),203,0x40+N(car0),2); put(1,172+(s8)(curve>>4),204,0x40+N(car0),0); zw|=1; zh=zh&~3; zend(); bar(); off=(u8)(ground+(step>>2))&31; show(); hills_race(); rows(); /* in this order, so that each is there before the beam comes */ }

/* ---- CROWD: 24 figures over a ground that moves by, the hills at another speed */
static u8 fx[NMEN]; static s8 fy[NMEN]; static u16 way; static u8* turnp[2][2];
static void crowd_in(void) { u8 i; set(0x5C00,0,1000); set(0x7000,0,1000); set(0xD800,13,1000); set(0xD800+9*40,15,640); move(crowd_set,0x6800,0x400); way=0; nact=NMEN; for (i=0;i<NMEN;++i) { fx[i]=(i&7)*20+5+(rnd()&3); fy[i]=0; kind[i]=i>>3; vx[i]=(rnd()&1)?1:-1; if (!(rnd()&3)) vx[i]*=2; vy[i]=0; timer[i]=rnd(); hit[i]=0; }
	BOTH(w(0xDD00,2); w(0xD018,b_?0xCA:0x7A); w(0xD021,6); w(0xD022,11); w(0xD023,5); w(0xD011,0x1B); w(0xD016,0x18); turnp[b_][0]=lp-1; zone(31,b_?0x7000:0x5C00); zone(78,b_?0x7000:0x5C00); ent(122); w(0xD016,0x18); turnp[b_][1]=lp-1; w(0xD021,0); w(0xD022,9); w(0xD023,13); zone(125,b_?0x7000:0x5C00); zone(166,b_?0x7000:0x5C00); hud(b_?0x7000:0x5C00,0x40)); }
#pragma code-name(push,"LOW")
#pragma rodata-name(push,"LOW")
static void crowd(void) { u8 i,k,e=0,b=0; u8 a,d; way+=3; for (i=0;i<NMEN;++i) { if (i==e) { b=e; e+=8; } a=fx[i]+vx[i]-1; if (a>240) a+=172; else if (a>=172) a-=172; fx[i]=a; if (vy[i]) { fy[i]+=vy[i]; ++vy[i]; if (fy[i]>=0) { fy[i]=0; vy[i]=0; } else if (!vy[i]) vy[i]=1; } else if (!(rnd()&31)) vy[i]=-4; if (hit[i]) { --hit[i]; continue; } if (++timer[i]+i&3) continue; a+=8; for (k=b;k<e;++k) if (k!=i) { d=a-fx[k]; if (d<17) { vx[i]=-vx[i]; hit[i]=12; break; } } } }
static const u8 MC[8]={2,7,3,10,5,4,8,14}, BY[NBAND]={54,97,144,185};
static void crowd_out(void) { u8 z,i,k=0; for (z=0;z<NBAND;++z) { zstart(z); for (i=0;i<8;++i,++k) put(i,(u16)fx[k]<<1,BY[z]+fy[k],0x40+N(man00)+(vx[k]<0?4:0)+(timer[k]>>1&3),hit[k]&4?1:MC[i]); zend(); }
	*turnp[which][0]=0x10|7-(way>>2&7); *turnp[which][1]=0x10|7-(way&7);
	off=(u8)(way>>3)&63; far_off=(u8)(way>>5)&63; crowd_rows(which?0x70:0x5C);
	bar(); show(); }

/* ---- BATTLE: through a maze, a ray for every strip */
#define wall(x,y) maze[(u8)((y)<<4|(x))]
static u8 turn; static s16 dz[NACT],dl[NACT]; static u8 od[NACT];
static const u8 GRAD[20]={6,6,6,6,6,6,4,4,14,14,0,0,11,11,11,11,12,12,12,12};
static void battle_in(void) { u8 k,x,y; picture(); stores(); set(0x5C00,0,1000); set(0x8C00,0,1000); set(0xD800,0,1000); for (k=1;k<21;++k) { x=GRAD[k-1]<<4|2; set(0x5C00+k*40+4,x,32); set(0x8C00+k*40+4,x,32); set(0xD800+k*40+4,8,32); } ax[NACT]=ay[NACT]=0x180; yaw=256; turn=0; nact=NACT; for (k=0;k<nact;++k) { hit[k]=0; timer[k]=0; vx[k]=vy[k]=0; kind[k]=k>=NBOT; if (k<NBOT) { do { x=rnd()&15; y=rnd()&15; } while (wall(x,y)||x+y<5); ax[k]=x<<8|128; ay[k]=y<<8|128; timer[k]=rnd()&3; } }
	BOTH(w(0xDD00,b_?1:2); w(0xD018,b_?0x38:0x78); w(0xD016,0x18); w(0xD021,0); w(0xD011,0x3B); zone(24,b_?0x8C00:0x5C00); hud(b_?0x8C00:0x5C00,b_?0:0x40)); page=0x60; }
#pragma code-name(pop)
#pragma rodata-name(pop)
/* one step on in direction d; 1 when a wall is in the way */
static u8 go(u8 i,u8 d,u8 v) { s16 a=(d&1)?ay[i]:ax[i],b; b=v+(v>>1)+60; if (d&2) b=-b; b+=a; if ((d&1)?wall(ax[i]>>8,b>>8):wall(b>>8,ay[i]>>8)) return 1; if (d&2) a-=v; else a+=v; if (d&1) ay[i]=a; else ax[i]=a; return 0; }
static const u8 SIDE[4]={16,255,240,1}; /* the field to the right */
#pragma code-name(push,"EXTRA")
static void battle(void) { u8 i,k; s16 d; if (turn) { --turn; yaw=yaw+64&1023; } else { k=yaw>>8; if (go(NACT,k,130)) turn=maze[(u8)(((u16)ay[NACT]>>8<<4|(u8)((u16)ax[NACT]>>8))+SIDE[k])]?12:4; }
	px=ax[NACT]; pz=ay[NACT]; for (i=0;i<nact;++i) { if (i<NBOT) { if (go(i,timer[i],40)) timer[i]=rnd()&3; if (hit[i]) { hit[i]--; continue; } d=ax[i]-px; if (d<900&&d>-900) { d=ay[i]-pz; if (d>900||d<-900) d=1000; } if (d>900||d<-900) { if (!(step+i&7)) { ax[i]=px; ay[i]=pz; for (k=4;k;--k) go(i,yaw>>8,250); } continue; } hit[i]=15; for (k=NBOT;k<nact;++k) if (!timer[k]) { timer[k]=12; ax[k]=ax[i]; ay[k]=ay[i]; d=px-ax[i]; vx[k]=d>>4; d=pz-ay[i]; vy[k]=d>>4; break; } }
		else if (timer[i]) { --timer[i]; ax[i]+=(s16)vx[i]*2; ay[i]+=(s16)vy[i]*2; if (wall(ax[i]>>8,ay[i]>>8)) timer[i]=0; } } }
#pragma code-name(pop)
static void battle_out(void) { u8 i,j,f,m,n,s,b=which?0:0x40; s16 x,y,z,l; s8 c=cs(yaw>>2),e=sn(yaw>>2); rays(); m=0;
	for (i=0;i<nact;++i) { if (i>=NBOT&&!timer[i]) continue; x=ax[i]-(s16)px>>4; y=ay[i]-(s16)pz>>4; if (x>120||x<-120||y>120||y<-120) continue; cx=(u8)c; z=smul(x); l=smul(y); cx=(u8)e; z+=smul(y); l-=smul(x); z>>=7; if (z<6) continue; dz[i]=z; dl[i]=l>>5; for (j=m;j&&dz[od[j-1]]>z;--j) od[j]=od[j-1]; od[j]=i; ++m; }
	zstart(0); n=0; for (j=0;j<m&&n<8;++j) { i=od[j]; z=dz[i]; l=128+dl[i]*78/z; if (l<0||l>255) continue; f=z<9?80:700/z; if (depth[(u8)l>>3]>f) continue; x=l+44; y=59+80; if (i<NBOT) { s=N(robot0); y+=f; if (f>=26) { zw|=BIT[n]; zh|=BIT[n]; x-=12; y-=42; } else { if (f<14) ++s; y-=21; } if (y>177) y=177; } else { s=N(shot0)+(f<26); y-=10; } put(n++,x,y,b+s,i<NBOT?i&1?12:14:7); }
	zend(); bar(); show(); page^=0xC0; }

#pragma code-name(push,"LOW")
#pragma rodata-name(push,"LOW")
/* ---- pages with letters: the ROM's, seen by the video chip only */
#define TX ((u8*)0x8C00)
static void at_(u8 x,u8 y,u8 c,const char* t) { u16 o=y*40+x; u8 k; while ((k=*t++)) { TX[o]=k>='a'?k-96:k; P(0xD800+o)=c; ++o; } }
static void number(u8 x,u8 y,u8 c,u16 v,u8 point) { char b[8]; u8 i=7,k=0; b[7]=0; do { b[--i]='0'+(u8)(v%10); v/=10; if (++k==point) b[--i]='.'; } while (v||k<=point); at_(x-(7-i),y,c,b+i); }
static void hex(u8 x,u8 y,u8 c,u16 v) { char b[5]; u8 i=4,k; b[4]=0; while (i--) { k=(u8)v&15; b[i]=k<10?'0'+k:'A'+k-10; v>>=4; } at_(x,y,c,b); }
static void text(void) { set(0x8C00,32,1000); begin(which); ent(16); SLOW; w(0xDD00,1); ROM; w(0xD018,0x36); w(0xD016,8); w(0xD021,6); w(0xD015,0); w(0xD011,0x1B); *lp=0; }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
#ifdef C128
#define MACHINE "C128"
#else
#define MACHINE "C64"
#endif
static u16 ch,ck,fps[4]; static u8 low[4];
#ifdef DEBUG
static u16 dbg[8];
#define DBG(a) dbg[k*2+a]=now()-start
#else
#define DBG(a)
#endif
static u8 list_c[24];
/* nothing on the screen, with a list of its own, so that the other two can be written */
static void dark(void) { u8* l=list_c; lp=l; ent(16); SLOW; w(0xD011,0x0B); w(0xD015,0); *lp=0; asm("sei"); ras=l; asm("cli"); wait(); wait(); }
#ifdef NOWAIT
static u16 most_;
#endif
static void scene(u8 k) { u16 start=now(),from,last,first_; u8 worst=99,i=0; u16 t,f; steps=500/TICKS[k]; second=(50+TICKS[k]/2)/TICKS[k];
#ifdef NOWAIT
	steps=NOWAIT; most_=0;
#endif
	 dark(); rs=k*7919+1; step=0; now_k=k; bar_clear(); if (k==0) flight_in(); else if (k==1) race_in(); else if (k==2) crowd_in(); else battle_in(); song=1;
	DBG(0); while (now()-start<SETUP); from=last=first_=now(); if (PART>=0) start=last-SETUP; for (;step<steps;++step) { if (k==0) { flight(); flight_out(); } else if (k==1) { race(); race_out(); } else if (k==2) { crowd(); crowd_out(); } else { battle(); battle_out(); }
		
#ifdef NOWAIT
		t=now()-last; if (t>most_) most_=t;
#else
		while (now()-last<TICKS[k]);
#endif
		last=now(); if (++i==second) { t=last-from; f=50*second/(t?t:1); if (f<worst) worst=f; from=last; i=0; } }

#ifdef NOWAIT /* for finding T_, see common/game.c */
	for (i=0;i<3;++i) { P(0xD020)=0; dark(); t=now(); while (now()-t<50+(i>1?most_*4:0)); P(0xD020)=1; t=now(); while (now()-t<50); } while (1);
#endif
	DBG(1); t=now()-first_; from=steps*50; f=from/t; fps[k]=f*10+(from-f*t)*10/t; low[k]=worst; if (k==2) for (i=0;i<NMEN;++i) { ax[i]=fx[i]; ay[i]=fy[i]; } for (i=0;i<nact;++i) { ch=(ch<<1|ch>>15)^(u16)ax[i]; ck=(ck<<1|ck>>15)+ay[i]+ch; ch+=((u16)(u8)vx[i]<<8)+timer[i]; ck^=ch<<3; } ck+=rs;
	while (now()-start<SLOT); }
static void result(void) { u8 i; dark(); hush(); text(); at_(2,1,7,MACHINE " BENCHMARK: RESULTS"); at_(2,4,3,"Scene       " MACHINE " FPS       lowest"); for (i=0;i<4;++i) { at_(2,6+i,1,NAME[i]); number(22,6+i,1,fps[i],1); number(34,6+i,1,low[i],0); }
	at_(2,12,7,"SCORE = 42000 / seconds with a watch"); at_(2,13,1,"from the first scene to this page."); at_(2,14,1,"42 seconds are full speed: 1000."); at_(2,17,3,"SAME RUN CHECK"); hex(18,17,1,ch); hex(22,17,1,ck); if (ch==(u16)(EXPECT>>16)&&ck==(u16)EXPECT) at_(2,18,13,"as it should be"); else at_(2,18,10,"NOT AS IT SHOULD BE"); at_(2,22,14,"Version"); number(11,22,14,VERSION,0);
#ifdef DEBUG
	for (i=0;i<8;++i) number(5+i*4,24,1,dbg[i]>999?999:dbg[i],0);
#endif
	show(); }
static void title(void) { text(); P(0xD020)=0; at_(2,3,7,MACHINE " BENCHMARK"); at_(2,8,1,"Four scenes, 10 seconds each."); at_(2,10,1,"It plays by itself, nothing to press."); at_(2,13,3,"Take the time with a watch from the"); at_(2,14,3,"first scene to the result page."); at_(2,22,14,"Version"); number(11,22,14,VERSION,0); show(); }
void main(void) { u8 k; u16 t;
 P(0xD025)=0; P(0xD026)=1; P(0xD020)=0;
	if (PART>=0) while (1) scene(PART);
	t=now(); title(); while (now()-t<200); for (k=0;k<4;++k) scene(k); result(); while (1); }
