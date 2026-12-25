/* sim.h : the game itself, the same for every system: a world, four scenes, whole numbers only, so that every run and every machine
   gives the same positions. A length of 1 is 4096, a full turn is 65536. The amounts (N_...) come from the system's own file. */
#include <string.h>
#ifndef T_TYPES
typedef unsigned u32; typedef unsigned short u16; typedef unsigned char u8; typedef signed char s8; typedef short s16; typedef int s32; typedef long long s64;
#endif
#define ONE 4096
#define MAP 64
#ifndef HOT
#define HOT
#endif
#ifndef MUL
static inline s32 fmul(s32 a,s32 b) { return (s32)(((s64)a*b)>>12); }
#endif
#ifndef DIVS
static inline s32 fdiv(s32 a,s32 b) { return (s32)(((s64)a<<12)/b); }
#endif
static s16 sint[1024];
static inline s32 fsin(s32 a) { return sint[(a>>6)&1023]; }
static inline s32 fcos(s32 a) { return sint[((a>>6)+256)&1023]; }
#ifndef ROOT
/* the root of a 20.12 number, rounded down */
static s32 froot(s32 v) { u32 x=(u32)v,r=0,b=1u<<30; while (b>x) b>>=2; while (b) { if (x>=r+b) { x-=r+b; r=(r>>1)+b; } else r>>=1; b>>=2; } return (s32)(r<<6); }
#endif
static u32 rs=7;
static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>8; }
static u32 hash(u32 x,u32 y) { u32 h=x*374761393u+y*668265263u; h=(h^(h>>13))*1274126177u; return (h^(h>>16))&4095; }
/* smooth noise 0 to 4095, x and y in 20.12, repeats after m (a power of two) */
static s32 noise(s32 x,s32 y,u32 m) { s32 i=x>>12,j=y>>12,a=x&4095,b=y&4095; m--; a=(((a*a)>>12)*(3*4096-2*a))>>12; b=(((b*b)>>12)*(3*4096-2*b))>>12;
	s32 p=(s32)hash(i&m,j&m),q=(s32)hash((i+1)&m,j&m),r=(s32)hash(i&m,(j+1)&m),s=(s32)hash((i+1)&m,(j+1)&m); p+=((q-p)*a)>>12; r+=((s-r)*a)>>12; return p+(((r-p)*b)>>12); }
static inline s32 wrap(s32 d) { return (s32)((u32)d<<14)>>14; } /* the shorter way round the world, -32 to 32 */
static inline s32 iabs(s32 a) { return a<0?-a:a; }
#ifndef BREATH /* a system may want to be called now and then in long work: this stands in the long loops */
#define BREATH(us) /* us: about how many microseconds the work took in the emulator on a PC */
#endif
static void sines(void) { BREATH(50); for (int i=0;i<=256;i++) { s64 x=(s64)i*26353589/256,y=x*x>>24,s=x,t=x*y>>24; s-=t/6; t=t*y>>24; s+=t/120; t=t*y>>24; s-=t/5040; s32 v=(s32)((s+(1<<11))>>12); if (v>4096) v=4096; sint[i]=(s16)v; sint[512-i]=(s16)v; sint[(512+i)&1023]=(s16)-v; sint[(1024-i)&1023]=(s16)-v; } sint[0]=0; }

/* ---- the world: hills, a road in a ring, a flat place in the middle ---- */
#define ROADS 128
static s16 hmap[MAP][MAP]; static struct { s32 x,y,z,a; } road[ROADS+1];
#define WATER (-ONE*3/4)
HOT static s32 height(s32 x,s32 z) { u32 i=(x>>12)&63,j=(z>>12)&63,i2=(i+1)&63,j2=(j+1)&63; s32 a=x&4095,b=z&4095,p=hmap[j][i],q=hmap[j][i2],r=hmap[j2][i],s=hmap[j2][i2]; p+=((q-p)*a)>>12; r+=((s-r)*a)>>12; return p+(((r-p)*b)>>12); }
static void roadat(u32 s,s32* x,s32* z) { s32 a=(s32)(s&65535); *x=32*ONE+22*fsin(a)+4*fsin(3*a); *z=32*ONE+22*fcos(a)+4*fcos(2*a); }
/* the direction from the origin, 65536 a turn, rough on purpose: whole numbers only */
static s32 angle(s32 x,s32 z) { s32 ax=iabs(x),az=iabs(z),a; if (!(ax|az)) return 0; if (ax<az) a=(s32)(((s64)ax*8192)/az); else a=16384-(s32)(((s64)az*8192)/ax); if (z<0) a=32768-a; if (x<0) a=-a; return a&65535; }
static void world(void) {
	for (int j=0;j<MAP;j++) for (int i=0;i<MAP;i++) { if (!(i&15)) BREATH(60); s32 h=noise(i*512,j*512,8)*5/2+noise(i*1024,j*1024,16)+noise(i*2048,j*2048,32)/3-7000; hmap[j][i]=(s16)(h*3/2); }
	for (int i=0;i<=ROADS;i++) { s32 x,z,x2,z2; roadat((u32)i*512,&x,&z); roadat((u32)i*512+256,&x2,&z2); road[i].x=x; road[i].z=z; road[i].a=angle(x2-x,z2-z); road[i].y=900+(fsin(i*1024)+fsin(i*1536+9000*0))/3; }
	road[ROADS].y=road[0].y;
	for (int j=0;j<MAP;j++) for (int i=0;i<MAP;i++) { if (!(i&15)) BREATH(400); s32 x=i*ONE,z=j*ONE,best=1<<30,y=0; for (int k=0;k<ROADS;k++) { s32 dx=(x-road[k].x)>>6,dz=(z-road[k].z)>>6,d=dx*dx+dz*dz; if (d<best) { best=d; y=road[k].y; } }
		s32 d=froot(best); s32 f=(d-(2*ONE+ONE/4))/3; if (f<0) f=0; if (f<ONE) hmap[j][i]=(s16)(y-160+((((s32)hmap[j][i]-y+160)*f)>>12));
		s32 dx=(x-32*ONE)>>6,dz=(z-32*ONE)>>6; d=froot(dx*dx+dz*dz); f=(d-9*ONE)/4; if (f<0) f=0; if (f<ONE) hmap[j][i]=(s16)(((s32)hmap[j][i]*f)>>12); } }

/* ---- the things that move ---- */
typedef struct { s32 x,y,z,vx,vy,vz,a,b,kind; } Ship; static Ship ship[N_SHIP];
typedef struct { u32 s; s32 v,lane,want,x,y,z,a; } Car; static Car car[N_CAR];
typedef struct { s32 x,z,vx,vz,a,ph,team,hit; } Man; static Man man[N_MAN];
typedef struct { s32 x,y,z,vx,vy,vz; } Ball; static Ball ball[N_BALL];
typedef struct { s32 x,y,z,vx,vy,vz,t; } Spark; static Spark spark[N_SPARK];
static struct { s32 x,y,z,yaw,pitch,roll; } cam;
static int scene; static s32 step; static u32 check=2166136261u;
static void mix(s32 v) { check=(check^(u32)v)*16777619u; check^=check>>15; }

/* a grid over the middle place for finding ways: 32 by 32 fields of half a length */
#define WAY 32
static u8 wall[WAY*WAY]; static u8 way[2][WAY*WAY]; static u16 queue[WAY*WAY];
HOT static void ways(int team,int from) { u8* w=way[team]; memset(w,255,WAY*WAY); int h=0,t=0; queue[t++]=(u16)from; w[from]=0; while (h<t) { int c=queue[h++],n=w[c]+1; static const s8 d[4]={1,-1,WAY,-WAY}; for (int k=0;k<4;k++) { int e=c+d[k]; if (wall[e]||w[e]<=n) continue; w[e]=(u8)n; queue[t++]=(u16)e; } } }
static inline int field(s32 x,s32 z) { s32 i=(x-24*ONE)>>11,j=(z-24*ONE)>>11; if (i<1) i=1; if (j<1) j=1; if (i>WAY-2) i=WAY-2; if (j>WAY-2) j=WAY-2; return j*WAY+i; }

static void sparkstart(Spark* p,int i) { s32 a=(s32)(rnd()&65535),v=60+(s32)(rnd()&127); int k=i%6; s32 b=k*10923+step*40; p->x=32*ONE+5*fsin(b); p->z=32*ONE+5*fcos(b); p->y=height(p->x,p->z)+ONE/4; p->vx=fmul(fsin(a),v); p->vz=fmul(fcos(a),v); p->vy=140+(s32)(rnd()&127); p->t=40+(s32)(rnd()&63); }
static void begin(int sc) { scene=sc; step=0; rs=1234567u+(u32)sc*7919u;
	memset(ship,0,sizeof ship); memset(car,0,sizeof car); memset(man,0,sizeof man); memset(ball,0,sizeof ball); memset(spark,0,sizeof spark); memset(&cam,0,sizeof cam);
	for (int i=0;i<N_SHIP;i++) { ship[i].x=8*ONE+(s32)(rnd()&32767); ship[i].z=8*ONE+(s32)(rnd()&32767); ship[i].y=4*ONE+(s32)(rnd()&8191); ship[i].kind=i%3; }
	for (int i=0;i<N_CAR;i++) { car[i].s=(u32)(i*(i?900:0)*24/N_CAR+(i?500:0)); car[i].v=44+(s32)(rnd()&31); car[i].want=car[i].lane=((i%3)-1)*4400/3; }
	for (int i=0;i<WAY*WAY;i++) { int x=i%WAY,y=i/WAY; wall[i]=x==0||y==0||x==WAY-1||y==WAY-1||(hash(x/2,y/2+40)<500&&(x/2+y/2)%3==0); }
	for (int i=0;i<N_MAN;i++) { int f; do { man[i].x=25*ONE+(s32)(rnd()%(14*ONE)); man[i].z=25*ONE+(s32)(rnd()%(14*ONE)); f=field(man[i].x,man[i].z); } while (wall[f]); man[i].team=i&1; man[i].ph=(s32)(rnd()&65535); }
	for (int i=0;i<N_BALL;i++) { ball[i].x=26*ONE+(s32)(rnd()%(12*ONE)); ball[i].z=26*ONE+(s32)(rnd()%(12*ONE)); ball[i].y=ONE+(s32)(rnd()%(9*ONE)); ball[i].vx=(s32)(rnd()&127)-64; ball[i].vz=(s32)(rnd()&127)-64; }
	for (int i=0;i<N_SPARK;i++) { sparkstart(&spark[i],i); spark[i].t=1+i%60; } }

HOT static void ships(void) { s32 lx=cam.x+10*fsin(cam.yaw),lz=cam.z+10*fcos(cam.yaw),ly=cam.y; for (int i=0;i<N_SHIP;i++) { Ship* p=&ship[i]; s32 a=step*(90+(i%5)*22)+i*7001,r=2+(i%7);
	s32 tx=wrap(lx+r*fsin(a)-p->x),tz=wrap(lz+r*fcos(a)-p->z),ty=ly-ONE/2+fsin(a*2+i*900)+fsin(i*5000)*2-p->y;
	s32 fx=tx>>9,fy=ty>>8,fz=tz>>9; for (int j=0;j<N_SHIP;j++) if (j!=i) { s32 dx=wrap(p->x-ship[j].x),dy=p->y-ship[j].y,dz=wrap(p->z-ship[j].z); if (iabs(dx)<6000&&iabs(dy)<6000&&iabs(dz)<6000) { fx+=dx>0?9:-9; fy+=dy>0?6:-6; fz+=dz>0?9:-9; } }
	p->vx+=fx-(p->vx>>4); p->vy+=fy-(p->vy>>4); p->vz+=fz-(p->vz>>4); p->x+=p->vx; p->y+=p->vy; p->z+=p->vz; s32 g=height(p->x,p->z)+ONE; if (p->y<g) { p->y=g; p->vy=0; }
	s32 want=angle(p->vx,p->vz),d=(s16)(want-p->a); p->a=(p->a+(d>>3))&65535; p->b=d>6000?6000:d<-6000?-6000:d; mix(p->x^p->z<<7); mix(p->y^p->a<<9); } }
static s32 roadheight(u32 s) { u32 i=(s>>9)&(ROADS-1); s32 f=(s32)(s&511); return road[i].y+(((road[i+1].y-road[i].y)*f)>>9); }
HOT static void cars(void) { for (int i=0;i<N_CAR;i++) { Car* c=&car[i]; s32 top=(i?52+(i*7)%24:60),near=4000; int block=-1; for (int j=0;j<N_CAR;j++) if (j!=i) { s32 d=(s16)(car[j].s-c->s); if (d>0&&d<near&&iabs(car[j].lane-c->lane)<1300) { near=d; block=j; } }
	if (block>=0&&near<1500) { if (near<600) top=car[block].v-4; if (((step+i*13)&31)==0) { s32 w=c->want+((rnd()&1)?1467:-1467); if (w>1500) w=0; if (w<-1500) w=0; c->want=w; } }
	c->v+=(top>c->v)-(top<c->v); c->s+=(u32)c->v; c->s&=0xffff; c->lane+=(c->want-c->lane)>>4;
	s32 x,z,x2,z2; roadat(c->s,&x,&z); roadat(c->s+200,&x2,&z2); s32 a=angle(x2-x,z2-z); c->a=a; c->x=x+fmul(fcos(a),c->lane); c->z=z-fmul(fsin(a),c->lane); c->y=roadheight(c->s); mix(c->x^c->z<<5); mix((s32)c->s^c->lane<<13); } }
HOT static void men(void) { if ((step&3)==0) { int t=(step>>2)&1; int g=field(32*ONE+6*fsin(step*70+t*32768),32*ONE+6*fcos(step*90+t*32768)); while (wall[g]) g=g+1<WAY*WAY-WAY?g+1:WAY+1; ways(t,g); }
	for (int i=0;i<N_MAN;i++) { Man* m=&man[i]; int f=field(m->x,m->z); const u8* w=way[m->team]; s32 fx=0,fz=0; int here=w[f]; if (here>2||m->hit) { if (w[f+1]<here) fx+=5; else if (w[f-1]<here) fx-=5; if (w[f+WAY]<here) fz+=5; else if (w[f-WAY]<here) fz-=5; }
		for (int j=0;j<N_MAN;j++) if (j!=i) { s32 dx=m->x-man[j].x,dz=m->z-man[j].z; if (dx<2400&&dx>-2400&&dz<2400&&dz>-2400) { fx+=dx>0?5:-5; fz+=dz>0?5:-5; if (man[j].team!=m->team&&!m->hit&&(rnd()&63)==0) { m->hit=30; fx+=dx>0?90:-90; fz+=dz>0?90:-90; } } }
		m->vx+=fx-(m->vx>>4); m->vz+=fz-(m->vz>>4); s32 nx=m->x+m->vx,nz=m->z+m->vz; if (!wall[field(nx,m->z)]) m->x=nx; else m->vx=-m->vx; if (!wall[field(m->x,nz)]) m->z=nz; else m->vz=-m->vz; if (m->hit) m->hit--;
		s32 sp=iabs(m->vx)+iabs(m->vz); m->ph=(m->ph+sp*20+100)&65535; if (sp>12) { s32 d=(s16)(angle(m->vx,m->vz)-m->a); m->a=(m->a+(d>>3))&65535; } mix(m->x^m->z<<8); mix(m->ph^m->a<<11); } }
static s16 cell[16*16], nextb[N_BALL];
HOT static void balls(void) { for (int i=0;i<16*16;i++) cell[i]=-1;
	for (int i=0;i<N_BALL;i++) { Ball* b=&ball[i]; b->vy-=7; b->x+=b->vx; b->y+=b->vy; b->z+=b->vz; s32 g=height(b->x,b->z)+ONE*6/10; if (b->y<g) { b->y=g; if (b->vy<0) b->vy=-b->vy*13/16; if (b->vy<200) b->vy+=60+(s32)(rnd()&127); }
		if (b->x<25*ONE&&b->vx<0) b->vx=-b->vx; if (b->x>39*ONE&&b->vx>0) b->vx=-b->vx; if (b->z<25*ONE&&b->vz<0) b->vz=-b->vz; if (b->z>39*ONE&&b->vz>0) b->vz=-b->vz; int c=(((b->z>>12)-24)&15)*16+(((b->x>>12)-24)&15); nextb[i]=cell[c]; cell[c]=(s16)i; }
	for (int i=0;i<N_BALL;i++) { Ball* b=&ball[i]; int cx=((b->x>>12)-24)&15,cz=((b->z>>12)-24)&15; for (int j=cz-1;j<=cz+1;j++) for (int k=cx-1;k<=cx+1;k++) { if (j<0||k<0||j>15||k>15) continue; for (int o=cell[j*16+k];o>i;o=nextb[o]) { Ball* c=&ball[o]; s32 dx=b->x-c->x,dy=b->y-c->y,dz=b->z-c->z; if (iabs(dx)>4900||iabs(dy)>4900||iabs(dz)>4900) continue; s32 d=(dx*(dx>>4)>>8)+(dy*(dy>>4)>>8)+(dz*(dz>>4)>>8); if (d>=5898||d<16) continue; s32 r=froot(d); dx=fdiv(dx,r); dy=fdiv(dy,r); dz=fdiv(dz,r); s32 v=((b->vx-c->vx)*dx+(b->vy-c->vy)*dy+(b->vz-c->vz)*dz)>>12; if (v>=0) continue; v=v*15/16; dx=fmul(dx,v); dy=fmul(dy,v); dz=fmul(dz,v); b->vx-=dx; b->vy-=dy; b->vz-=dz; c->vx+=dx; c->vy+=dy; c->vz+=dz; } } mix(b->x^b->z<<6); mix(b->y); } }
HOT static void sparks(void) { for (int i=0;i<N_SPARK;i++) { Spark* p=&spark[i]; if (--p->t<=0) sparkstart(p,i); p->vy-=6; p->x+=p->vx; p->y+=p->vy; p->z+=p->vz; if ((i&15)==(step&15)) mix(p->x^p->y<<4^p->z<<9); } }
/* fire that eats itself upwards: a picture made anew for every step, as games unpack or change their pictures while they run */
#define FIRE 64
static u8 fire[(FIRE+2)*FIRE]; static u32 frs=99;
HOT static void burn(void) { u8* b=fire+FIRE*FIRE; for (int x=0;x<FIRE;x++) { frs=frs*1103515245u+12345u; b[x]=x<9||x>54?0:(frs>>16)&3?255:60; b[x+FIRE]=b[x]; } for (int y=0;y<FIRE;y++) { u8* r=fire+y*FIRE; for (int x=0;x<FIRE;x++) { s32 v=(r[FIRE+((x-1)&63)]+r[FIRE+x]+r[FIRE+((x+1)&63)]+r[2*FIRE+x])*4060>>14; v-=2+(x<12||x>51); r[x]=(u8)(v<0?0:v); } } }
#ifndef N_BURN
#define N_BURN 1
#endif
/* one step of the game, always the same whatever the speed */
static void tick(void) { BREATH(300);
	if (scene==0) { if (step==0) { cam.x=20*ONE; cam.z=44*ONE; } cam.yaw=(fsin(step*50)*3+step*30+16384)&65535; cam.x=(cam.x+(fsin(cam.yaw)*7>>6))&(MAP*ONE-1); cam.z=(cam.z+(fcos(cam.yaw)*7>>6))&(MAP*ONE-1); s32 g=height(cam.x,cam.z)+3*ONE; if (step==0) cam.y=g; cam.y+=(g-cam.y)>>4; if (cam.y<height(cam.x,cam.z)+ONE) cam.y=height(cam.x,cam.z)+ONE; cam.pitch=-1500; cam.roll=fsin(step*50+16384)*3/4; ships(); }
	if (scene==1) { cars(); s32 x,z; roadat(car[0].s-420,&x,&z); cam.x=x; cam.z=z; cam.y=roadheight(car[0].s-420)+ONE*5/4; s32 a=angle(car[0].x-cam.x,car[0].z-cam.z); cam.yaw=step?(cam.yaw+((s16)(a-cam.yaw)>>3))&65535:a; cam.pitch=-1400; cam.roll=0; }
	if (scene==2) { men(); s32 a=step*60; cam.x=32*ONE-10*fsin(a); cam.z=32*ONE-10*fcos(a); cam.y=4*ONE+fsin(step*110); cam.yaw=a&65535; cam.pitch=-3800; cam.roll=0; }
	if (scene==3) { balls(); sparks(); s32 a=step*80+9000; cam.x=32*ONE-11*fsin(a); cam.z=32*ONE-11*fcos(a); cam.y=4*ONE; cam.yaw=a&65535; cam.pitch=-1800; cam.roll=0; }
	for (int i=0;i<N_BURN;i++) burn();
	step++; mix(step); mix(cam.x^cam.z<<3); }
