/* Sim.java : the game itself, from ../common/sim.h. Whole numbers only: a length of 1 is 4096, a full turn is 65536. */
final class Ship { int x,y,z,vx,vy,vz,a,b,kind; }
final class Car { int s,v,lane,want,x,y,z,a; }
final class Man { int x,z,vx,vz,a,ph,team,hit; }
final class Ball { int x,y,z,vx,vy,vz; }
final class Spark { int x,y,z,vx,vy,vz,t; }

class Sim {
	static final int N_SHIP=40,N_CAR=30,N_MAN=30,N_BALL=80,N_SPARK=200,N_FIRE=10,N_BEAM=5;
	static final int ONE=4096,MAP=64,ROADS=128,WATER=-ONE*3/4,WAY=32,FIRE=64;
	static final int[] sint=new int[1024];
	static int fmul(int a,int b) { return (int)(((long)a*b)>>12); }
	static int fdiv(int a,int b) { return (int)(((long)a<<12)/b); }
	static int fsin(int a) { return sint[(a>>6)&1023]; }
	static int fcos(int a) { return sint[((a>>6)+256)&1023]; }
	static int froot(int v) { int x=v,r=0,b=1<<30; while (b>x) b>>=2; while (b!=0) { if (x>=r+b) { x-=r+b; r=(r>>1)+b; } else r>>=1; b>>=2; } return r<<6; }
	static int rs=7;
	static int rnd() { rs=rs*1103515245+12345; return rs>>>8; }
	static int hash(int x,int y) { int h=x*374761393+y*668265263; h=(h^(h>>>13))*1274126177; return (h^(h>>>16))&4095; }
	static int noise(int x,int y,int m) { int i=x>>12,j=y>>12,a=x&4095,b=y&4095; m--; a=(((a*a)>>12)*(3*4096-2*a))>>12; b=(((b*b)>>12)*(3*4096-2*b))>>12;
		int p=hash(i&m,j&m),q=hash((i+1)&m,j&m),r=hash(i&m,(j+1)&m),s=hash((i+1)&m,(j+1)&m); p+=((q-p)*a)>>12; r+=((s-r)*a)>>12; return p+(((r-p)*b)>>12); }
	static int wrap(int d) { return (d<<14)>>14; }
	static int iabs(int a) { return a<0?-a:a; }
	static void sines() { for (int i=0;i<=256;i++) { long x=(long)i*26353589/256,y=x*x>>24,s=x,t=x*y>>24; s-=t/6; t=t*y>>24; s+=t/120; t=t*y>>24; s-=t/5040; int v=(int)((s+(1<<11))>>12); if (v>4096) v=4096; sint[i]=v; sint[512-i]=v; sint[(512+i)&1023]=-v; sint[(1024-i)&1023]=-v; } sint[0]=0; }

	/* the world: hills, a road in a ring, a flat place in the middle */
	static final int[] hmap=new int[MAP*MAP],roadx=new int[ROADS+1],roady=new int[ROADS+1],roadz=new int[ROADS+1],roada=new int[ROADS+1];
	static int height(int x,int z) { int i=(x>>12)&63,j=((z>>12)&63)<<6,i2=(i+1)&63,j2=(j+64)&4032,a=x&4095,b=z&4095,p=hmap[j+i],q=hmap[j+i2],r=hmap[j2+i],s=hmap[j2+i2]; p+=((q-p)*a)>>12; r+=((s-r)*a)>>12; return p+(((r-p)*b)>>12); }
	static int atx(int s) { int a=s&65535; return 32*ONE+22*fsin(a)+4*fsin(3*a); }
	static int atz(int s) { int a=s&65535; return 32*ONE+22*fcos(a)+4*fcos(2*a); }
	static int angle(int x,int z) { int ax=iabs(x),az=iabs(z),a; if ((ax|az)==0) return 0; if (ax<az) a=(int)(((long)ax*8192)/az); else a=16384-(int)(((long)az*8192)/ax); if (z<0) a=32768-a; if (x<0) a=-a; return a&65535; }
	static void world() {
		for (int j=0;j<MAP;j++) for (int i=0;i<MAP;i++) { int h=noise(i*512,j*512,8)*5/2+noise(i*1024,j*1024,16)+noise(i*2048,j*2048,32)/3-7000; hmap[j*64+i]=(short)(h*3/2); }
		for (int i=0;i<=ROADS;i++) { int x=atx(i*512),z=atz(i*512),x2=atx(i*512+256),z2=atz(i*512+256); roadx[i]=x; roadz[i]=z; roada[i]=angle(x2-x,z2-z); roady[i]=900+(fsin(i*1024)+fsin(i*1536))/3; }
		roady[ROADS]=roady[0];
		for (int j=0;j<MAP;j++) for (int i=0;i<MAP;i++) { int x=i*ONE,z=j*ONE,best=1<<30,y=0,c=j*64+i; for (int k=0;k<ROADS;k++) { int dx=(x-roadx[k])>>6,dz=(z-roadz[k])>>6,d=dx*dx+dz*dz; if (d<best) { best=d; y=roady[k]; } }
			int d=froot(best),f=(d-(2*ONE+ONE/4))/3; if (f<0) f=0; if (f<ONE) hmap[c]=(short)(y-160+(((hmap[c]-y+160)*f)>>12));
			int dx=(x-32*ONE)>>6,dz=(z-32*ONE)>>6; d=froot(dx*dx+dz*dz); f=(d-9*ONE)/4; if (f<0) f=0; if (f<ONE) hmap[c]=(short)((hmap[c]*f)>>12); } }

	/* the things that move */
	static final Ship[] ship=new Ship[N_SHIP]; static final Car[] car=new Car[N_CAR]; static final Man[] man=new Man[N_MAN]; static final Ball[] ball=new Ball[N_BALL]; static final Spark[] spark=new Spark[N_SPARK];
	static int camx,camy,camz,yaw,pitch,roll,scene,step,check=(int)2166136261L;
	static void mix(int v) { check=(check^v)*16777619; check^=check>>>15; }
	static final boolean[] wall=new boolean[WAY*WAY]; static final int[][] way=new int[2][WAY*WAY]; static final int[] queue=new int[WAY*WAY],sides={1,-1,WAY,-WAY};
	static void ways(int team,int from) { int[] w=way[team]; for (int i=0;i<WAY*WAY;i++) w[i]=255; int h=0,t=0; queue[t++]=from; w[from]=0; while (h<t) { int c=queue[h++],n=w[c]+1; for (int k=0;k<4;k++) { int e=c+sides[k]; if (wall[e]||w[e]<=n) continue; w[e]=n; queue[t++]=e; } } }
	static int field(int x,int z) { int i=(x-24*ONE)>>11,j=(z-24*ONE)>>11; if (i<1) i=1; if (j<1) j=1; if (i>WAY-2) i=WAY-2; if (j>WAY-2) j=WAY-2; return j*WAY+i; }
	static void sparkstart(Spark p,int i) { int a=rnd()&65535,v=60+(rnd()&127),k=i%6,b=k*10923+step*40; p.x=32*ONE+5*fsin(b); p.z=32*ONE+5*fcos(b); p.y=height(p.x,p.z)+ONE/4; p.vx=fmul(fsin(a),v); p.vz=fmul(fcos(a),v); p.vy=140+(rnd()&127); p.t=40+(rnd()&63); }
	static void begin(int sc) { scene=sc; step=0; rs=1234567+sc*7919; camx=camy=camz=yaw=pitch=roll=0;
		for (int i=0;i<N_SHIP;i++) { Ship p=ship[i]=new Ship(); p.x=8*ONE+(rnd()&32767); p.z=8*ONE+(rnd()&32767); p.y=4*ONE+(rnd()&8191); p.kind=i%3; }
		for (int i=0;i<N_CAR;i++) { Car c=car[i]=new Car(); c.s=i*(i!=0?900:0)*24/N_CAR+(i!=0?500:0); c.v=44+(rnd()&31); c.want=c.lane=((i%3)-1)*4400/3; }
		for (int i=0;i<WAY*WAY;i++) { int x=i%WAY,y=i/WAY; wall[i]=x==0||y==0||x==WAY-1||y==WAY-1||(hash(x/2,y/2+40)<500&&(x/2+y/2)%3==0); }
		for (int i=0;i<N_MAN;i++) { Man m=man[i]=new Man(); do { m.x=25*ONE+rnd()%(14*ONE); m.z=25*ONE+rnd()%(14*ONE); } while (wall[field(m.x,m.z)]); m.team=i&1; m.ph=rnd()&65535; }
		for (int i=0;i<N_BALL;i++) { Ball b=ball[i]=new Ball(); b.x=26*ONE+rnd()%(12*ONE); b.z=26*ONE+rnd()%(12*ONE); b.y=ONE+rnd()%(9*ONE); b.vx=(rnd()&127)-64; b.vz=(rnd()&127)-64; }
		for (int i=0;i<N_SPARK;i++) { spark[i]=new Spark(); sparkstart(spark[i],i); spark[i].t=1+i%60; } }

	static void ships() { int lx=camx+10*fsin(yaw),lz=camz+10*fcos(yaw),ly=camy; for (int i=0;i<N_SHIP;i++) { Ship p=ship[i]; int a=step*(90+(i%5)*22)+i*7001,r=2+(i%7);
		int tx=wrap(lx+r*fsin(a)-p.x),tz=wrap(lz+r*fcos(a)-p.z),ty=ly-ONE/2+fsin(a*2+i*900)+fsin(i*5000)*2-p.y;
		int fx=tx>>9,fy=ty>>8,fz=tz>>9; for (int j=0;j<N_SHIP;j++) if (j!=i) { Ship q=ship[j]; int dx=wrap(p.x-q.x),dy=p.y-q.y,dz=wrap(p.z-q.z); if (iabs(dx)<6000&&iabs(dy)<6000&&iabs(dz)<6000) { fx+=dx>0?9:-9; fy+=dy>0?6:-6; fz+=dz>0?9:-9; } }
		p.vx+=fx-(p.vx>>4); p.vy+=fy-(p.vy>>4); p.vz+=fz-(p.vz>>4); p.x+=p.vx; p.y+=p.vy; p.z+=p.vz; int g=height(p.x,p.z)+ONE; if (p.y<g) { p.y=g; p.vy=0; }
		int want=angle(p.vx,p.vz),d=(short)(want-p.a); p.a=(p.a+(d>>3))&65535; p.b=d>6000?6000:d<-6000?-6000:d; mix(p.x^p.z<<7); mix(p.y^p.a<<9); } }
	static int roadheight(int s) { int i=(s>>>9)&(ROADS-1),f=s&511; return roady[i]+(((roady[i+1]-roady[i])*f)>>9); }
	static void cars() { for (int i=0;i<N_CAR;i++) { Car c=car[i]; int top=(i!=0?52+(i*7)%24:60),near=4000,block=-1; for (int j=0;j<N_CAR;j++) if (j!=i) { int d=(short)(car[j].s-c.s); if (d>0&&d<near&&iabs(car[j].lane-c.lane)<1300) { near=d; block=j; } }
		if (block>=0&&near<1500) { if (near<600) top=car[block].v-4; if (((step+i*13)&31)==0) { int w=c.want+((rnd()&1)!=0?1467:-1467); if (w>1500) w=0; if (w<-1500) w=0; c.want=w; } }
		c.v+=(top>c.v?1:0)-(top<c.v?1:0); c.s+=c.v; c.s&=0xffff; c.lane+=(c.want-c.lane)>>4;
		int x=atx(c.s),z=atz(c.s),a=angle(atx(c.s+200)-x,atz(c.s+200)-z); c.a=a; c.x=x+fmul(fcos(a),c.lane); c.z=z-fmul(fsin(a),c.lane); c.y=roadheight(c.s); mix(c.x^c.z<<5); mix(c.s^c.lane<<13); } }
	static void men() { if ((step&3)==0) { int t=(step>>2)&1,g=field(32*ONE+6*fsin(step*70+t*32768),32*ONE+6*fcos(step*90+t*32768)); while (wall[g]) g=g+1<WAY*WAY-WAY?g+1:WAY+1; ways(t,g); }
		for (int i=0;i<N_MAN;i++) { Man m=man[i]; int f=field(m.x,m.z),fx=0,fz=0; int[] w=way[m.team]; int here=w[f]; if (here>2||m.hit!=0) { if (w[f+1]<here) fx+=5; else if (w[f-1]<here) fx-=5; if (w[f+WAY]<here) fz+=5; else if (w[f-WAY]<here) fz-=5; }
			for (int j=0;j<N_MAN;j++) if (j!=i) { Man o=man[j]; int dx=m.x-o.x,dz=m.z-o.z; if (dx<2400&&dx>-2400&&dz<2400&&dz>-2400) { fx+=dx>0?5:-5; fz+=dz>0?5:-5; if (o.team!=m.team&&m.hit==0&&(rnd()&63)==0) { m.hit=30; fx+=dx>0?90:-90; fz+=dz>0?90:-90; } } }
			m.vx+=fx-(m.vx>>4); m.vz+=fz-(m.vz>>4); int nx=m.x+m.vx,nz=m.z+m.vz; if (!wall[field(nx,m.z)]) m.x=nx; else m.vx=-m.vx; if (!wall[field(m.x,nz)]) m.z=nz; else m.vz=-m.vz; if (m.hit!=0) m.hit--;
			int sp=iabs(m.vx)+iabs(m.vz); m.ph=(m.ph+sp*20+100)&65535; if (sp>12) { int d=(short)(angle(m.vx,m.vz)-m.a); m.a=(m.a+(d>>3))&65535; } mix(m.x^m.z<<8); mix(m.ph^m.a<<11); } }
	static final int[] cell=new int[256],nextb=new int[N_BALL];
	static void balls() { for (int i=0;i<256;i++) cell[i]=-1;
		for (int i=0;i<N_BALL;i++) { Ball b=ball[i]; b.vy-=7; b.x+=b.vx; b.y+=b.vy; b.z+=b.vz; int g=height(b.x,b.z)+ONE*6/10; if (b.y<g) { b.y=g; if (b.vy<0) b.vy=-b.vy*13/16; if (b.vy<200) b.vy+=60+(rnd()&127); }
			if (b.x<25*ONE&&b.vx<0) b.vx=-b.vx; if (b.x>39*ONE&&b.vx>0) b.vx=-b.vx; if (b.z<25*ONE&&b.vz<0) b.vz=-b.vz; if (b.z>39*ONE&&b.vz>0) b.vz=-b.vz; int c=(((b.z>>12)-24)&15)*16+(((b.x>>12)-24)&15); nextb[i]=cell[c]; cell[c]=i; }
		for (int i=0;i<N_BALL;i++) { Ball b=ball[i]; int cx=((b.x>>12)-24)&15,cz=((b.z>>12)-24)&15; for (int j=cz-1;j<=cz+1;j++) for (int k=cx-1;k<=cx+1;k++) { if (j<0||k<0||j>15||k>15) continue; for (int o=cell[j*16+k];o>i;o=nextb[o]) { Ball c=ball[o]; int dx=b.x-c.x,dy=b.y-c.y,dz=b.z-c.z; if (iabs(dx)>4900||iabs(dy)>4900||iabs(dz)>4900) continue; int d=(dx*(dx>>4)>>8)+(dy*(dy>>4)>>8)+(dz*(dz>>4)>>8); if (d>=5898||d<16) continue; int r=froot(d); dx=fdiv(dx,r); dy=fdiv(dy,r); dz=fdiv(dz,r); int v=((b.vx-c.vx)*dx+(b.vy-c.vy)*dy+(b.vz-c.vz)*dz)>>12; if (v>=0) continue; v=v*15/16; dx=fmul(dx,v); dy=fmul(dy,v); dz=fmul(dz,v); b.vx-=dx; b.vy-=dy; b.vz-=dz; c.vx+=dx; c.vy+=dy; c.vz+=dz; } } mix(b.x^b.z<<6); mix(b.y); } }
	static void sparks() { for (int i=0;i<N_SPARK;i++) { Spark p=spark[i]; if (--p.t<=0) sparkstart(p,i); p.vy-=6; p.x+=p.vx; p.y+=p.vy; p.z+=p.vz; if ((i&15)==(step&15)) mix(p.x^p.y<<4^p.z<<9); } }
	/* fire that eats itself upwards, made anew for every step */
	static final int[] fire=new int[(FIRE+2)*FIRE]; static int frs=99;
	static void burn() { int[] f=fire; int b=FIRE*FIRE; for (int x=0;x<FIRE;x++) { frs=frs*1103515245+12345; f[b+x]=x<9||x>54?0:((frs>>>16)&3)!=0?255:60; f[b+x+FIRE]=f[b+x]; } for (int y=0;y<FIRE;y++) { int r=y*FIRE; for (int x=0;x<FIRE;x++) { int v=(f[r+FIRE+((x-1)&63)]+f[r+FIRE+x]+f[r+FIRE+((x+1)&63)]+f[r+2*FIRE+x])*4060>>14; v-=2+(x<12||x>51?1:0); f[r+x]=v<0?0:v; } } }
	static void tick() {
		if (scene==0) { if (step==0) { camx=20*ONE; camz=44*ONE; } yaw=(fsin(step*50)*3+step*30+16384)&65535; camx=(camx+(fsin(yaw)*7>>6))&(MAP*ONE-1); camz=(camz+(fcos(yaw)*7>>6))&(MAP*ONE-1); int g=height(camx,camz)+3*ONE; if (step==0) camy=g; camy+=(g-camy)>>4; if (camy<height(camx,camz)+ONE) camy=height(camx,camz)+ONE; pitch=-1500; roll=fsin(step*50+16384)*3/4; ships(); }
		if (scene==1) { cars(); int s=car[0].s-420; camx=atx(s); camz=atz(s); camy=roadheight(s)+ONE*5/4; int a=angle(car[0].x-camx,car[0].z-camz); yaw=step!=0?(yaw+((short)(a-yaw)>>3))&65535:a; pitch=-1400; roll=0; }
		if (scene==2) { men(); int a=step*60; camx=32*ONE-10*fsin(a); camz=32*ONE-10*fcos(a); camy=4*ONE+fsin(step*110); yaw=a&65535; pitch=-3800; roll=0; }
		if (scene==3) { balls(); sparks(); int a=step*80+9000; camx=32*ONE-11*fsin(a); camz=32*ONE-11*fcos(a); camy=4*ONE; yaw=a&65535; pitch=-1800; roll=0; }
		burn(); step++; mix(step); mix(camx^camz<<3); }
}
