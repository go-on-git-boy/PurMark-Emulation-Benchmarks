/* game.c : the benchmark for home computers. Four scenes that always play the same; the same file for every computer.
   plat.h of the computer gives: the sizes, the pictures a second of each scene, now(), show(), look(), and how points get into its memory (one of the draw files) */
#include "plat.h"
#ifndef PART
#define PART -1
#endif
#ifndef VERSION
#define VERSION 1
#endif
/* how much there is of everything; a computer with little memory or time can say less in its plat.h */
#ifndef NSHIP
#define NSHIP 6
#endif
#ifndef NCAR
#define NCAR 12
#endif
#ifndef NBOT
#define NBOT 16
#endif
#ifndef NSHOT
#define NSHOT 10
#endif
#ifdef NOWAIT
#define WAITT
#else
#define WAITT while (now()-last<TICKS[k]);
#endif
#ifndef EXPECT
#define EXPECT 0
#endif
#define SLOT (HZ*10+HZ/2)
#define SETUP (HZ/2)
extern CONST s8 sine[256]; extern CONST u8 maze[256],race_v[],race_z[],hill[256]; extern CONST u8 race_w[]; extern CONST s8 ship[64*14]; extern CONST u16 ray[257]; extern CONST u8 fish[NS],gauge[256],scale1[136];
#define sn(a) (sine[(u8)(a)])
#define cs(a) (sine[(u8)((a)+64)])
#if NMEN<NBOT+NSHOT||NMEN%3
#error NMEN
#endif
#define BAND (NMEN/3)
static CONST u8 TICKS[4]={T_FLIGHT,T_RACE,T_CROWD,T_BATTLE};
static u16 rs; static s16 ax[NMEN],ay[NMEN]; static s8 vx[NMEN],vy[NMEN]; static u8 timer[NMEN],hit[NMEN],kind[NMEN],nact; static u16 step,steps; static u8 now_k;
#ifdef TIMES
u16 most[4];
#endif
#ifdef NOWAIT
#ifndef MSTEP
#define MSTEP 0
#endif
static u16 most_;
#endif
u16 ch,ck; static u16 fps[4]; static u8 low[4];
static u8 rnd(void) { rs=rs*5+0x3DB5; return rs>>8; }
#ifndef DRAWN
#define DRAWN	/* wait here for a helper chip that is still drawing */
#endif
#ifndef MUL
#define MUL(a,b) ((s16)(a)*(b))
#endif
#ifndef HILLSTEP
#define HILLSTEP(i) ((i)*(256/NS))
#endif
#ifndef MULU
#define MULU(a,b) ((u16)(a)*(u16)(b))
#endif
/* a word times a byte, / 256 */
#ifndef SCALE
static u16 SCALE(u16 w,u8 b) { return MULU((u8)(w>>8),b)+(MULU((u8)w,b)>>8); }
#endif
#ifndef ROWS_
#define ROWS_(a,b) for (;(a)<=(b);++(a)) { gy=a; row(); }
#endif
static void rect(s16 x0,s16 x1,s16 y0,s16 y1,u8 c) { if (x0<0) x0=0; if (x1>PW-1) x1=PW-1; if (y0<0) y0=0; if (y1>PH-1) y1=PH-1; if (x0>x1) return; gc=c; if (x0==0&&x1==PW-1) { ROWS_(y0,y1); return; } for (;y0<=y1;++y0) { gy=y0; gx0=x0; gx1=x1; span(); } }
#ifndef TEXT
static void text(u8 x,u8 y,u8 c,const char* t) { while (*t) { letter(x,y,c,*t); ++x; ++t; } }
#else
#define text(x,y,c,t) TEXT(x,y,c,t)
#endif
static CONST char* CONST NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static void hud(void) { 
#ifdef HUD
	HUD;
#else
	u8 i; for (i=0;i<HUDH;++i) { gy=PH+i; gx0=0; gx1=PW-1; gc=C_BLACK; span(); } hudtext(NAME[now_k]); gc=C_BAR; gx0=PW/2-1; gx1=PW/2+PW*7/16; gy=PH+HUDH/2-2; span(); gy=PH+HUDH/2+2; span();
#endif
}
static void bar(void) {
#ifdef BAR
	BAR((u8)(step*32/steps));
#else
	u8 i; gc=C_BAR; for (i=0;i<3;++i) { gy=PH+HUDH/2-1+i; gx0=PW/2-1; gx1=PW/2+(u16)(step+1)*(PW*7/16)/steps; span(); }
#endif
}

/* ---- FLIGHT: over a land that is made up on the way */
#define far_z (ROWS*24+31)
static u8 land[16][COLS],first,frac; static s16 px; static pos ox_,oy_, lx[COLS],ly[COLS],qx[7],qy[7];
static void hills(u8 r) { u8 i,*p=land[r&15]; for (i=0;i<COLS;++i) p[i]=i==COLS/2?rnd()&7:rnd()&31; }
static void flight_in(void) { u8 i; for (i=0;i<16;++i) hills(i); first=0; frac=0; px=0; nact=NSHIP+5; for (i=0;i<NSHIP;++i) { ax[i]=NSHIP>3?38+i*(180/(NSHIP-1)):60+i*64; ay[i]=27+(rnd()&31); vx[i]=(rnd()&1)?4:-4; vy[i]=2; timer[i]=rnd(); hit[i]=0; } for (;i<NSHIP+5;++i) { ax[i]=rnd(); ay[i]=8+(rnd()&15); vx[i]=vy[i]=0; timer[i]=hit[i]=0; } }
static void flight(void) { u8 i,k; s16 d; frac+=7; if (frac>23) { frac-=24; ++first; hills(first+15); } px=sn(step*4)>>2;
	for (i=0;i<NSHIP;++i) { timer[i]+=11; ax[i]+=vx[i]; ay[i]+=vy[i]; if (ax[i]<30||ax[i]>226) vx[i]=-vx[i]; if (ay[i]<20||ay[i]>70) vy[i]=-vy[i]; k=i==NSHIP-1?0:i+1; d=ax[i]-ax[k]; if (d<24&&d>-24) { d=ay[i]-ay[k]; if (d<16&&d>-16&&!hit[i]) { hit[i]=9; vx[i]=-vx[i]; } } if (hit[i]) --hit[i]; } }
static CONST u8 SL[18]={0,4,4,2,2,5,5,1,0,3,3,1,4,3,3,5,2,3};
#ifndef SLOPE
#define SLOPE(a,b) ((s32)(a)*256/(b)*256)
#define FAR(d,n) ((d)*(n))
#endif
#ifdef SOLID
/* a surface with 3 or 4 corners, any order of turning, filled */
static s16 fx_[4],fy_[4]; s16 el[PH],er[PH];
/* edges that go down leave their places in one table, edges that go up in the other */
static void edge(s16 x0,s16 y0,s16 x1,s16 y1) { s32 x,d; s16 n,*l=el; if (y0==y1) return; if (y0>y1) { n=x0; x0=x1; x1=n; n=y0; y0=y1; y1=n; l=er; } if (y1<0||y0>=PH) return; x=((s32)x0<<16)+0x8000; d=SLOPE((s16)(x1-x0),(s16)(y1-y0)); if (y0<0) { x+=FAR(d,(s16)-y0); y0=0; } if (y1>PH-1) y1=PH-1; l+=y0; n=y1-y0; do { *l++=x>>16; x+=d; } while (--n>=0); }
#ifndef SPANS
static void SPANS(s16 a,s16 b,u8 c) { gc=c; for (;a<=b;++a) { s16 l=el[a],r=er[a]; if (l>r) { s16 t=l; l=r; r=t; } if (l<0) l=0; if (r>PW-1) r=PW-1; if (l<=r) { gy=a; gx0=l; gx1=r; span(); } } }
#endif
static void fill(u8 n,u8 c) { u8 i,j; s16 a=PH,b=-1; for (i=0;i<n;++i) { if (fy_[i]<a) a=fy_[i]; if (fy_[i]>b) b=fy_[i]; } if (a==b||b<0||a>=PH) return; if (a<0) a=0; if (b>PH-1) b=PH-1; for (i=0;i<n;++i) { j=i+1==n?0:i+1; edge(fx_[i],fy_[i],fx_[j],fy_[j]); } SPANS(a,b,c); }
static s16 sx_[2][COLS],sy_[2][COLS];
#endif
static void flight_out(void) { u8 r,i,z,a; u16 s; s16 x,y,x0; const u8* p; const s8* q; SKY(0);
	SPR(S_SUN,X(206),Y(4)); for (i=NSHIP;i<NSHIP+5;++i) { x=(u8)(ax[i]-(px>>1)); SPR(S_CLOUD,X(x)-CLOUD_W/2,Y(ay[i])); }
	DRAWN; for (r=ROWS;r;) { --r; z=r*24+32-frac; p=land[(first+r)&15]; s=scale1[z>>1];
#ifdef SOLID
		for (i=0;i<COLS;++i) { s32 v=(s32)(s16)((s16)i*40-(COLS/2)*40-px)*s; sx_[r&1][i]=PW/2+(s16)(PW==320?(v*4+v)>>7:v*PW>>13); y=68+((s16)(44-p[i])*s>>6); sy_[r&1][i]=Y(y); }
		if (r<ROWS-1) for (i=0;i<COLS-1;++i) { const u8* n=land[(first+r+1)&15]; s16 d; u8 o=r&1,b=!o; if ((sx_[o][i]>=PW&&sx_[b][i]>=PW)||(sx_[o][i+1]<0&&sx_[b][i+1]<0)) continue; fx_[0]=sx_[o][i]; fy_[0]=sy_[o][i]; fx_[1]=sx_[o][i+1]; fy_[1]=sy_[o][i+1]; fx_[2]=sx_[b][i+1]; fy_[2]=sy_[b][i+1]; fx_[3]=sx_[b][i]; fy_[3]=sy_[b][i]; d=((s16)(p[i]+n[i]-p[i+1]-n[i+1])>>2)+((s16)(n[i]-p[i])>>2)+3; if (d<0) d=0; if (d>7) d=7; fill(4,LANDC[d]); if (!r) { x=(s16)d; for (a=0;a<2;++a) { fx_[3-a]=fx_[a]*2-PW/2; fy_[3-a]=PH+20; } fill(4,LANDC[x]); } }
#else
		x0=-(COLS/2)*40-px; for (i=0;i<COLS;++i,x0+=40) { y=x0<0?-x0:x0; { u16 v=y>255?0xFFFF:MULU((u8)y,(u8)s); v>>=5; if (v>400) v=400; x=x0<0?128-(s16)v:128+(s16)v; } if (x<0) x=0; if (x>255) x=255; y=68+(u8)(MULU((u8)(44-p[i]),(u8)s)>>6); if (y>159) y=159;
			gx1=X(x); gy1=Y(y); if (i&&!(gx1==ox_&&(gx1==0||gx1==PW-1))) { gx0=ox_; gy=oy_; gx1=X(x); gy1=Y(y); line(C_GRID); } if (r<ROWS-1&&!((pos)X(x)==lx[i]&&(lx[i]==0||lx[i]==PW-1))) { gx0=lx[i]; gy=ly[i]; gx1=X(x); gy1=Y(y); line(C_GRID); } ox_=lx[i]=X(x); oy_=ly[i]=Y(y); }
#endif
	}
	for (r=0;r<NSHIP;++r) { a=(u8)(sn(timer[r])>>3); if (hit[r]) { a=hit[r]*28; SPR(S_BLAST,X(ax[r])-BLAST_W/2,Y(ay[r])-BLAST_H/2); DRAWN; } q=ship+(PW<100?(a>>4)&15:(a>>2)&63)*14; for (i=0;i<7;++i) { x=ax[r]+q[0]; y=ay[r]+q[1]; q+=2; if (x<0) x=0; if (x>255) x=255; if (y<0) y=0; qx[i]=X(x); qy[i]=Y(y); }
#ifdef SOLID
		{ static CONST u8 T[5][4]={{0,4,3,3},{1,3,5,5},{0,3,1,1},{4,2,3,3},{5,3,2,2}}; for (i=0;i<5;++i) { for (a=0;a<3;++a) { fx_[a]=qx[T[i][a]]; fy_[a]=qy[T[i][a]]; } fill(3,SHIPC[r%3][i&1]); } }
#endif
		for (i=0;i<18;) { a=SL[i++]; gx0=qx[a]; gy=qy[a]; a=SL[i++]; gx1=qx[a]; gy1=qy[a]; line(C_SHIP); } } }

/* ---- RACE: a road that bends */
static s16 bend,curve; static u8 way8; static u8 place[96]; static u16 ground;
static void race_in(void) { u8 i; bend=0; curve=0; way8=0; ground=0; nact=NCAR; for (i=0;i<NCAR;++i) { kind[i]=i>=NCAR/2; ax[i]=i<NCAR/2?(s16)(i%3)*30-30:i&1?84:-84; ay[i]=60+i*(NCAR>6?33:70); vy[i]=i<NCAR/2?3+i%3:9; vx[i]=0; timer[i]=rnd(); hit[i]=0; } }
static void race(void) { u8 i,k; s16 d; if (!(step&15)) bend=(s16)(rnd()&15)*40-300; if (curve<bend) curve+=40; else if (curve>bend) curve-=40; way8+=7; ground+=curve>>6;
	for (i=0;i<NCAR;++i) { ay[i]-=vy[i]; if (ay[i]<26) ay[i]+=400; if (i<NCAR/2) { for (k=0;k<NCAR/2;++k) if (k!=i) { d=ay[k]-ay[i]; if (d<30&&d>-30) { d=ax[k]-ax[i]; if (d<24&&d>-24) { if (!hit[i]) hit[i]=12; vx[i]=d>0?-3:3; } } } if (hit[i]) --hit[i]; else if (!(++timer[i]&15)) { vx[i]=(rnd()&1)?2:-2; vy[i]=2+(rnd()&3); } if (step&1) ax[i]+=vx[i]; if (ax[i]>34) { ax[i]=34; vx[i]=-2; } if (ax[i]<-34) { ax[i]=-34; vx[i]=2; } } } }
/* a row of hills from the table, going by at off */
static void ridge(u8 off,s16 base,u8 shift,u8 c) { u8 i,h; pos y,oy=0; for (i=0;i<=NS;++i) { h=hill[(u8)(off+HILLSTEP(i))]>>shift; y=Y(base-h); if (i) { gstrip=i-1; gy=y>oy?y:oy; gy1=Y(base)-1; strip(c); gx0=(i-1)*(PW/NS); gx1=i*(PW/NS)-1; gy=oy; gy1=y; line(C_RIDGE); } oy=y; } }
static void race_out(void) { u8 i,j,k,y,s,l,o[NCAR],z; s16 x,a,b,w,wx=0,wy=0x4000; 
	for (i=96;i;) { --i; wx+=curve; wy+=wx>>7; place[i]=wy>>7; }
	SKY(1); ridge((u8)ground,64,0,C_HILL);
	for (l=0;l<RL;++l) { gy=PH-RL+l; z=race_z[l]+way8; x=X(place[race_v[l]]); w=race_w[l]; gx0=0; gx1=PW-1; gc=z&16?C_GRASS1:C_GRASS2; row(); a=x-w; b=x+w; k=w>>3; if (a<0) a=0; if (b>PW-1) b=PW-1; if (a<=b) { gx0=a; gx1=b; gc=z&8?C_EDGE1:C_EDGE2; span(); } a=x-w+k+1; b=x+w-k-1; if (a<0) a=0; if (b>PW-1) b=PW-1; if (a<=b) { gx0=a; gx1=b; gc=C_ROAD; span(); } if (z&8) { k>>=1; a=x-k; b=x+k; if (a<0) a=0; if (b>PW-1) b=PW-1; if (a<=b) { gx0=a; gx1=b; gc=C_MARK; span(); } } }
	for (i=0;i<NCAR;++i) { for (j=i;j&&ay[o[j-1]]<ay[i];--j) o[j]=o[j-1]; o[j]=i; }
	for (i=0;i<NCAR;++i) { k=o[i]; if (ay[k]>380) continue; y=2600/ay[k]-6; if (y>93) y=93; x=place[y]+(MUL(ax[k],(s16)(y+4))>>6); s=y>58?0:y>26?1:y>12?2:3; if (x<-30||x>285) continue; j=(kind[k]?S_TREE:S_CAR)+s; SPR(j,X(x)-(s16)spr_w[j]/2,Y((s16)65+y)-(s16)spr_h[j]); }
	SPR(S_CAR,X(128+(curve>>4))-(s16)spr_w[S_CAR]/2,PH-2-(s16)spr_h[S_CAR]); }

/* ---- CROWD: figures over a ground that goes by, the hills at another speed */
static u16 way;
static CONST s16 LEDGE[6][3]={{0,70,104},{96,60,76},{190,50,104},{280,80,76},{390,60,104},{460,40,76}};
static CONST u8 BY[3]={50,78,122};
static void crowd_in(void) { u8 i; way=0; nact=NMEN; for (i=0;i<NMEN;++i) { ax[i]=(i%BAND)*(248/BAND)+5+(rnd()&7); ay[i]=0; kind[i]=i/BAND; vx[i]=(rnd()&1)?2:-2; if (!(rnd()&3)) vx[i]*=2; vy[i]=0; timer[i]=rnd(); hit[i]=0; } }
static void crowd(void) { u8 i,k,e=0,b=0; s16 a,d; way+=3; for (i=0;i<NMEN;++i) { if (i==e) { b=e; e+=BAND; } a=ax[i]+vx[i]-1; if (a<0) a+=256; else if (a>255) a-=256; ax[i]=a; if (vy[i]) { ay[i]+=vy[i]; ++vy[i]; if (ay[i]>=0) { ay[i]=0; vy[i]=0; } else if (!vy[i]) vy[i]=1; } else if (!(rnd()&31)) vy[i]=-5; if (hit[i]) { --hit[i]; continue; } if ((++timer[i]+i)&3) continue; for (k=b;k<e&&k<NMEN;++k) if (k!=i) { d=a-ax[k]; if (d<16&&d>-16) { vx[i]=-vx[i]; hit[i]=12; break; } } } }
static void crowd_out(void) { u8 i,j; s16 x,y; SKY(2); ridge((u8)(way>>2),96,0,C_HILL2);
	rect(0,PW-1,Y(96),PH-1,C_AIR); for (i=0;i<6;++i) { x=LEDGE[i][0]-(s16)(way&511); if (x<-128) x+=512; if (x>255||x+LEDGE[i][1]<0) continue; y=LEDGE[i][2]; rect(X(x),X(x+LEDGE[i][1]),Y(y),Y(y+2),C_TOP); rect(X(x),X(x+LEDGE[i][1]),Y(y+3),Y(y+8),C_BLOCK); }
	rect(0,PW-1,Y(144),Y(147),C_TOP); rect(0,PW-1,Y(148),PH-1,C_BLOCK); for (i=0;i<9;++i) { x=(s16)i*32-(s16)(way&31); if (x>=0&&x<256) rect(X(x),X(x),Y(148),Y(153),C_BLACK); x+=16; if (x>=0&&x<256) rect(X(x),X(x),Y(154),PH-1,C_BLACK); } gc=C_BLACK; rect(0,PW-1,Y(153),Y(153),C_BLACK);
	for (i=0;i<NMEN;++i) { j=((vx[i]<0?4:0)+((timer[i]>>1)&3)); SPRC(S_MAN+j,X(ax[i])-MAN_W/2,Y(BY[kind[i]]+22+ay[i])-MAN_H,(hit[i]&4)?8:i&7); } }

/* ---- BATTLE: through a maze, a ray for every strip */
#define wall(x,y) maze[(u8)((y)<<4|(x))]
static u8 turn; static u16 yaw,mx,my; static s16 dz[NBOT+NSHOT],dl[NBOT+NSHOT]; static u8 od[NBOT+NSHOT],depth[NS];
static void battle_in(void) { u8 k,x,y; mx=my=0x180; yaw=256; turn=0; nact=NBOT+NSHOT; for (k=0;k<nact;++k) { hit[k]=0; timer[k]=0; vx[k]=vy[k]=0; kind[k]=k>=NBOT; ax[k]=ay[k]=0; if (k<NBOT) { do { x=rnd()&15; y=rnd()&15; } while (wall(x,y)||x+y<5); ax[k]=(s16)x<<8|128; ay[k]=(s16)y<<8|128; timer[k]=rnd()&3; } } }
static u8 go(s16* xx,s16* yy,u8 d,u8 v) { s16 a=(d&1)?*yy:*xx,b; b=(s16)v+(v>>1)+60; if (d&2) b=-b; b+=a; if ((d&1)?wall((u8)(*xx>>8),(u8)(b>>8)):wall((u8)(b>>8),(u8)(*yy>>8))) return 1; if (d&2) a-=v; else a+=v; if (d&1) *yy=a; else *xx=a; return 0; }
static CONST u8 SIDE[4]={16,255,240,1};
static void battle(void) { u8 i,k; s16 d; if (turn) { --turn; yaw=(yaw+64)&1023; } else { k=yaw>>8; if (go((s16*)&mx,(s16*)&my,k,130)) turn=maze[(u8)(((u8)(my>>8)<<4|(u8)(mx>>8))+SIDE[k])]?12:4; }
	for (i=0;i<nact;++i) { if (i<NBOT) { if (go(&ax[i],&ay[i],timer[i],40)) timer[i]=rnd()&3; if (hit[i]) { hit[i]--; continue; } d=ax[i]-(s16)mx; if (d<900&&d>-900) { d=ay[i]-(s16)my; if (d>900||d<-900) d=1000; } if (d>900||d<-900) { if (!((step+i)&7)) { ax[i]=mx; ay[i]=my; for (k=4;k;--k) go(&ax[i],&ay[i],yaw>>8,250); } continue; } hit[i]=15; for (k=NBOT;k<nact;++k) if (!timer[k]) { timer[k]=12; ax[k]=ax[i]; ay[k]=ay[i]; d=(s16)mx-ax[i]; vx[k]=d>>4; d=(s16)my-ay[i]; vy[k]=d>>4; break; } }
		else if (timer[i]) { --timer[i]; ax[i]+=(s16)vx[i]*2; ay[i]+=(s16)vy[i]*2; if (wall((u8)(ax[i]>>8),(u8)(ay[i]>>8))) timer[i]=0; } } }
static CONST u8 PAINT[8]={0,C_WALL1,C_WALL2,C_WALL3,0,C_WALL4,C_WALL5,C_WALL6};
#ifndef RAYS
#if PH>255
typedef s16 high;
#else
typedef u8 high;
#endif
#ifndef BRICKS
#define BRICKS 13   /* nearer walls show their bricks */
#endif
#ifndef BRICK
#define BRICK C_BLACK
#endif
static u8 turn_[NS];   /* how far each strip is to the side */
static void rays(void) { u8 col,u,q,a,c,side; high h; u16 ang,wx,wy,ex,ey; s8 ix,iy;
	for (col=0;col<NS;++col) { ang=(yaw-64+turn_[col])&1023; q=ang>>8; a=(u8)ang; if (q&1) { if (a) { wy=ray[256-a]; wx=ray[a]; } else { wy=256; wx=ray[0]; } } else { wy=ray[a]; wx=ray[256-a]; }
		c=(u8)(my>>8)<<4|(u8)(mx>>8); if (q==1||q==2) { ix=-1; ex=SCALE(wx,(u8)mx); } else { ix=1; ex=SCALE(wx,(u8)~(u8)mx); } if (q>=2) { iy=-16; ey=SCALE(wy,(u8)my); } else { iy=16; ey=SCALE(wy,(u8)~(u8)my); }
		while (1) { if (ex<ey) { c+=ix; side=maze[c]; if (side) { ey=ex; u=(u8)my+(u8)(MUL((s8)(ey>>4),sn(ang>>2))>>3); break; } ex+=wx; } else { c+=iy; side=maze[c]; if (side) { side|=4; u=(u8)mx+(u8)(MUL((s8)(ey>>4),cs(ang>>2))>>3); break; } ey+=wy; } }
		ey=SCALE(ey,fish[col]); if (ey>0xFF0) ey=0xFF0; h=ey<0x400?gauge[(u8)(ey>>2)>>1]:gauge[128+(ey>>5)]; depth[col]=h; gstrip=col; a=80-h; h=Y((s16)80+h);
		gy=0; gy1=Y(a); if (gy1) { --gy1; strip(C_CEIL); } gy=Y(a); gy1=h-1; if (depth[col]<BRICKS) strip(PAINT[side&7]); else { high t=gy,n=gy1+1-gy; u8 b; c=PAINT[side&7]; u>>=5; q=n>>5; ex=0; for (b=1;b<9;++b) { high e; ex+=n; e=b==8?h:t+(high)(ex>>3); if (b&1) { a=e; continue; } gy1=e-1; if (u==((b>>1)&1?0:4)) { strip(BRICK); gy=e; continue; } gy1=e-2-q; strip(c); gy=e-1-q; gy1=e-1; strip(BRICK); gy=e; } } if (h<PH) { gy=h; gy1=PH-1; strip(C_FLOOR); } } }
#endif
static void battle_out(void) { u8 i,j,m,s; s16 x,y,z,l,f; s8 c=cs(yaw>>2),e=sn(yaw>>2); SKY(3); rays(); m=0;
	for (i=0;i<nact;++i) { if (i>=NBOT&&!timer[i]) continue; x=(ax[i]-(s16)mx)>>4; y=(ay[i]-(s16)my)>>4; if (x>120||x<-120||y>120||y<-120) continue; z=(MUL(x,c)>>7)+(MUL(y,e)>>7); l=(MUL(y,c)>>5)-(MUL(x,e)>>5); if (z<6) continue; dz[i]=z; dl[i]=l; for (j=m;j&&dz[od[j-1]]<z;--j) od[j]=od[j-1]; od[j]=i; ++m; }
	for (j=0;j<m;++j) { i=od[j]; z=dz[i]; l=128+(dl[i]>>1)*(NEAR/2)/z; if (l<0||l>255) continue; f=z<9?80:700/z; if (depth[(u8)(MULU(l,NS)>>8)]>f) continue; if (i<NBOT) { s=S_ROBOT+(f>=40?0:f>=22?1:2); y=80+f; if (y>158) y=158; SPR(s,X(l)-(s16)spr_w[s]/2,Y(y)-(s16)spr_h[s]); } else { s=S_SHOT+(f<26); SPR(s,X(l)-(s16)spr_w[s]/2,Y(80)-(s16)spr_h[s]/2); } } }

/* ---- pages */
static void number(u8 x,u8 y,u8 c,u16 v,u8 point) { char b[8]; u8 i=7,k=0; b[7]=0; do { b[--i]='0'+(u8)(v%10); v/=10; if (++k==point) b[--i]='.'; } while (v||k<=point); x+=i; x-=7; text(x,y,c,b+i); }
static void hex(u8 x,u8 y,u8 c,u16 v) { char b[5]; u8 i=4,k; b[4]=0; while (i--) { k=(u8)v&15; b[i]=k<10?'0'+k:'A'+k-10; v>>=4; } text(x,y,c,b); }
static void picture(u8 k) { if (k==0) flight_out(); else if (k==1) race_out(); else if (k==2) crowd_out(); else battle_out(); }
static void scene(u8 k) { u16 start,from,last,first_; u8 worst=99,i=0,sec; u16 t,f; start=now(); hush(); blank(); rs=(u16)k*7919+1; step=0; now_k=k; look(k); 
	steps=HZ*10/TICKS[k];
#ifdef NOWAIT
	steps=NOWAIT;
#endif
	 sec=(HZ+TICKS[k]/2)/TICKS[k]; if (!sec) sec=1; if (k==0) flight_in(); else if (k==1) race_in(); else if (k==2) crowd_in(); else battle_in(); hud(); song(1);
	while (now()-start<SETUP); from=last=first_=now();
	for (;step<steps;++step) { if (k==0) flight(); else if (k==1) race(); else if (k==2) crowd(); else battle(); picture(k);
#ifdef FLIP
		if (step<2) hud();
#endif
		DRAWN; bar(); show();
#ifdef NOWAIT
		{ u16 w=now()-last; if (step>=(MSTEP)&&w>most_) most_=w; }
#endif
#ifdef TIMES
		{ u16 w=now()-last; if (w>most[k]) most[k]=w; }
#endif
		WAITT last=now(); if (++i==sec) { t=last-from; f=(u16)(HZ*sec)/(t?t:1); if (f<worst) worst=f; from=last; i=0; } }
	t=now()-first_; from=steps*HZ; f=from/t; fps[k]=f*10+(from-f*t)*10/t; low[k]=worst;
	for (i=0;i<nact;++i) { ch=(ch<<1|ch>>15)^(u16)ax[i]; ck=(ck<<1|ck>>15)+(u16)ay[i]+ch; ch+=((u16)(u8)vx[i]<<8)+timer[i]; ck^=ch<<3; } ck+=rs; DRAWN; ch^=pixels();
	while (now()-start<SLOT); }
#ifdef PAGES20
#include "pages20.h"
#else
static void result(void) { u8 i; hush(); blank(); look(4); PAGE(); text(1,0,C_T1,MACHINE " BENCHMARK: RESULTS"); text(1,2,C_T2,"Scene        FPS    lowest"); for (i=0;i<4;++i) { text(1,3+i,C_T0,NAME[i]); number(17,3+i,C_T0,fps[i],1); number(27,3+i,C_T0,low[i],0); }
	text(1,8,C_T1,"SCORE = 42000 / seconds"); text(1,9,C_T0,"with a watch, from the first"); text(1,10,C_T0,"scene to this page. 42 seconds"); text(1,11,C_T0,"are full speed: 1000."); text(1,13,C_T2,"SAME RUN CHECK"); hex(17,13,C_T0,ch); hex(21,13,C_T0,ck);
	if (ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT)) text(1,14,C_T3,"as it should be"); else text(1,14,C_T4,"NOT AS IT SHOULD BE"); text(1,15,C_T2,"Version"); number(10,15,C_T2,VERSION,0);
#ifdef TIMES
	for (i=0;i<4;++i) number(15+i*5,15,C_T0,most[i],0);
#endif
	show(); }
static void title(void) { look(4); PAGE(); text(1,0,C_T1,MACHINE " BENCHMARK"); text(1,4,C_T0,"Four scenes, 10 seconds each."); text(1,6,C_T0,"It plays by itself,"); text(1,7,C_T0,"nothing to press."); text(1,9,C_T2,"Take the time with a watch"); text(1,10,C_T2,"from the first scene"); text(1,11,C_T2,"to the result page."); text(1,14,C_T2,"Version"); number(10,14,C_T2,VERSION,0); show(); }
#endif
void main_(void) { u8 k; u16 t; ch=ck=0; for (k=0;k<NS;++k) turn_[k]=(u16)k*128/NS;
#if PART+1>0
#ifdef NOWAIT /* for finding T_: the time between the last two changes of the screen, less that of the two before, is four times the slowest picture */
	scene(PART); t=now(); while (now()-t<HZ); for (k=0;k<3;++k) { DRAWN; blank(); t=now(); while (now()-t<(u16)HZ+(k>1?most_*4:0)); look(PART); rect(0,PW-1,0,PH-1,C_BAR); show(); t=now(); while (now()-t<HZ); } while (1);
#endif
	while (1) scene(PART);
#endif
	t=now(); title(); while (now()-t<HZ*4); for (k=0;k<4;++k) scene(k); result(); while (1) IDLE; }
