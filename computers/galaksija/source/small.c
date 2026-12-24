/* small.c : the benchmark for 5 KB. Four scenes that always play the same, on a picture of W by H blocks. A shorter one of common/small.c */
#include "plat.h"
#ifndef PART
#define PART -1
#endif
#ifndef EXPECT
#define EXPECT 0
#endif
u8 buf[SB*H]; static u16 rs,ch; static u8 step; static u8 fps[4];
#ifdef TIMES
static u8 most[4];
#endif
#ifdef NOWAIT
static u8 most_;
#endif
static const u8 TICKS[4]={T_FLIGHT,T_RACE,T_CROWD,T_BATTLE};
static const s8 WAVE[32]={0,12,24,36,45,53,59,63,64,63,59,53,45,36,24,12,0,-12,-24,-36,-45,-53,-59,-63,-64,-63,-59,-53,-45,-36,-24,-12};
static const u8 MAN[8]={0x18,0x3C,0x18,0x7E,0x99,0x18,0x24,0x66}, CAR[8]={0x00,0x3C,0x42,0xFF,0xFF,0xDB,0xE7,0xC3}, ROBOT[8]={0x3C,0x24,0x3C,0xFF,0xBD,0xBD,0x24,0x66};
const u8 MAZE[8]={0x11,0x40,0x04,0x31,0x80,0x46,0x18,0x02};
#define sn(a) WAVE[(u8)(a)&31]
static u8 rnd(void) { rs=rs*5+0x3DB5; return rs>>8; }
/* tiny80.s; the corners of what comes next; pat: four bits for a square of two by two */
extern s8 x0,y0,x1,y1; extern u8 pat; extern s16 mx,my,mlx,mly; void put(u8 x,u8 y); void fill(void); void line(void); u8 march(void);
static void rect(u8 p) { pat=p; fill(); }
/* a picture made as large as s blocks, its middle at x0 and its feet at y0 */
static void draw(const u8* p,u8 s) { u8 x,y,i,j,e,f=0,b; x=x0-(s>>1); y=y0-s; for (j=s;j;--j,++y) { e=0; b=*p; for (i=0;i<s;++i) { if (b&0x80) put(x+i,y); for (e+=8;e>=s;e-=s) b<<=1; } for (f+=8;f>=s;f-=s) ++p; } }

#define N 16
static s16 ax[N],ay[N]; static s8 vx[N],vy[N]; static s8 bend; static u8 yaw,turn;
#define MX ax[0]
#define MY ay[0]
static void hills(u8 off) { u8 x; for (x=0;x<W;++x) { x0=x1=x; y1=y0; y0-=8+(sn(x+off)>>4); rect(1); put(x,y0); y0=y1; } }

static void flight(void) { u8 r,i,z; s8 lx[7],ly[7]; s16 a;
	for (r=8;r;) { --r; z=r*8+10-(step&7); for (i=0;i<7;++i) { a=((s16)i*28-84-(sn(step)>>2))*14/z; x0=a<-32?0:a>31?63:32+a; rs=(u16)(u8)((step>>3)+r)*77+i*151; y0=15+(u8)((14-((rnd()^i)&7))*26)/z; if (i) { x1=lx[i-1]; y1=ly[i-1]; line(); } if (r<7) { x1=lx[i]; y1=ly[i]; line(); } lx[i]=x0; ly[i]=y0; } }
	for (i=0;i<4;++i) { z=step*2+i*13; r=8+i*16+(sn(z)>>3); x0=r-6; y0=8+(sn(z+9)>>4); x1=r+6; y1=8-(sn(z+9)>>4); line(); x0=r; y0=3; line(); x1=r-6; y1=8+(sn(z+9)>>4); line(); } }

static void race(void) { u8 y,i,d,w; s8 c; y0=15; hills(step); if (!(step&7)) turn=rnd()&15; bend+=bend<(s8)turn-8?1:-1;
	for (y=15;y<H;++y) { d=y-13; w=H-1-y; c=32+((s16)bend*(u8)(w*w>>3)>>5); w=(300/d+step*4)&8?6:7; y0=y1=y; x0=0; x1=c-d; rect(w); x0=c+d; x1=W-1; rect(w); if (w&1) put(c,y); }
	for (i=1;i<7;++i) { ax[i]-=1+(i&3); if (ax[i]<10) ax[i]+=90; d=180/(u8)ax[i]; y0=15+d; w=H-1-y0; x0=32+((s16)bend*(u8)(w*w>>3)>>5)+((i&3)-1)*(d>>1); if (y0<H) draw(CAR,(d>>1)+3); } x0=32+bend; y0=H-1; draw(CAR,13); }

static void crowd(void) { u8 i; y0=28; hills(step); x0=0; x1=W-1; y0=39; y1=39; rect(15); y0=40; y1=44; rect(step&1?6:9);
	for (i=0;i<N;++i) { x0=ax[i]=(ax[i]+vx[i])&63; if (!vy[i]&&!(rnd()&7)) vy[i]=1; if (vy[i]) { ay[i]+=vy[i]-5; if (++vy[i]>9) vy[i]=0; } y0=(i&1?39:28)+ay[i]; draw(MAN,8); if (x0==(ax[(i+2)&(N-1)]&63)) vx[i]=-vx[i]; } }

static void battle(void) { static u8 deep[W/2]; u8 i,n,h; s16 c,e,x,y,z,l; 
	if (turn) { --turn; ++yaw; } c=sn(yaw+8); e=sn(yaw); if (!turn) { mx=MX; my=MY; mlx=c*3; mly=e*3; if (march()<2) turn=8; else { MX+=c; MY+=e; } }
	for (i=0;i<W/2;++i) { h=i*2-32; z=(s8)h; mlx=(c*2-(e*z>>5))>>2; mly=(e*2+(c*z>>5))>>2; mx=MX; my=MY; deep[i]=n=march(); h=180/(u8)(n+4); if (h>22) h=22; x0=i*2; x1=x0+1; y0=22-h; y1=22+h; rect((u8)((mx>>8)^(my>>8))&1?7:6); }
	for (i=1;i<9;++i) { x=((ax[i]-MX+0x400)&0x7FF)-0x400>>3; y=((ay[i]-MY+0x400)&0x7FF)-0x400>>3; z=(x*c+y*e)>>6; l=(y*c-x*e)>>6; if (z<10) continue; x=32+l*32/z; if (x<0||x>=W) continue; n=z/4+1; if (deep[(u8)x>>1]<n) continue; h=180/(u8)(n+4); x0=x; y0=22+h; draw(ROBOT,h); } }

/* ---- pages */
static const char NAME[4][7]={"FLIGHT","RACE","CROWD","BATTLE"};
static void (*const SCENE[4])(void)={flight,race,crowd,battle};
void main_(void) { u8 i,k,steps; char b[5]; u16 start,first,last,t,*p; ch=0; b[4]=0;
	look(4); type(1,1,MACHINE " BENCHMARK 2"); type(1,4,"FOUR SCENES, 10 SECONDS EACH."); type(1,7,"TIME FLIGHT TO RESULTS"); type(1,8,"WITH A WATCH."); t=now(); while (now()-t<HZ*4);
	for (k=0;k<4;++k) { 
#if PART+1>0
		k=PART;
#endif
		start=now(); rs=k*7919+1; look(k); type(0,PAGES-1,NAME[k]); bend=turn=yaw=0; for (i=0;i<N;++i) { ax[i]=rnd()&63; ay[i]=vy[i]=0; if (k==3) { ax[i]=0x380+(i<<8); ay[i]=0x240+i*32; } vx[i]=rnd()&2?1:-1; } steps=HZ*10/TICKS[k]; first=last=now();
		
#ifdef NOWAIT
		steps=NOWAIT; most_=0;
#endif
		for (step=0;step<steps;++step) { memset(buf,0,sizeof buf); SCENE[k](); show(); gauge((u8)((u16)step*16/steps));
#ifdef TIMES
			t=now()-last; if (t>most[k]) most[k]=t;
#endif

#ifdef NOWAIT
			t=now()-last; if (t>most_) most_=t;
#else
			while (now()-last<TICKS[k]);
#endif
			last=now(); }
#ifdef NOWAIT
		for (i=0;i<3;++i) { look(k); t=now(); while (now()-t<HZ+(i>1?most_*4:0)); memset(buf,255,sizeof buf); show(); t=now(); while (now()-t<HZ); } while (1);
#endif

		t=last-first; fps[k]=(u16)steps*HZ*2/(t/5); for (i=0;i<N;++i) ch=(ch<<1|ch>>15)^ax[i]+ay[i]; for (t=0;t<sizeof buf;++t) ch=(ch<<1|ch>>15)+buf[t]; while (now()-start<HZ*10+HZ/2); }
	look(4); type(1,1,"RESULTS"); type(12,1,"FPS"); for (i=0;i<4;++i) { type(1,3+i,NAME[i]); b[0]='0'+fps[i]/10; b[1]='.'; b[2]='0'+fps[i]%10; b[3]=0; type(12,3+i,b); 
#ifdef TIMES
		b[0]='0'+most[i]/10; b[1]='0'+most[i]%10; type(20,3+i,b); b[1]='.';
#endif
	}
#ifndef TIMES
	type(1,8,"SCORE: 42000 / SECONDS"); i=4; t=ch; do { k=t&15; b[--i]=k<10?'0'+k:'A'-10+k; t>>=4; } while (i); type(1,10,"CHECK"); type(7,10,b); type(12,10,ch==(u16)(EXPECT)?"RIGHT":"WRONG"); type(1,12,"VERSION 2");
#endif
	while (1); }
