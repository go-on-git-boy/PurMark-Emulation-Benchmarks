/* small.c : the benchmark for computers with very little memory. Four scenes that always play the same, on a picture of W by H blocks.
   plat.h of the computer gives: W, H, SB (bytes a line), HZ, MACHINE, the ticks of each scene, now(), show(), look(), type(), gauge(), and big[] or small sizes */
#include "plat.h"
#ifndef PART
#define PART -1
#endif
#ifndef EXPECT
#define EXPECT 0
#endif
#define SLOT (HZ*10+HZ/2)
#define SETUP (HZ/2)
#ifdef FASTZ
extern u8 buf[SB*H];
#else
u8 buf[SB*H];
#endif
static u16 rs,ch,ck,step,steps; static u8 k_; static u16 fps[4]; static u16 low[4];
#ifdef TIMES
static u16 most[4];
#endif
#ifdef NOWAIT
static u16 most_;
#endif
static const u8 TICKS[4]={T_FLIGHT,T_RACE,T_CROWD,T_BATTLE};
static const s8 WAVE[64]={0,6,12,19,24,30,36,41,45,49,53,56,59,61,63,64,64,64,63,61,59,56,53,49,45,41,36,30,24,19,12,6,0,-6,-12,-19,-24,-30,-36,-41,-45,-49,-53,-56,-59,-61,-63,-64,-64,-64,-63,-61,-59,-56,-53,-49,-45,-41,-36,-30,-24,-19,-12,-6};
/* own small pictures, 8 by 8 */
static const u8 MAN[2][8]={{0x18,0x3C,0x18,0x7E,0x99,0x18,0x24,0x66},{0x18,0x3C,0x18,0x7F,0x98,0x18,0x18,0x18}}, CAR[8]={0x00,0x3C,0x42,0xFF,0xFF,0xDB,0xE7,0xC3}, ROBOT[8]={0x3C,0x24,0x3C,0xFF,0xBD,0xBD,0x24,0x66}, CLOUD[8]={0,0x18,0x3C,0x7E,0xFF,0xFF,0,0};
const u8 MAZE[8]={0x11,0x40,0x04,0x31,0x00,0x46,0x10,0x02};
#define sn(a) WAVE[(u8)(a)&63]
static u8 rnd(void) { rs=rs*5+0x3DB5; return rs>>8; }
/* how much there is of everything */
#define NROW 8
#define NCOL 7
#define NSHIP 6
#define NCAR 8
#define NMAN 24
#define NBOT 10
#define NMAX 24
#define FAR 120
/* corners of what comes next (fx1, fy1: the last points inside) and its pattern: four bits for a square of two by two */
u8 fx0,fx1,fy0,fy1,fpat;
#ifdef FASTZ	/* the same in small80.s */
void fill(void); void line_(void); void eight(void); void column(void); u8 march(void); extern const u8* fsrc; extern s16 mlx,mly,mx,my; extern s8 lx0,ly0,lx1,ly1;
#else
static const u8 BIT[8]={128,64,32,16,8,4,2,1}, LEFT[8]={255,127,63,31,15,7,3,1}, RIGHT[8]={128,192,224,240,248,252,254,255};
static const u8 TWO[4]={0,0xAA,0x55,0xFF};
static void fill(void) { u8 a=fx0>>3,n=(fx1>>3)-a,l=LEFT[fx0&7],r=RIGHT[fx1&7],y=fy0,m,o; u8 *p=buf+(u16)y*SB+a,*q; if (!n) l&=r;
	do { m=TWO[(y&1?fpat>>2:fpat)&3]; q=p; o=*q; *q=o&~l|m&l; if (n) { u8 k=n; while (--k) *++q=m; ++q; o=*q; *q=o&~r|m&r; } p+=SB; } while (y++!=fy1); }
static s8 lx0,ly0,lx1,ly1;
static void line_(void) { s8 x=lx0,y=ly0,sy=1; u8 dx,dy,n,e; u8 *p,m; s16 up=SB; if (x>lx1) { x=lx1; lx1=lx0; y=ly1; ly1=ly0; } dx=(u8)lx1-(u8)x; if (ly1<y) { dy=(u8)y-(u8)ly1; sy=-1; up=-SB; } else dy=(u8)ly1-(u8)y; p=buf+(s16)y*SB+(x>>3); m=BIT[x&7];
	if (dx>=dy) { n=dx; e=dx>>1; while (1) { if ((u8)x<W&&(u8)y<H) *p|=m; if (!n--) return; ++x; if (!(m>>=1)) { m=128; ++p; } if (e<dy) { e+=dx; y+=sy; p+=up; } e-=dy; } }
	n=dy; e=dy>>1; while (1) { if ((u8)x<W&&(u8)y<H) *p|=m; if (!n--) return; y+=sy; p+=up; if (e<dx) { e+=dy; ++x; if (!(m>>=1)) { m=128; ++p; } } e-=dx; } }
/* a strip two points wide, even fx0 */
static void column(void) { u8 y=fy0,n=fy1-y+1,s=fx0&7,a,b,t; u8* p=buf+(u16)y*SB+(fx0>>3); a=(u8)(TWO[fpat&3]&0xC0)>>s; b=(u8)(TWO[fpat>>2]&0xC0)>>s; if (y&1) { t=a; a=b; b=t; } while (1) { *p|=a; if (!--n) return; p+=SB; *p|=b; if (!--n) return; p+=SB; } }
s16 mlx,mly,mx,my; u8 cells[64]; u8* rows_[8];
/* how many steps to the next wall; cells: a byte for each place of the maze */
#ifdef MARCH	/* in sums.s */
u8 march(void);
#else
static u8 march(void) { u8 n=0; do { mx+=mlx; my+=mly; ++n; } while (n<FAR&&!rows_[(my>>8)&7][(mx>>8)&7]); return n; }
#endif
#define CELLS for (i=0;i<64;++i) { cells[i]=MAZE[i>>3]>>(i&7)&1; rows_[i>>3]=cells+(i&56); }
#endif
static void rect(s8 x0,s8 x1,s8 y0,s8 y1,u8 pat) { if (y0<0) y0=0; if (y1>H-1) y1=H-1; if (x0<0) x0=0; if (x1>W-1) x1=W-1; if (x0>x1||y0>y1) return; fx0=x0; fx1=x1; fy0=y0; fy1=y1; fpat=pat; fill(); }
#define line(a,b,c,d) lx0=(a),ly0=(b),lx1=(c),ly1=(d),line_()
/* a picture made as large as s blocks, its middle at x and its feet at y: for each of its lines the pieces that are set */
static void draw(const u8* p,s8 x,s8 y,u8 s) { u8 i,j,b,k; u8 e[9]; s16 t; x-=s>>1; y-=s; 
#ifdef FASTZ
	if (s==8&&x>=0&&x<=W-8&&y>=0&&y<=H-8) { fsrc=p; fx0=x; fy0=y; eight(); return; }
#endif
	k=s&7; for (i=0,j=0,b=7;i<9;++i) { e[i]=j; j+=s>>3; b+=k; if (b>7) { b-=8; ++j; } } e[8]=s; fpat=15;
	for (j=0;j<8;++j,++p) { t=y+e[j]; if (t>=H) return; fy0=t<0?0:t; t=y+(s16)e[j+1]-1; if (t<fy0) continue; fy1=t>H-1?H-1:t; b=*p; for (i=0;b;) { while (!(b&0x80)) { b<<=1; ++i; } t=x+e[i]; while (b&0x80) { b<<=1; ++i; } if (t>=W) break; fx0=t<0?0:t; t=x+(s16)e[i]-1; if (t<fx0) continue; fx1=t>W-1?W-1:t; fill(); } } }
static s8 near(s16 v) { return v<-120?-120:v>127?127:v; }

static s16 ax[NMAX],ay[NMAX]; static s8 vx[NMAX],vy[NMAX]; static u8 land[16][NCOL],way; static s16 bend; static u8 yaw,turn; static u8 deep[W/2],high[FAR+1],away[H];
#define MX ax[0]
#define MY ay[0]
#ifndef CELLS
#define CELLS
#endif
static void enter(void) { u8 i,j; CELLS way=0; bend=0; yaw=0; turn=0; for (i=0;i<=FAR;++i) { j=(u16)H*8/(i+8); high[i]=j>H/2?H/2:j; } for (i=2;i<H;++i) away[i]=300/i; for (i=0;i<16;++i) for (j=0;j<NCOL;++j) land[i][j]=rnd()&7; for (i=0;i<NMAX;++i) { ax[i]=k_==3?(s16)(rnd()&7)<<8|128:rnd()&63; ay[i]=k_==3?(s16)(rnd()&7)<<8|128:k_==1?i*12+16:0; vx[i]=rnd()&1?1:-1; vy[i]=k_==1?2+(i&1):0; } if (k_==3) MX=MY=0x280; }
/* hills: their edge, and a point at every second place below it */
static void hills(u8 off,s8 base) { u8 x,h,y,b=base-1; u8 *p,m=128; u8* q=buf; for (x=0;x<W;++x) { h=b-7-(sn(x*2+off)>>4)-(sn(x*5+off)>>5); p=q+(u16)h*SB; *p|=m; if (!(x&1)) { y=h+2&~1; p=q+(u16)y*SB; for (;y<=b;y+=2) { *p|=m; p+=SB*2; } } if (!(m>>=1)) { m=128; ++q; } } }

static void flight(void) { u8 r,i,z,t; const u8* l; s16 px,x,d; s8 lx[NCOL],ly[NCOL],ox,oy,sx,sy,hi[8]; if ((++way&7)==0) for (i=0;i<NCOL;++i) land[(u8)(way>>3)+NROW&15][i]=rnd()&7; px=sn(step)>>2;
	for (i=0;i<3;++i) draw(CLOUD,(s8)((u8)(i*24-(step>>2))&63),12+(i&1)*3,14);
	for (r=NROW;r;) { --r; z=r*8+10-(way&7); d=W/64*14*28*4/z; x=(s16)-(28*(NCOL/2)+px)*(W/64*14)/z*4; d=d; t=0; { s16 v=(s16)14*(H/4)*4/z,w=(H/4)*4/z; for (i=0;i<8;++i) { hi[i]=near(H/3+(v>>2)); v-=w; } }
		l=land[(u8)(way>>3)+r&15]; for (i=0;i<NCOL;++i,x+=d) { sx=near(W/2+(x>>2)); sy=hi[*l++]; if (i&&(sx>=0||ox>=0)&&!(sx==ox&&sx==127)) { line(ox,oy,sx,sy); } if (r<NROW-1&&(sx>=0||lx[i]>=0)&&!(sx==127&&lx[i]==127)) line(lx[i],ly[i],sx,sy); ox=lx[i]=sx; oy=ly[i]=sy; } }
	for (i=0;i<NSHIP;++i) { ax[i]+=vx[i]; if (ax[i]<6||ax[i]>W-7) vx[i]=-vx[i]; r=step*2+i*20; sx=ax[i]; sy=H/3+(sn(step+i*16)>>4); { s8 a=sx+(sn(r)>>3),b=sy-(sn(r+16)>>4),c=sx+(sn(r+24)>>3),d=sy-(sn(r+40)>>4),e=sx+(sn(r+40)>>3),f=sy-(sn(r+56)>>4); line(a,b,c,d); line(c,d,e,f); line(e,f,a,b); } } }

#define BOW(w) (bend*(s16)(w)*(w)>>(H>64?9:8))
static void race(void) { u8 y,i,d,w,k; s16 c,z,b,g; s8 l,r; if (!(step&15)) vx[NMAX-1]=(s8)(rnd()&15)-8; if (bend<vx[NMAX-1]) ++bend; else if (bend>vx[NMAX-1]) --bend; way+=3; hills((u8)(step+bend),H/3);
	w=H-1-H/3; b=bend*(s16)w*w; g=bend*(s16)(2*w-1); k=2*W%72; z=2*W/72; i=0; for (d=z,i=k;i>=72;i-=72) ++d;
	for (y=H/3,w=d;y<H;++y) { d=away[y-H/3+2]+way; c=W/2+(b>>(H>64?9:8)); b-=g; g-=bend+bend; fy0=fy1=y; fx0=0; fx1=W-1; fpat=d&8?6:7; fill(); l=near(c-w-1); r=near(c+w+1); if (l<0) l=0; if (r>W-1) r=W-1; if (l<=r) { fx0=l; fx1=r; fpat=d&4?15:0; fill(); l=near(c-w); r=near(c+w); if (l<0) l=0; if (r>W-1) r=W-1; if (l<=r) { fx0=l; fx1=r; fpat=0; fill(); } } if (d&4&&c>=0&&c<W) { fx0=fx1=c; fpat=15; fill(); } i+=W-72*(W/72); w+=W/72; if (i>=72) { i-=72; ++w; } }
	for (i=0;i<NCAR;++i) { ay[i]-=vy[i]; if (ay[i]<10) ay[i]+=90; d=(H*2)/(u8)ay[i]*2+2; y=H/3+d; w=H-1-y; if (y<H) draw(CAR,W/2+(s8)BOW(w)+((s16)vx[i]*d>>2),y,(d>>1)+3); } draw(CAR,W/2+bend,H-1,W/5); }

static void crowd(void) { u8 i,j,k; ++way; hills(way,H*5/8); for (i=0;i<3;++i) { j=(u8)(i*32-way)&127; if (j<W) rect(j,W-16<j?W-1:j+15,H/3+i*4,H/3+1+i*4,15); } rect(0,W-1,H-6,H-6,15); fy0=H-5; fy1=H-1; for (i=0;i<W;) { j=8-(i+way&7); fx0=i; k=i; i+=j; fx1=i>W?W-1:i-1; fpat=(u8)(k+way)&8?6:9; fill(); }
	for (i=0;i<NMAN;++i) { k=(u8)(ax[i]+vx[i])&63; ax[i]=k; if (vy[i]||!(rnd()&15)) { if (!vy[i]) vy[i]=1; ay[i]+=vy[i]-5; if (++vy[i]>9) vy[i]=0; } for (j=i&1;j<i;j+=2) if (k==(u8)ax[j]) vx[i]=-vx[i]; draw(MAN[(k>>1)&1],k*(W/64),(i&1?H-6:H*5/8)+ay[i],W/8); } }

static u8 wall(s16 x,s16 y) { return MAZE[(u8)(y>>8)&7]>>((u8)(x>>8)&7)&1; }
static void battle(void) { u8 i,n,h; s16 c,e,x,y,z,l,ca,ea; 
	if (turn) { --turn; yaw+=2; } c=sn(yaw+16); e=sn(yaw); if (!turn) { x=MX+c*3; y=MY+e*3; if (wall(x,y)) turn=8; else { MX+=c; MY+=e; } }
	ca=e*32; ea=-c*32; for (i=0;i<W/2;++i) { mlx=(c*2+(ca>>5))>>3; mly=(e*2+(ea>>5))>>3; ca-=e*(128/W); ea+=c*(128/W); mx=MX; my=MY; n=march(); deep[i]=n; h=high[n]; fx0=i*2; fy0=H/2-h; fy1=H/2+h; if (fy1>H-1) fy1=H-1; fpat=(u8)(mx>>8^my>>8)&1?7:6; column(); }
	for (i=1;i<=NBOT;++i) { if (step&1) { x=ax[i]+(s16)vx[i]*32; if (wall(x,ay[i])) vx[i]=-vx[i]; else ax[i]=x&0x7FF; } x=((ax[i]-MX+0x400)&0x7FF)-0x400; y=((ay[i]-MY+0x400)&0x7FF)-0x400; x>>=3; y>>=3; z=(x*c+y*e)>>6; l=(y*c-x*e)>>6; if (z<10||l>z||l<-z) continue; x=W/2+l*(W/2)/z; if (x<0||x>=W) continue; n=z/2+1; if (n>FAR||deep[(u8)x>>1]<n) continue; h=high[n]; draw(ROBOT,x,H/2+h,h+(h>>1)); } }

/* ---- pages */
static void number(u8 x,u8 y,u16 v,u8 point) { char b[8]; u8 i=7,n=0; b[7]=0; do { b[--i]='0'+(u8)(v%10); v/=10; if (++n==point) b[--i]='.'; } while (v||n<=point); x+=i; x-=6; type(x,y,b+i); }
static void hex(u8 x,u8 y,u16 v) { char b[5]; u8 i=4,n; b[4]=0; while (i) { n=(u8)v&15; b[--i]=n<10?'0'+n:'A'-10+n; v>>=4; } type(x,y,b); }
static const char NAME[4][7]={"FLIGHT","RACE","CROWD","BATTLE"};
void main_(void) { u8 i,k; u16 start,first,last,t,f,worst; ch=ck=0; 
	look(4); type(1,1,MACHINE " BENCHMARK"); type(1,4,"FOUR SCENES, 10 SECONDS EACH."); type(1,6,"IT PLAYS BY ITSELF."); type(1,8,"TAKE THE TIME WITH A WATCH"); type(1,9,"FROM FLIGHT TO THE RESULTS."); type(1,12,"VERSION 2"); t=now(); while (now()-t<HZ*4);
	for (k=0;k<4;++k) { 
#if PART+1>0
		k=PART;
#endif
		start=now(); hush(); k_=k; rs=k*7919+1; look(k); type(0,PAGES-1,NAME[k]); song(1); enter(); steps=HZ*10/TICKS[k]; worst=1; while (now()-start<SETUP); last=first=now();
		
#ifdef NOWAIT
		steps=NOWAIT;
#endif
		for (step=0;step<steps;++step) { memset(buf,0,sizeof buf); if (k==0) flight(); else if (k==1) race(); else if (k==2) crowd(); else battle(); show(); gauge((u8)(step*16/steps));
#ifdef TIMES
			t=now()-last; if (t>most[k]) most[k]=t;
#endif
			
#ifdef NOWAIT
			f=now()-last; if (f>most_) most_=f;
#else
			while ((f=now()-last)<TICKS[k]);
#endif
			 last+=f; if (f>worst) worst=f; }
		t=last-first; f=(u16)HZ*steps; fps[k]=f/t*10+f%t*10/t; low[k]=(u16)HZ*10/worst; for (i=0;i<NMAX;++i) { ch=(ch<<1|ch>>15)^ax[i]; ck=(ck<<1|ck>>15)+ay[i]+ch; ch+=(u8)vx[i]; } ck+=rs;
#ifdef NOWAIT /* for finding T_, see game.c */
		for (i=0;i<3;++i) { look(k); t=now(); while (now()-t<HZ+(i>1?most_*4:0)); memset(buf,255,sizeof buf); show(); t=now(); while (now()-t<HZ); } while (1);
#endif
		for (t=0;t<sizeof buf;++t) ch=(ch<<1|ch>>15)+buf[t]; while (now()-start<SLOT); }
	hush(); look(4); type(1,0,MACHINE " BENCHMARK"); type(1,2,"SCENE     FPS LOWEST"); for (i=0;i<4;++i) { type(1,3+i,NAME[i]); number(13,3+i,fps[i],1); number(20,3+i,low[i],1); 
#ifdef TIMES
		number(27,3+i,most[i],0);
#endif
	} type(1,8,"SCORE = 42000 / SECONDS BY A"); type(1,9,"WATCH, FLIGHT TO THIS PAGE."); type(1,10,"42 SECONDS ARE FULL SPEED."); type(1,12,"CHECK"); hex(7,12,ch); hex(11,12,ck); type(1,13,ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT)?"AS IT SHOULD BE":"NOT AS IT SHOULD BE"); type(1,14,"VERSION 2"); while (1); }
