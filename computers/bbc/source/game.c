/* BBC Micro Benchmark: four scenes that always play the same, for the BBC Micro Model B. Once loaded it uses the hardware only; of the system's ROM just the way to the interrupt vector. */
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
#define NALL 18 /* cars and trees */
#define NLANE 12
#define NMEN 84
#define NBOT 16
#define NACT 26 /* robots and shots */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16; 
#define P(a) (*(volatile u8*)(a))
extern volatile u16 tick; extern u8 x0,y0,x1,y1,page,rasn,rask,wide,high,song,vc,lane,n; extern u16 cx,px,pz,yaw; extern const u8 *ras,*src;
#pragma zpsym("tick")
#pragma zpsym("x0")
#pragma zpsym("y0")
#pragma zpsym("x1")
#pragma zpsym("y1")
#pragma zpsym("page")
#pragma zpsym("rasn")
#pragma zpsym("rask")
#pragma zpsym("wide")
#pragma zpsym("high")
#pragma zpsym("song")
#pragma zpsym("vc")
#pragma zpsym("lane")
#pragma zpsym("n")
#pragma zpsym("cx")
#pragma zpsym("px")
#pragma zpsym("pz")
#pragma zpsym("yaw")
#pragma zpsym("ras")
#pragma zpsym("src")
extern u8 depth[32],screen[120],fx[12],fs[12];
void wait(void); s16 __fastcall__ smul(s8); u16 __fastcall__ umul(u8); void line(void); void __fastcall__ clear(u8); void erase(void); void plot(void); void rays(void); void figures(void); void __fastcall__ show(u8); void thing(void); void __fastcall__ mode(const u8*); void hush(void); void wipe(void);
extern const u8 sine[],maze[],cars[],trees[],robot[],shot[],names[];
#define sn(a) ((s8)sine[(u8)(a)])
#define cs(a) ((s8)sine[(u8)((a)+64)])
static u16 rs; static u8 rnd(void) { rs=rs*13+0x3DB5; rs^=rs>>9; return (u8)rs^(rs>>8); }
static u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
#define C(l,p) ((l)<<4|((p)^7))
#define ALL(a,b,c,d,e,f,g,h,i,j,k,l,m,n,o,p) C(0,a),C(1,b),C(2,c),C(3,d),C(4,e),C(5,f),C(6,g),C(7,h),C(8,i),C(9,j),C(10,k),C(11,l),C(12,m),C(13,n),C(14,o),C(15,p)
#define TWO(a,b) ALL(a,a,a,a,a,a,a,a,b,b,b,b,b,b,b,b)
static const u8 M_FLIGHT[]={63,32,45,0x24,38,0,23,30,0,7,32,0,0x0A,0x40,0x88,12,13,TWO(0,7)};
static const u8 M_RACE[]={127,64,90,0x28,38,0,23,30,0,7,32,0,0x0A,0x40,0xF4,12,13,ALL(0,7,0,3,2,2,3,3,1,1,7,7,4,1,4,2)};
static const u8 M_TEXT[]={63,40,51,0x24,30,2,25,27,0x93,18,32,0,0x28,0,0x4B,12,13,TWO(0,7)};
static const u8 M_BATTLE[]={63,32,45,0x24,38,0,23,30,0,7,32,0,0x0A,0x40,0xC4,12,13,ALL(4,4,3,3,4,4,3,3,1,1,7,7,1,1,7,7)};
static const u8 M_DARK[]={63,0,45,0x24,38,0,23,30,0,7,32,0,0x0A,0x40,0x88,12,13,TWO(0,0)};

#define MAX 42
static unsigned int steps; static unsigned char second;
#pragma bss-name(push,"BSS3")
static s16 ay[MAX],ax[MAX];
#pragma bss-name(pop)
#pragma bss-name(push,"BSS5")
static s8 vy[NACT]; static u8 kind[NACT],mhit[NMEN];
#pragma bss-name(pop)
#pragma bss-name(push,"ZEROPAGE")
static s8 vx[MAX]; static u8 timer[MAX],hit[MAX];
#pragma bss-name(pop)
/* the crowd is larger and needs less for each: it uses the same places in another way */
#define mx ((u8*)ax)
#define mvx ((s8*)ay)
#define mtm ((u8*)vx)
 static u8 nact; static u16 step; static u8 flip;
/* name of the scene and how far it is, in the four rows below the picture; m: bytes for a sign */
static void hud(u8 k,u8 pg,u8 m) { u8 i,j,l,b,v; const u8* f=names+k*48; u8* d; for (i=0;i<6;++i) for (l=0;l<8;++l) { v=*f++; d=(u8*)(pg+21<<8)+((i+1)*m<<3)+l; if (m==1) *d=v; else for (j=0;j<2;++j) { b=j?v&15:v>>4; d[j<<3]=b|b<<4; } }
	d=(u8*)(pg+22<<8); for (i=1;i<31;++i) for (l=2;l<6;++l) d[(i<<3)+l]=l==2||l==5?0xFF:0x11; }
static void bar(u8 pg) { u8 i=step*30/steps+1,k; u8* d; if (i<31) for (k=0;k<4&&i;++k,--i) { d=(u8*)(pg+22<<8)+(i<<3); d[3]=d[4]=0xFF; } }

/* FLIGHT: over hills made of lines */
#define ROW8(c) C(8,c),C(9,c),C(10,c),C(11,c),C(12,c),C(13,c),C(14,c),C(15,c)
static const u8 RAS_FLIGHT[]={ROW8(7),ROW8(6),ROW8(6),ROW8(6),ROW8(6),ROW8(6),ROW8(6),ROW8(2),ROW8(2),ROW8(2),ROW8(2),ROW8(2),ROW8(3),ROW8(3),ROW8(3),ROW8(3),ROW8(1),ROW8(1),ROW8(1),ROW8(1),ROW8(7),ROW8(7),ROW8(6)};
#define COLS 11
#define ROWS 8
#pragma bss-name(push,"BSS2")
static u8 land[8][COLS];
#pragma bss-name(pop)
static u8 scl[200]; static u8 first,frac;
static void hills(u8 r) { u8 i,*p=land[r&7]; for (i=0;i<COLS;++i) p[i]=i==COLS/2?rnd()&7:rnd()&31; }
static void flight_in(void) { u8 i; u16 v; wipe(); hud(0,0x52,1); hud(0,0x69,1); for (i=0;i<200;++i) { v=i<8?255:4000/i; scl[i]=v>255?255:v; } for (i=0;i<8;++i) hills(i); first=0; frac=0; px=0; nact=NSHIP; for (i=0;i<NSHIP;++i) { ax[i]=38+i*36; ay[i]=24+(rnd()&31); vx[i]=(rnd()&1)?2:-2; vy[i]=1; timer[i]=rnd(); hit[i]=0; }
	mode(M_FLIGHT); page=0x52; ras=RAS_FLIGHT; rask=8; rasn=23; }
static void flight(void) { u8 i,k; s16 d; frac+=4; if (frac>23) { frac-=24; ++first; hills(first+7); } px=sn(step*2)>>2; for (i=0;i<NSHIP;++i) { timer[i]+=5; ax[i]+=vx[i]; ay[i]+=vy[i]; if (ax[i]<30||ax[i]>226) vx[i]=-vx[i]; if (ay[i]<20||ay[i]>60) vy[i]=-vy[i]; k=i==NSHIP-1?0:i+1; d=ax[i]-ax[k]; if (d<24&&d>-24) { d=ay[i]-ay[k]; if (d<16&&d>-16&&!hit[i]) { hit[i]=20; vx[i]=-vx[i]; } } if (hit[i]) --hit[i]; } }
static const s8 SX[7]={-20,20,0,0,-8,8,0}, SY[7]={2,2,-12,5,-3,-3,-3}; static const u8 SL[18]={0,4,4,2,2,5,5,1,0,3,3,1,4,3,3,5,2,3};
#pragma bss-name(push,"BSS4")
static u8 lx[COLS],ly[COLS],qx[7],qy[7];
#pragma bss-name(pop)
static void flight_out(void) { u8 r,i,s,z,ox,oy,a; s16 x,y,dd; const u8* p; clear(page);
	for (r=ROWS;r;) { --r; z=r*24+32-frac; s=scl[z]; p=land[first+r&7]; dd=s*20; x=0x800-dd*(COLS/2); cx=s>>1; x-=smul((s8)px);
		for (i=0;i<COLS;++i,x+=dd) { a=x<0?0:x>4095?255:(u8)(x>>4); cx=s; y=48+((u8)(umul(44-p[i])>>6)); if (y>163) y=163;
			x1=a; y1=y; if (i&&!(a==ox&&(a==0||a==255))) { x0=ox; y0=oy; line(); } if (r<ROWS-1&&!(a==lx[i]&&(a==0||a==255))) { x0=lx[i]; y0=ly[i]; x1=a; y1=y; line(); } ox=a; oy=y; lx[i]=a; ly[i]=y; } }
	for (r=0;r<NSHIP;++r) { a=sn(timer[r])>>3; if (hit[r]) a=hit[r]*13; vc=cs(a); s=sn(a); for (i=0;i<7;++i) { cx=(u8)SX[i]; x=smul(vc); y=smul(s); cx=(u8)SY[i]; x-=smul(s); y+=smul(vc); qx[i]=ax[r]+(s8)(x>>7); qy[i]=ay[r]+(s8)(y>>7); }
		for (i=0;i<18;) { a=SL[i++]; x0=qx[a]; y0=qy[a]; a=SL[i++]; x1=qx[a]; y1=qy[a]; line(); } }
	bar(page); show(page); wait(); page^=0x3B; }

/* RACE */
static const u8 RAS_RACE[]={C(12,4),C(12,4),C(12,6),C(12,6),C(12,6),C(12,7),C(12,3),C(12,4)};
static const u8 CW[6]={11,8,6,4,3,2}, CH[6]={20,15,11,8,6,4}, TW[6]={9,7,5,4,3,2}, TH[6]={30,23,17,12,8,5}; static const u16 CO[6]={0,220,340,406,438,456}, TO[6]={0,270,431,516,564,588};
static const u8 GR[4]={2,2,3,3}, CU[4]={1,1,7,7}; 
#pragma bss-name(push,"BSS4")
static u8 rx[NALL],ry[NALL],rk[NALL],ord[NALL];
#pragma bss-name(pop)
static s16 dz[NACT];
#pragma bss-name(push,"BSS5")
static s16 dl[NACT]; static u8 od[NACT];
#pragma bss-name(pop)
static void race_in(void) { u8 i; wipe(); wide=64; high=168; x0=0; y0=0; erase(); { u8 k,l,b,v,j; const u8* f=names+48; u8* d; for (k=0;k<4;++k) for (l=0;l<8;++l) { v=*f++; d=(u8*)(0x7C20+k*32+l); for (j=0;j<4;++j,v<<=2) { b=(v&0x80?0x02:0)|(v&0x40?1:0); d[j<<3]=b; } } d=(u8*)0x7E10; for (i=0;i<60;++i) for (l=2;l<6;++l) d[(i<<3)+l]=l==2||l==5?3:0x20; }
	nact=NALL; for (i=0;i<NALL;++i) { ord[i]=i; if (i<NCAR) { kind[i]=0; ax[i]=(s16)(i%3-1)*9; ay[i]=60+i*45; vx[i]=0; vy[i]=2+i%3; } else { kind[i]=1; ax[i]=i&1?25:-25; ay[i]=50+(i-NCAR)*25; vy[i]=6; } rk[i]=9; hit[i]=0; timer[i]=rnd(); }
	mode(M_RACE); ras=RAS_RACE; rask=1; rasn=8; }
static void race(void) { u8 i,k; s16 d; for (i=0;i<NALL;++i) { ay[i]-=vy[i]; if (ay[i]<31) ay[i]+=300; if (i<NCAR) { for (k=0;k<NCAR;++k) if (k!=i) { d=ay[k]-ay[i]; if (d<30&&d>-30) { d=ax[k]-ax[i]; if (d<7&&d>-7) { if (!hit[i]) hit[i]=12; vx[i]=d>0?-1:1; } } } if (hit[i]) --hit[i]; else if (!(++timer[i]&15)) { vx[i]=(rnd()&1)?1:-1; vy[i]=1+(rnd()&3); } if (step&1) ax[i]+=vx[i]; if (ax[i]>9) { ax[i]=9; vx[i]=-1; } if (ax[i]<-9) { ax[i]=-9; vx[i]=1; } } } }
static void race_out(void) { u8 i,j,k,s,y,w,h; for (i=1;i<NALL;++i) { k=ord[i]; for (j=i;j&&ay[ord[j-1]]<ay[k];--j) ord[j]=ord[j-1]; ord[j]=k; }
	wait(); for (i=0;i<4;++i) { j=i+step&3; P(0xFE21)=C(4+i,GR[j]); P(0xFE21)=C(8+i,CU[j]); }
	for (i=0;i<NALL;++i) { k=ord[i]; if (rk[k]<6) { s=rk[k]; x0=rx[k]; y0=ry[k]; wide=kind[k]?TW[s]:CW[s]; high=kind[k]?TH[s]:CH[s]; erase(); } y=3584/ay[k]-4; if (y>107) y=107; if (y<4) { rk[k]=9; continue; } s=y>66?0:y>46?1:y>30?2:y>18?3:y>9?4:5; cx=y+4; if (kind[k]) { w=TW[s]; h=TH[s]; src=trees+TO[s]; } else { w=CW[s]; h=CH[s]; src=cars+CO[s]; }
		x0=rx[k]=32+(s8)(smul((s8)ax[k])>>7)-(w>>1); y0=ry[k]=56+y-h; wide=w; high=h; rk[k]=s; plot(); }
	i=(u16)step*60/steps; { u8* d=(u8*)0x7E10+(i<<3); d[3]=d[4]=0x0F; } }

/* CROWD: figures out of the signs of teletext */
#define TX ((u8*)0x7C00)
static void at(u8 x,u8 y,const char* t) { u8* d=TX+y*40+x; while (*t) *d++=*t++; }
static void high2(u8 y,u8 c,const char* t) { u8 k; for (k=0;k<2;++k) { TX[(y+k)*40]=141; TX[(y+k)*40+1]=c; at(2,y+k,t); } }
static void text(void) { u16 i; for (i=0;i<1000;++i) TX[i]=32; mode(M_TEXT); }
static const u8 LC[7]={0x97,0x93,0x96,0x92,0x95,0x91,0x97};
static void crowd_in(void) { u8 i; text(); high2(0,131,"CROWD"); nact=NMEN; for (i=0;i<NMEN;++i) { mx[i]=(i%NLANE)*8+(rnd()&3); mvx[i]=(rnd()&1)?1:-1; if (!(rnd()&3)) mvx[i]*=2; mtm[i]=rnd(); mhit[i]=0; } at(0,24,"\x94"); for (i=1;i<39;++i) TX[960+i]=0x2C; }
static void crowd(void) { static u8 i,k,b,e,a,d; for (b=0;b<NMEN;b=e) { e=b+NLANE; for (i=b;i<e;++i) { a=mx[i]+mvx[i]; if (a>250) a=95; else if (a>95) a=0; mx[i]=a; if (mhit[i]) { --mhit[i]; continue; } if (++mtm[i]&3) continue; a-=3; for (k=b;k<e;++k) if (k!=i) { d=mx[k]-a; if (d<7) { mvx[i]=-mvx[i]; mhit[i]=16; break; } } } } }
static void crowd_out(void) { static u8 l,i,k; k=0; n=NLANE; for (l=0;l<7;++l) { for (i=0;i<NLANE;++i,++k) { fx[i]=(mx[k]>>1)-5; fs[i]=(mvx[k]<0?3-(mtm[k]&3):mtm[k]&3)<<1|(mx[k]&1); } screen[0]=screen[40]=screen[80]=LC[l]; lane=3+l*3; figures(); } TX[961+(u8)(step*38/steps)]=0x7F; k=step&31; TX[8+(k<16?k:31-k)]=TX[48+(k<16?k:31-k)]=32; }

/* BATTLE: through a maze, a ray for every strip */
static const u8 RAS_BATTLE[]={C(0,4),C(1,4),C(4,4),C(5,4),C(0,4),C(1,4),C(4,4),C(5,4),C(0,4),C(1,4),C(4,4),C(5,4),C(0,4),C(1,4),C(4,4),C(5,4),C(0,4),C(1,4),C(4,4),C(5,4),C(0,4),C(1,4),C(4,4),C(5,4),C(0,4),C(1,4),C(4,4),C(5,4),C(0,4),C(1,4),C(4,4),C(5,4),C(0,4),C(1,4),C(4,4),C(5,4),C(0,4),C(1,4),C(4,4),C(5,4),C(0,0),C(1,0),C(4,0),C(5,0)};
#define wall(x,y) maze[(u8)((y)<<4|(x))]
static u8 turn;
static void battle_in(void) { u8 k,x,y; wipe(); hud(3,0x52,2); hud(3,0x69,2); ax[NACT]=ay[NACT]=0x180; yaw=256; turn=0; nact=NACT; for (k=0;k<nact;++k) { hit[k]=0; timer[k]=0; vx[k]=vy[k]=0; kind[k]=k>=NBOT; if (k<NBOT) { do { x=rnd()&15; y=rnd()&15; } while (wall(x,y)||x+y<5); ax[k]=x<<8|128; ay[k]=y<<8|128; timer[k]=rnd()&3; } }
	mode(M_BATTLE); page=0x52; ras=RAS_BATTLE; rask=4; rasn=11; }
/* one step on in direction d; 1 when a wall is in the way */
static u8 go(u8 i,u8 d,u8 v) { s16 a=(d&1)?ay[i]:ax[i],b; b=v+(v>>1)+60; if (d&2) b=-b; b+=a; if ((d&1)?wall(ax[i]>>8,b>>8):wall(b>>8,ay[i]>>8)) return 1; if (d&2) a-=v; else a+=v; if (d&1) ay[i]=a; else ax[i]=a; return 0; }
static const u8 SIDE[4]={16,255,240,1}; /* the field to the right */
static void battle(void) { u8 i,k; s16 d; if (turn) { --turn; yaw=yaw+32&1023; } else { k=yaw>>8; if (go(NACT,k,120)) turn=maze[(u8)(((u16)ay[NACT]>>8<<4|(u8)((u16)ax[NACT]>>8))+SIDE[k])]?24:8; }
	px=ax[NACT]; pz=ay[NACT]; for (i=0;i<nact;++i) { if (i<NBOT) { if (go(i,timer[i],30)) timer[i]=rnd()&3; if (hit[i]) { hit[i]--; continue; } d=ax[i]-px; if (d<900&&d>-900) { d=ay[i]-pz; if (d>900||d<-900) d=1000; } if (d>900||d<-900) { if (!(step+i&15)) { ax[i]=px; ay[i]=pz; for (k=4;k;--k) go(i,yaw>>8,250); } continue; } hit[i]=15; for (k=NBOT;k<nact;++k) if (!timer[k]) { timer[k]=12; ax[k]=ax[i]; ay[k]=ay[i]; d=px-ax[i]; vx[k]=d>>4; d=pz-ay[i]; vy[k]=d>>4; break; } }
		else if (timer[i]) { --timer[i]; ax[i]+=(s16)vx[i]*2; ay[i]+=(s16)vy[i]*2; if (wall(ax[i]>>8,ay[i]>>8)) timer[i]=0; } } }
static void battle_out(void) { u8 i,j,c0,w,h,f,o,m; s16 x,y,z,l; s8 c=cs(yaw>>2),e=sn(yaw>>2); rays(); m=0;
	for (i=0;i<nact;++i) { if (i>=NBOT&&!timer[i]) continue; x=ax[i]-(s16)px>>4; y=ay[i]-(s16)pz>>4; if (x>120||x<-120||y>120||y<-120) continue; cx=(u8)c; z=smul(x); l=smul(y); cx=(u8)e; z+=smul(y); l-=smul(x); z>>=7; if (z<6) continue; dz[i]=z; dl[i]=l>>5; for (j=m;j&&dz[od[j-1]]<z;--j) od[j]=od[j-1]; od[j]=i; ++m; }
	for (j=0;j<m;++j) { i=od[j]; z=dz[i]; l=16+(dl[i]*39>>2)/z; if (l<-8||l>40) continue; f=z<9?80:700/z; if (i<NBOT) { h=f+(f>>1); w=h<24?1:h<60?2:4; o=80+f-h; } else { h=f>>1; w=h<14?1:2; o=80-(h>>1); }
		for (c0=0;c0<w;++c0) { x=l-(w>>1)+c0; if (x<0||x>31||depth[x]>f) continue; x0=x; y0=o; high=h; wide=h; src=(i<NBOT?robot:shot)+((u8)(w-1+c0)<<4); thing(); } }
	bar(page); show(page); wait(); page^=0x3B; }

/* ---- pages with letters */
static void number(u8 x,u8 y,u16 v,u8 point) { /* ends at x */ u8* d=TX+y*40+x; u8 k=0; do { *--d='0'+(u8)(v%10); v/=10; if (++k==point) *--d='.'; } while (v||k<=point); }
static void hex(u8 x,u8 y,u16 v) { u8* d=TX+y*40+x+4; u8 i=4,k; while (i--) { k=(u8)v&15; *--d=k<10?'0'+k:'A'+k-10; v>>=4; } }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
#pragma bss-name(push,"BSS4")
static u16 ch,ck; static u16 fps[4]; static u8 low[4];
#pragma bss-name(pop)
#ifdef DEBUG
static u16 dbg[8];
#define DBG(a) dbg[k*2+a]=now()-start
#else
#define DBG(a)
#endif
#ifdef NOWAIT
static const u8 M_WHITE[]={63,32,45,0x24,38,0,23,30,0,7,32,0,0x0A,0x40,0x88,12,13,TWO(7,7)}; static u16 most_;
#endif
static void scene(u8 k) { u16 start=now(),from,last,begin; u8 worst=99,i=0; u16 t,f; steps=500/TICKS[k]; second=(50+TICKS[k]/2)/TICKS[k];
#ifdef NOWAIT
	steps=NOWAIT; most_=0;
#endif
	 rasn=0; wait(); mode(M_DARK); rs=k*7919+1; step=0; flip=k<<1; if (k==0) flight_in(); else if (k==1) race_in(); else if (k==2) crowd_in(); else battle_in(); song=1;
	DBG(0); while (now()-start<SETUP); from=last=begin=now(); if (PART>=0) start=last-SETUP; for (;step<steps;++step) { if (k==0) { flight(); flight_out(); } else if (k==1) { race(); race_out(); } else if (k==2) { crowd(); crowd_out(); } else { battle(); battle_out(); }
		
#ifdef NOWAIT
		t=now()-last; if (t>most_) most_=t;
#else
		while (now()-last<TICKS[k]);
#endif
		last=now(); if (++i==second) { t=last-from; f=50*second/(t?t:1); if (f<worst) worst=f; from=last; i=0; } }

#ifdef NOWAIT /* for finding T_, see common/game.c */
	rasn=0; for (i=0;i<3;++i) { wait(); mode(M_DARK); t=now(); while (now()-t<50+(i>1?most_*4:0)); wait(); mode(M_WHITE); t=now(); while (now()-t<50); } while (1);
#endif
	DBG(1); t=now()-begin; from=steps*50; f=from/t; fps[k]=f*10+(from-f*t)*10/t; low[k]=worst; if (k==2) for (i=0;i<NMEN;++i) { ch=(ch<<1|ch>>15)^mx[i]; ck=(ck<<1|ck>>15)+mvx[i]+ch; ch+=mtm[i]; ck^=ch<<3; } else for (i=0;i<nact;++i) { ch=(ch<<1|ch>>15)^(u16)ax[i]; ck=(ck<<1|ck>>15)+ay[i]+ch; ch+=((u16)(u8)vx[i]<<8)+timer[i]; ck^=ch<<3; } ck+=rs;
	while (now()-start<SLOT); }
#pragma code-name(push,"ONCE")
#pragma rodata-name(push,"ONCE")
static const char T0[]="        BBC MICRO BENCHMARK";
static const char T1[]="\x87""Four scenes, 10 seconds each.";
static const char T2[]="\x87It plays by itself, nothing to press.";
static const char T3[]="\x86Take the time with a watch from the";
static const char T4[]="\x86""first scene to the result page.";
static const char T5[]="\x84Version";
static void title(void) { ch=ck=0; rasn=0; text(); high2(3,131,T0); at(1,8,T1); at(1,10,T2); at(1,13,T3); at(1,14,T4); at(1,22,T5); TX[22*40+10]='0'+VERSION; }
#pragma code-name(pop)
#pragma rodata-name(pop)
static void result(void) { u8 i; rasn=0; hush(); text(); high2(1,131,"RESULTS"); at(1,5,"\x86Scene       BBC FPS       lowest"); for (i=0;i<4;++i) { TX[(7+i)*40+1]=0x87; at(2,7+i,NAME[i]); number(23,7+i,fps[i],1); number(33,7+i,low[i],0); }
#ifndef DEBUG
	at(1,14,"\x83SCORE = 42000 / seconds with a watch"); at(1,15,"\x87""from the first scene to this page."); at(1,16,"\x87""42 seconds are full speed: 1000."); 
#endif
	at(1,19,"\x86SAME RUN CHECK"); hex(18,19,ch); hex(22,19,ck); at(1,20,ch==(u16)(EXPECT>>16)&&ck==(u16)EXPECT?"\x82""as it should be":"\x81NOT AS IT SHOULD BE"); at(1,23,"\x84Version");
#ifdef DEBUG
	for (i=0;i<8;++i) number(5+i*5,24,dbg[i],0);
#endif
	 TX[23*40+10]='0'+VERSION; }
void main(void) { u8 k; u16 t;
	if (PART>=0) { while (1) { scene(PART); } }
	t=now(); title(); while (now()-t<200); for (k=0;k<4;++k) scene(k); result(); while (1); }
