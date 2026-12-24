/* Draw.java : what the scenes look like and how they are painted, from ../common/draw.h and ../common/soft.h.
   Pieces are put into a list by distance and painted from far to near. Colours are 0xRRGGBB. */
class Draw extends Sim {
	static final int W=240,H=320,FOCAL=215,SEEW=(int)(.62*4096),SEEH=(int)(.82*4096),FAR0=28*ONE,FAR1=28*ONE,FAR2=26*ONE,ROUGH=12*ONE,TREES=1400,TREEMAX=1800,HOUSESTEP=2,BALLN=6;
	static final int T_GRASS=0,T_ROAD=1,T_LEAF=2,T_METAL=3,T_HOUSE=4,T_CLOTH=5,T_WATER=6,T_GLOW=7,T_BALL=8,T_FIRE=9,T_SKY=10;
	static final int M_TREE=0,M_SHIP=1,M_SAUCER=2,M_CAR=3,M_WHEELS=4,M_HOUSE=5,M_LAMP=6,M_BODY=7,M_HEAD=8,M_LIMB=9,M_BALL=10,M_CRATE=11,M_COUNT=12;
	static final int TS=64,OT=512,NEAR=1200,MATS=48,MAXPOLY=8000,UNIQ=400,MAXVERT=1200;
	static int F(int thousandth) { return thousandth*4096/1000; }

	/* ---- models: a corner is x y z, direction, u v ---- */
	static final int[][] vert=new int[MAXVERT][8]; static int nvert; static final int[] first=new int[M_COUNT+1],quads=new int[M_COUNT],mtex=new int[M_COUNT]; static final int[][] p4=new int[4][3];
	static int cross(int a,int b,int c,int d) { return (int)(((long)a*b-(long)c*d)>>12); }
	static void face(int[][] p,int u0,int v0,int u1,int v1) { int ax=p[1][0]-p[0][0],ay=p[1][1]-p[0][1],az=p[1][2]-p[0][2],bx=p[3][0]-p[0][0],by=p[3][1]-p[0][1],bz=p[3][2]-p[0][2]; int cx=cross(ay,bz,az,by),cy=cross(az,bx,ax,bz),cz=cross(ax,by,ay,bx);
		int l=froot((int)(((long)cx*cx+(long)cy*cy+(long)cz*cz)>>12)); if (l<1) l=1; for (int k=0;k<4;k++) { int[] v=vert[nvert++]; v[0]=p[k][0]; v[1]=p[k][1]; v[2]=p[k][2]; v[3]=(byte)(cx*126/l); v[4]=(byte)(cy*126/l); v[5]=(byte)(cz*126/l); v[6]=k==0||k==3?u0:u1; v[7]=k<2?v0:v1; } }
	static final int[][] boxface={{7,6,2,3},{4,5,1,0},{5,7,3,1},{6,4,0,2},{6,7,5,4},{0,1,3,2}};
	/* sizes in thousandths */
	static void box(int x,int y,int z,int w,int h,int d,int tw,int td,int u,int v) { int[][] q=new int[8][3]; for (int i=0;i<8;i++) { boolean up=i>3; int ww=F(up?tw:w),dd=F(up?td:d); q[i][0]=F(x)+((i&1)!=0?ww:-ww); q[i][1]=F(y)+(up?F(h):-F(h)); q[i][2]=F(z)+((i&2)!=0?dd:-dd); }
		for (int k=0;k<6;k++) { for (int j=0;j<4;j++) for (int c=0;c<3;c++) p4[j][c]=q[boxface[k][j]][c]; face(p4,0,0,u,v); } }
	static void put3(int k,int x,int y,int z) { p4[k][0]=x; p4[k][1]=y; p4[k][2]=z; }
	static void done(int m,int tex) { mtex[m]=tex; quads[m]=(nvert-first[m])/4; first[m+1]=nvert; }
	static void models() {
		for (int k=0;k<2;k++) { int a=k*16384+3000,c=fcos(a)*6/10,s=fsin(a)*6/10; put3(0,-c,F(2200),-s); put3(1,c,F(2200),s); put3(2,c,0,s); put3(3,-c,0,-s); face(p4,0,0,255,255); for (int i=1;i<=4;i++) { int[] v=vert[nvert-i]; v[4]=110; v[3]/=2; v[5]/=2; } } done(M_TREE,T_LEAF);
		box(0,0,0,160,120,700,80,450,120,255); box(-500,-20,-250,380,30,220,380,100,255,120); box(500,-20,-250,380,30,220,380,100,255,120); box(0,280,-500,30,200,180,30,80,120,120); done(M_SHIP,T_METAL);
		for (int k=0;k<8;k++) { int a=k*8192,b=a+8192,c=fcos(a),s=fsin(a),c2=fcos(b),s2=fsin(b); put3(0,c/50,F(260),s/50); put3(1,c2/50,F(260),s2/50); put3(2,c2*8/10,0,s2*8/10); put3(3,c*8/10,0,s*8/10); face(p4,k*30,0,k*30+30,255); put3(0,c*8/10,0,s*8/10); put3(1,c2*8/10,0,s2*8/10); put3(2,c2*2/10,F(-150),s2*2/10); put3(3,c*2/10,F(-150),s*2/10); face(p4,k*30,0,k*30+30,255); } done(M_SAUCER,T_METAL);
		box(0,280,0,360,140,800,340,740,255,120); box(0,540,-100,300,130,420,220,240,120,120); done(M_CAR,T_METAL);
		for (int k=0;k<4;k++) box((k&1)!=0?360:-360,150,(k&2)!=0?500:-500,70,150,150,70,150,60,60); done(M_WHEELS,T_CLOTH);
		box(0,1000,0,800,1000,800,800,800,255,255); done(M_HOUSE,T_HOUSE);
		box(0,900,0,50,900,50,30,30,30,255); box(250,1800,0,300,40,60,300,60,255,30); done(M_LAMP,T_CLOTH);
		box(0,240,0,150,240,100,210,120,200,255); done(M_BODY,T_CLOTH);
		box(0,130,0,90,130,100,100,100,255,120); done(M_HEAD,T_BALL);
		box(0,-170,0,50,170,50,75,75,100,200); done(M_LIMB,T_CLOTH);
		for (int j=0;j<BALLN;j++) for (int i=0;i<BALLN+2;i++) { int n=65536/(BALLN+2),b=32768/BALLN; for (int k=0;k<4;k++) { int a=(i+(k==0||k==3?1:0))*n,e=(j+(k>1?1:0))*b; put3(k,fmul(fsin(e),fcos(a))*6/10,fcos(e)*6/10,-fmul(fsin(e),fsin(a))*6/10); } int f=nvert; face(p4,(i+1)*255/(BALLN+2),j*255/BALLN,i*255/(BALLN+2),(j+1)*255/BALLN); for (int k=0;k<4;k++) { int[] q=vert[f+k]; q[3]=q[0]*126/2458; q[4]=q[1]*126/2458; q[5]=q[2]*126/2458; } } done(M_BALL,T_BALL);
		box(0,500,0,500,500,500,500,500,255,255); done(M_CRATE,T_HOUSE); }

	/* ---- pictures: colour of one point ---- */
	static int part(int v) { return v<0?0:v>255?255:v; }
	static int rgba(int r,int g,int b,int a) { return a<<24|part(r)<<16|part(g)<<8|part(b); }
	static int texel(int t,int x,int y) { int n=noise(x*8,y*8,8),m=noise(x*32,y*32,32),k=hash(x>>>5,y>>>5),v,a,b; switch (t) {
		case T_GRASS: v=(n+m+k/2)/40; return rgba(28+v*2/5,62+v*3/5,18+v/6,255);
		case T_ROAD: v=70+(m+k)/160; if (x<330||x>3765) return ((y>>8)&2)!=0?rgba(220,60,50,255):rgba(225,225,220,255); if ((iabs(x-1365)<50||iabs(x-2730)<50)&&((y>>9)&3)<2) return rgba(230,230,200,255); return rgba(v,v,v+6,255);
		case T_LEAF: { int w=iabs(x-2048),f=y%1024; boolean on; if (y>3700) on=w<200; else on=w<(f*7/16+y*3/10)+200-n/8+m/16; if (!on||y<60) return rgba(30,70,30,0); if (y>3700||w<70) return rgba(95+m/90,66+m/110,36,255); return rgba(18+n/90,70+(n+k)/60-f/40,24+m/200,255); }
		case T_METAL: v=165+n/60+k/250; if ((x&1023)<70||(y&1023)<70) v-=80; if (((x>>10)+(y>>10)*3)%5==0) return rgba(v-90,v-40,v+20,255); return rgba(v,v,v+8,255);
		case T_HOUSE: { int i=x&1023,j=y&1023; if (i>240&&i<790&&j>200&&j<800) return hash(x>>>10,y>>>10)>2200?rgba(250,225-j/14,140,255):rgba(45,65+j/12,95+j/9,255); v=150+m/70+k/170; if ((y&255)<30||((x+((y>>8)&1)*128)&255)<24) v-=45; return rgba(v,v*3/4,v*5/8,255); }
		case T_CLOTH: v=150+n/60+(((x>>7)^(y>>7))&1)*18+k/200; return rgba(v,v,v,255);
		case T_WATER: v=(n+m)/50; return rgba(30+v/2,80+v*3/4,140+v/2,255);
		case T_GLOW: a=x-2048; b=y-2048; v=255-froot((a*a+b*b)>>12)/8; if (v<0) v=0; return rgba(255,255,255,v*v/255);
		case T_BALL: v=n/40; return (((x>>9)^(y>>9))&1)!=0?rgba(200+v/3,90+v/2,50,255):rgba(230,215+v/4,190,255);
		case T_SKY: n=noise(x*4,y*3,4)*6/10+noise(x*8,y*8,8)*4/10-2000; if (n<0) n=0; n=n*(4096-y/2)>>12; return rgba(60+y/38+n/9,110+y/45+n/12,205+y/120+n/40,255);
		default: return 0; } }
	static int flame(int i) { return rgba(i*3,i>70?(i-70)*3/2:0,i>170?(i-170)*3:0,0); }
	static final byte[][] tx=new byte[11][TS*TS]; static final int[][] pal=new int[11][32]; static final int[] row=new int[MATS*2048],matc=new int[MATS],matt=new int[MATS]; static int nmat;
	/* 32 colours for each picture: the ones that are there most, then everything takes the nearest */
	static void colours(int t) { int keep=t==T_LEAF?1:0; int[] pt=new int[TS*TS],many=new int[4096]; for (int y=0;y<TS;y++) for (int x=0;x<TS;x++) { int c=t==T_SKY?texel(t,x*4096/TS,y*4096/TS):texel(t,x*4096/TS+32,y*4096/TS+32); pt[y*TS+x]=c; if (c<0) many[((c>>20)&15)|((c>>8)&240)|((c<<4)&3840)]++; }
		int n=keep; while (n<32) { int b=0; for (int i=1;i<4096;i++) if (many[i]>many[b]) b=i; if (many[b]==0) break; many[b]=0; pal[t][n++]=(b&15)*17<<16|(b>>4&15)*17<<8|(b>>8)*17; for (int i=0;i<4096;i++) if (many[i]!=0&&iabs((i&15)-(b&15))+iabs((i>>4&15)-(b>>4&15))+iabs((i>>8)-(b>>8))<2) many[i]>>=2; }
		for (int i=0;i<TS*TS;i++) { int c=pt[i]; if (c>=0) { tx[t][i]=0; continue; } int best=1<<30,k=keep; for (int j=keep;j<n;j++) { int q=pal[t][j],r=(c>>16&255)-(q>>16),g=(c>>8&255)-(q>>8&255),b=(c&255)-(q&255),d=r*r+2*g*g+b*b; if (d<best) { best=d; k=j; } } tx[t][i]=(byte)k; } }
	/* a picture in a colour: 8 brightnesses by 8 degrees of haze */
	static int material(int t,int c) { for (int i=0;i<nmat;i++) if (matc[i]==c&&matt[i]==t) return i; if (nmat==MATS) return 0; int m=nmat++; matc[m]=c; matt[m]=t; for (int h=0;h<8;h++) for (int l=0;l<8;l++) for (int i=0;i<32;i++) { int p=pal[t][i],o=0,k=t==T_FIRE||t==T_SKY?256:86+l*24,q=t==T_SKY?0:h; for (int s=16;s>=0;s-=8) { int haze=s==16?196:s==8?222:246,v=(p>>s&255)*(c>>s&255)/255*k>>8; o=o<<8|(v+((haze-v)*q>>3)); } row[m*2048+h*256+l*32+i]=o; } return m; }

	/* ---- painting ---- */
	static final int PS=16; static final int[] poly=new int[MAXPOLY*PS],next=new int[MAXPOLY],ot=new int[OT]; static int npoly; static final int[] picture=new int[W*H],recip=new int[H+1],rnear=new int[2048],rfar=new int[2048];
	static void span(int[] s,int d,int n,int p,int dp,byte[] t,int[] c,int r) { for (int e=d+n;d<e;d++) { s[d]=c[r+t[(p>>20&4032)+(p>>10&63)]]; p+=dp; } }
	static void holes(int[] s,int d,int n,int p,int dp,byte[] t,int[] c,int r) { for (int e=d+n;d<e;d++) { int k=t[(p>>20&4032)+(p>>10&63)]; if (k!=0) s[d]=c[r+k]; p+=dp; } }
	static void adds(int[] s,int d,int n,int p,int dp,byte[] t,int c) { int rb=c&0xff00ff,g=c&0xff00; for (int e=d+n;d<e;d++) { int k=t[(p>>20&4032)+(p>>10&63)]; p+=dp; if (k!=0) { int o=s[d],x=(o&0xff00ff)+((rb*k>>>5)&0xff00ff),y=(o&0xff00)+((g*k>>>5)&0xff00); if ((x&0x1000000)!=0) x=x&0xffff|0xff0000; if ((x&0x100)!=0) x=x&0xff0000|0xff; if ((y&0x10000)!=0) y=0xff00; s[d]=x|y; } } }
	static void darks(int[] s,int d,int n,int p,int dp,byte[] t) { for (int e=d+n;d<e;d++) { if (t[(p>>20&4032)+(p>>10&63)]>5) s[d]=s[d]>>1&0x7f7f7f; p+=dp; } }
	static void paint(int o) { final int[] p=poly; int a=o,b=o+4,c=o+8,t; if (p[a+1]>p[b+1]) { t=a; a=b; b=t; } if (p[b+1]>p[c+1]) { t=b; b=c; c=t; } if (p[a+1]>p[b+1]) { t=a; a=b; b=t; }
		int x0=p[a],y0=p[a+1],x1=p[b],y1=p[b+1],x2=p[c],y2=p[c+1]; if (y2==y0) return; int area=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); if (area==0) return; int u0=p[a+2],v0=p[a+3],ub=p[b+2]-u0,uc=p[c+2]-u0,vb=p[b+3]-v0,vc=p[c+3]-v0;
		int ia=(1<<28)/area,du=(int)(((long)(ub*(y2-y0)-uc*(y1-y0))*ia)>>12),dv=(int)(((long)(vb*(y2-y0)-vc*(y1-y0))*ia)>>12),dp=(dv>>6<<16)+(du>>6);
		int h=recip[y2-y0],sx=(x2-x0)*h>>4,su=uc*h>>4,sv=vc*h>>4,r=p[o+12],kind=p[o+14]; byte[] tp=tx[p[o+13]]; int line=y0*W,lx=(x0<<16)+32768,lu=(u0<<16)+16384,lv=(v0<<16)+16384;
		for (int half=0;half<2;half++) { int xa=half!=0?x1:x0,n=half!=0?y2-y1:y1-y0; if (n==0) continue; int ex=(xa<<16)+32768,se=((half!=0?x2:x1)-xa)*recip[n]>>4; for (;n-->0;line+=W) { int l=lx>>16,k=(ex>>16)-l,u=lu,v=lv; if (k<0) { k=-k; u-=du*k; v-=dv*k; l=ex>>16; } if (k>0) { int q=(v>>6<<16)+(u>>6&65535); if (kind==0) span(picture,line+l,k,q,dp,tp,row,r); else if (kind==1) holes(picture,line+l,k,q,dp,tp,row,r); else if (kind==2) adds(picture,line+l,k,q,dp,tp,r); else darks(picture,line+l,k,q,dp,tp); } lx+=sx; lu+=su; lv+=sv; ex+=se; } } }

	/* ---- corners to the screen: x y z from the camera, u v, place on the screen ---- */
	static int[][] cl=new int[12][7],cm=new int[12][7]; static final int[][] quad=new int[4][7]; static int farther;
	static void onscreen(int[] c) { int z=c[2]; if (z<NEAR) return; int f=z<16384?rnear[z>>3]:rfar[(z>>7)&2047]; c[5]=W/2+((c[0]*f)>>12); c[6]=H/2-((c[1]*f)>>12); }
	static void copy(int[] a,int[] b) { b[0]=a[0]; b[1]=a[1]; b[2]=a[2]; b[3]=a[3]; b[4]=a[4]; b[5]=a[5]; b[6]=a[6]; }
	static int off(int[] c,int side) { return side==0?c[5]:side==1?W-c[5]:side==2?c[6]:H-c[6]; }
	static int cut(int[][] in,int n,int[][] out,int side) { int m=0; for (int i=0;i<n;i++) { int[] a=in[i],b=in[i+1==n?0:i+1]; int da=off(a,side),db=off(b,side); if (da>=0) copy(a,out[m++]); if ((da<0)!=(db<0)) { int f=(da<<8)/(da-db); int[] o=out[m++]; for (int k=3;k<7;k++) o[k]=a[k]+((b[k]-a[k])*f>>8); if (side==0) o[5]=0; if (side==1) o[5]=W; if (side==2) o[6]=0; if (side==3) o[6]=H; } } return m; }
	/* a piece of 4 corners; cull: only its front */
	static void piece(int[][] q,int r,int t,int kind,boolean cull) { int zs=0,in=0,m=0; for (int i=0;i<4;i++) { zs+=q[i][2]; if (q[i][2]>=NEAR) in++; } if (in==0) return; if (in<4) { for (int i=0;i<4;i++) { int[] a=q[i],b=q[(i+1)&3]; if (a[2]>=NEAR) copy(a,cl[m++]); if ((a[2]<NEAR)!=(b[2]<NEAR)) { int f=((NEAR-a[2])*256)/(b[2]-a[2]); int[] o=cl[m++]; for (int k=0;k<5;k++) o[k]=a[k]+((b[k]-a[k])*f>>8); o[2]=NEAR; onscreen(o); } } } else { for (int i=0;i<4;i++) copy(q[i],cl[i]); m=4; }
		int nx=1<<30,xx=-nx,ny=nx,xy=-nx; for (int i=0;i<m;i++) { int x=cl[i][5],y=cl[i][6]; if (x<nx) nx=x; if (x>xx) xx=x; if (y<ny) ny=y; if (y>xy) xy=y; } if (xx<=0||nx>=W||xy<=0||ny>=H) return;
		if (cull) { int a=0; if (m==4) a=(cl[2][5]-cl[0][5])*(cl[3][6]-cl[1][6])-(cl[3][5]-cl[1][5])*(cl[2][6]-cl[0][6]); else for (int i=0;i<m;i++) { int[] b=cl[i],c=cl[i+1==m?0:i+1]; a+=b[5]*c[6]-c[5]*b[6]; } if (a>=0) return; }
		int out=(nx<0?1:0)|(xx>W?2:0)|(ny<0?4:0)|(xy>H?8:0); if (out!=0) for (int k=0;k<4;k++) if ((out>>k&1)!=0) { m=cut(cl,m,cm,k); int[][] w=cl; cl=cm; cm=w; } if (m<3) return;
		int o=(((zs>>2)+farther)>>6)*OT>>12; if (o<0) o=0; if (o>=OT) o=OT-1; int[] a=cl[0]; for (int i=2;i<m;i++) { if (npoly>=MAXPOLY) return; int e=npoly*PS; int[] b=cl[i-1],c=cl[i]; poly[e]=a[5]; poly[e+1]=a[6]; poly[e+2]=a[3]; poly[e+3]=a[4]; poly[e+4]=b[5]; poly[e+5]=b[6]; poly[e+6]=b[3]; poly[e+7]=b[4]; poly[e+8]=c[5]; poly[e+9]=c[6]; poly[e+10]=c[3]; poly[e+11]=c[4]; poly[e+12]=r; poly[e+13]=t; poly[e+14]=kind; next[npoly]=ot[o]; ot[o]=npoly++; } }

	/* ---- models: every corner once ---- */
	static final int[][] up=new int[UNIQ][3],seenc=new int[UNIQ][7]; static final int[] ufirst=new int[M_COUNT+1],uat=new int[MAXVERT]; static final int[][] vm=new int[3][3]; static final int[] sunv={1802,3072,2007},landlight=new int[MAP*MAP]; static final boolean[] landwet=new boolean[MAP*MAP]; static int mgrass,mwater,mroad,msky,mleaf;
	static void ready() { for (int i=0;i<2048;i++) { rnear[i]=FOCAL*4096/(i*8+4); rfar[i]=FOCAL*4096/(i*128+64); } for (int i=1;i<=H;i++) recip[i]=(1<<20)/i;
		int n=0; for (int k=0;k<M_COUNT;k++) { ufirst[k]=n; for (int i=first[k];i<first[k+1];i++) { int[] v=vert[i]; v[6]=v[6]*(TS-1)/255; v[7]=v[7]*(TS-1)/255; int j=ufirst[k]; for (;j<n;j++) if (up[j][0]==v[0]&&up[j][1]==v[1]&&up[j][2]==v[2]) break; if (j==n) { up[n][0]=v[0]; up[n][1]=v[1]; up[n][2]=v[2]; n++; } uat[i]=j-ufirst[k]; } } ufirst[M_COUNT]=n;
		for (int t=0;t<=T_SKY;t++) if (t!=T_FIRE&&t!=T_GLOW) colours(t); for (int i=0;i<TS*TS;i++) tx[T_GLOW][i]=(byte)((texel(T_GLOW,(i&63)*64+32,(i>>6)*64+32)>>>24)*31/255); for (int i=0;i<32;i++) pal[T_FIRE][i]=flame(i*8+7);
		mgrass=material(T_GRASS,0xffffff); mwater=material(T_WATER,0xffffff); mroad=material(T_ROAD,0xffffff); msky=material(T_SKY,0xffffff); mleaf=material(T_LEAF,0xffffff);
		for (int j=0;j<MAP;j++) for (int i=0;i<MAP;i++) { int a=hmap[j*64+i],b=hmap[j*64+((i+1)&63)],c=hmap[((j+1)&63)*64+i],d=hmap[((j+1)&63)*64+((i+1)&63)],dx=(a+c-b-d)/2,dz=(a+b-c-d)/2,l=froot(4096+(dx>>6)*(dx>>6)+(dz>>6)*(dz>>6)); int v=(int)(((long)dx*sunv[0]+(long)4096*sunv[1]+(long)dz*sunv[2])/l),g=(v*8>>12)+(hash(i,j+500)>>11); landlight[j*64+i]=g<0?0:g>7?7:g; landwet[j*64+i]=(a+b+c+d)/4<WATER; } }
	static int rowof(int m,int l,int z) { int h=(z-10*ONE)*7/(26*ONE); if (h<0) h=0; if (h>7) h=7; if (l<0) l=0; if (l>7) l=7; return m*2048+h*256+l*32; }
	static void eye(int[] o,int x,int y,int z) { x>>=2; y>>=2; z>>=2; o[0]=(vm[0][0]*x+vm[0][1]*y+vm[0][2]*z)>>10; o[1]=(vm[1][0]*x+vm[1][1]*y+vm[1][2]*z)>>10; o[2]=(vm[2][0]*x+vm[2][1]*y+vm[2][2]*z)>>10; onscreen(o); }
	static final int[] t3=new int[7],lightv=new int[3]; static final int[][] m3=new int[3][3];
	static void mesh(int k,int[] a,int colour) { final int[][] m=m3; for (int r=0;r<3;r++) for (int j=0;j<3;j++) m[r][j]=(vm[r][0]*a[j*3]+vm[r][1]*a[j*3+1]+vm[r][2]*a[j*3+2])>>12; eye(t3,a[9],a[10],a[11]); for (int j=0;j<3;j++) lightv[j]=(a[j*3]*sunv[0]+a[j*3+1]*sunv[1]+a[j*3+2]*sunv[2])>>12;
		int b=ufirst[k],n=ufirst[k+1]-b; for (int i=0;i<n;i++) { int[] p=up[b+i],s=seenc[i]; s[0]=((m[0][0]*p[0]+m[0][1]*p[1]+m[0][2]*p[2])>>12)+t3[0]; s[1]=((m[1][0]*p[0]+m[1][1]*p[1]+m[1][2]*p[2])>>12)+t3[1]; s[2]=((m[2][0]*p[0]+m[2][1]*p[1]+m[2][2]*p[2])>>12)+t3[2]; onscreen(s); }
		boolean leaf=k==M_TREE; int mt=leaf?mleaf:material(mtex[k],colour&0xffffff),base=rowof(mt,0,t3[2]); for (int q=first[k];q<first[k+1];q+=4) { int[] a0=seenc[uat[q]],a1=seenc[uat[q+1]],a2=seenc[uat[q+2]],a3=seenc[uat[q+3]]; if (a0[2]>=NEAR&&a1[2]>=NEAR&&a2[2]>=NEAR&&a3[2]>=NEAR) { if (!leaf&&(a2[5]-a0[5])*(a3[6]-a1[6])-(a3[5]-a1[5])*(a2[6]-a0[6])>=0) continue; if ((a0[5]<0&&a1[5]<0&&a2[5]<0&&a3[5]<0)||(a0[5]>W&&a1[5]>W&&a2[5]>W&&a3[5]>W)) continue; }
			int[] v=vert[q]; int d=(v[3]*lightv[0]+v[4]*lightv[1]+v[5]*lightv[2])>>7,g=leaf?5:(d*5>>12)+3; if (g<0) g=0; if (g>7) g=7; copy(a0,quad[0]); copy(a1,quad[1]); copy(a2,quad[2]); copy(a3,quad[3]); for (int i=0;i<4;i++) { quad[i][3]=vert[q+i][6]; quad[i][4]=vert[q+i][7]; } piece(quad,base+g*32,mtex[k],leaf?1:0,!leaf); } }
	static final int[][] grid=new int[81][7];
	static void chunk(int cx,int cz,int x,int y,int z,int dist) { int s=dist>ROUGH?2:1,n=8/s; for (int j=0;j<=n;j++) for (int i=0;i<=n;i++) { int h=hmap[((cz*8+j*s)&63)*64+((cx*8+i*s)&63)]; if (h<WATER) h=WATER; int[] c=grid[j*9+i]; eye(c,x+(i*s-4)*ONE,y+h,z+(j*s-4)*ONE); c[3]=(i*s&3)*16; c[4]=(j*s&3)*16; }
		farther=ONE; for (int j=0;j<n;j++) for (int i=0;i<n;i++) { int[] a0=grid[j*9+i],a1=grid[j*9+9+i],a2=grid[j*9+10+i],a3=grid[j*9+i+1]; if (a0[2]<NEAR&&a1[2]<NEAR&&a2[2]<NEAR&&a3[2]<NEAR) continue; copy(a0,quad[0]); copy(a1,quad[1]); copy(a2,quad[2]); copy(a3,quad[3]); int u=a0[3],v=a0[4],w=16*s-1; quad[1][3]=u; quad[1][4]=v+w; quad[2][3]=u+w; quad[2][4]=v+w; quad[3][3]=u+w; quad[3][4]=v; int a=cx*8+i*s,b=cz*8+j*s; boolean wet=landwet[b*64+a]; int r=rowof(wet?mwater:mgrass,wet?6+((step>>3)+a+b)%2:landlight[b*64+a],a0[2]); if (wet) { int k=(step>>1)&63; for (int q=0;q<4;q++) { quad[q][3]+=k; quad[q][4]+=k>>1; } } piece(quad,r,wet?T_WATER:T_GRASS,0,false); } farther=0; }
	static void road(int i,int x,int y,int z) { for (int e=0;e<2;e++) { int q=(i+e)&(ROADS-1),dx=x+wrap(roadx[q]-roadx[i]),dz=z+wrap(roadz[q]-roadz[i]),dy=y+roady[q]-roady[i]+60; for (int k=0;k<5;k+=2) { int w=(k-2)*ONE*9/10; eye(grid[e*5+k],dx+fmul(fcos(roada[q]),w),dy,dz-fmul(fsin(roada[q]),w)); } } int r=rowof(mroad,6,grid[2][2]),v=(i&1)*32; farther=-ONE/4; for (int k=0;k<4;k+=2) { copy(grid[k],quad[0]); copy(grid[5+k],quad[1]); copy(grid[7+k],quad[2]); copy(grid[k+2],quad[3]); for (int e=0;e<4;e++) { quad[e][3]=k*16+(e>1?31:0); quad[e][4]=v+(e==1||e==2?31:0); } piece(quad,r,T_ROAD,0,false); } farther=0; }
	static final int[][] flat=new int[4][3];
	/* a see-through piece: strength in the top byte of c */
	static void sheet(int t,int c,boolean glow) { int a=c>>>24; if (a<8) return; for (int k=0;k<4;k++) { eye(quad[k],flat[k][0],flat[k][1],flat[k][2]); quad[k][3]=k==1||k==2?63:0; quad[k][4]=k>1?63:0; } farther=-ONE/2; if (t==T_FIRE) piece(quad,rowof(material(T_FIRE,0xffffff),0,0),T_FIRE,1,false); else if (glow) piece(quad,((c>>16&255)*a>>8)<<16|((c>>8&255)*a>>8)<<8|((c&255)*a>>8),T_GLOW,2,false); else piece(quad,0,T_GLOW,3,false); farther=0; }
	static void sky() { farther=60*ONE; for (int i=0;i<16;i++) for (int j=0;j<2;j++) { int a=i*4096,b=a+4096,yt=j!=0?6*ONE:20*ONE,yb=j!=0?-8*ONE:6*ONE,u=(i&3)*16; eye(quad[0],fsin(a)*24,yt,fcos(a)*24); eye(quad[1],fsin(b)*24,yt,fcos(b)*24); eye(quad[2],fsin(b)*24,yb,fcos(b)*24); eye(quad[3],fsin(a)*24,yb,fcos(a)*24); for (int e=0;e<4;e++) { quad[e][3]=u+(e==1||e==2?15:0); quad[e][4]=e<2?(j!=0?34:0):(j!=0?63:34); } piece(quad,msky*2048,T_SKY,0,false); } farther=0; }

	/* ---- the scenes ---- */
	static final int[] fwd=new int[3],rgt=new int[3],upp=new int[3],w1=new int[12],w2=new int[12],w3=new int[12];
	static boolean seen(int x,int y,int z,int r,int far) { int d=fmul(x,fwd[0])+fmul(y,fwd[1])+fmul(z,fwd[2]); if (d<-r||d>far+r) return false; int s=iabs(fmul(x,rgt[0])+fmul(y,rgt[1])+fmul(z,rgt[2])); if (s>fmul(d,SEEW)+r*3/2) return false; int u=iabs(fmul(x,upp[0])+fmul(y,upp[1])+fmul(z,upp[2])); return u<=fmul(d,SEEH)+r*3/2; }
	static void looking() { int a=fsin(yaw),b=fcos(yaw),c=fsin(pitch),d=fcos(pitch),e=fsin(roll),f=fcos(roll); fwd[0]=fmul(a,d); fwd[1]=c; fwd[2]=fmul(b,d); int u0=-fmul(a,c),u2=-fmul(b,c); rgt[0]=fmul(-b,f)+fmul(u0,e); rgt[1]=fmul(0,f)+fmul(d,e); rgt[2]=fmul(a,f)+fmul(u2,e); upp[0]=fmul(u0,f)-fmul(-b,e); upp[1]=fmul(d,f)-fmul(0,e); upp[2]=fmul(u2,f)-fmul(a,e); for (int k=0;k<3;k++) { vm[0][k]=rgt[k]; vm[1][k]=upp[k]; vm[2][k]=fwd[k]; } }
	static void stand(int[] m,int x,int y,int z,int turn,int lean,int w,int h,int l) { int a=fsin(turn),b=fcos(turn),c=fsin(lean),d=fcos(lean); m[0]=fmul(fmul(b,d),w); m[1]=fmul(c,w); m[2]=-fmul(fmul(a,d),w); m[3]=-fmul(fmul(b,c),h); m[4]=fmul(d,h); m[5]=fmul(fmul(a,c),h); m[6]=fmul(a,l); m[7]=0; m[8]=fmul(b,l); m[9]=x; m[10]=y; m[11]=z; }
	static void joint(int[] o,int[] m,int x,int y,int z,int r,int s) { int c=fsin(r),d=fcos(r),e=fsin(s),f=fcos(s); for (int k=0;k<3;k++) { int X=m[k],Y=m[3+k],Z=m[6+k],t=fmul(Y,d)+fmul(Z,c); o[6+k]=fmul(Z,d)-fmul(Y,c); o[k]=fmul(X,f)+fmul(t,e); o[3+k]=fmul(t,f)-fmul(X,e); o[9+k]=m[9+k]+fmul(X,x)+fmul(Y,y)+fmul(Z,z); } }
	static final int SKIN=0xf0d0b0;
	static void figure(int px,int pz,int pa,int ph,int hit,int size,int shirt,int legs) { int x=wrap(px-camx),z=wrap(pz-camz),y=height(px,pz)-camy; if (!seen(x,y+size*3/4,z,size,40*ONE)) return; int s=fsin(ph),c=fcos(ph),sw=hit!=0?ONE*2:ONE; stand(w1,x,y+size*68/100+fmul(iabs(c),size/24),z,pa,hit!=0?hit*150:0,size,size,size);
		mesh(M_BODY,w1,shirt); joint(w2,w1,0,F(500),0,fsin(ph*2)/8,0); mesh(M_HEAD,w2,SKIN); for (int k=0;k<2;k++) { int q=k!=0?-s:s,o=k!=0?ONE:-ONE; joint(w2,w1,o*9/100,0,0,fmul(q,sw)*7/4,0); mesh(M_LIMB,w2,legs); joint(w3,w2,0,F(-330),0,-(ONE+(k!=0?-c:c))*3/2,0); mesh(M_LIMB,w3,legs);
			joint(w2,w1,o*26/100,F(450),0,-fmul(q,sw)*7/4+(hit!=0?9000:0),k!=0?1500:-1500); mesh(M_LIMB,w2,shirt); joint(w3,w2,0,F(-330),0,5000,0); mesh(M_LIMB,w3,SKIN); } }
	static void bill(int tex,int x,int y,int z,int w,int h,int c) { for (int k=0;k<3;k++) { int a=fmul(rgt[k],w),b=fmul(upp[k],h),o=k==0?x:k==1?y:z; flat[0][k]=o-a+b; flat[1][k]=o+a+b; flat[2][k]=o+a-b; flat[3][k]=o-a-b; } sheet(tex,c,true); }
	static void at(int k,int x,int y,int z) { flat[k][0]=x; flat[k][1]=y; flat[k][2]=z; }
	static void shadow(int x,int y,int z,int r) { at(0,x-r,y,z-r); at(1,x+r,y,z-r); at(2,x+r,y,z+r); at(3,x-r,y,z+r); sheet(T_GLOW,0xa0101010,false); }
	static final int[] tint={0xf06060,0x50a0f0,0x70d060,0xf0d050,0xe070e0,0xe0e0e0,0x50d0e0,0xff8050};
	static final int[][] tree=new int[TREEMAX][]; static final int[] treeat=new int[65];
	static void forest() { int n=0; for (int c=0;c<64;c++) { treeat[c]=n; for (int k=0;k<64;k++) { int u=(c&7)*8+(k&7),v=(c>>3)*8+(k>>3),r=hash(u+100,v); if (r>=TREES||n>=TREEMAX) continue; int h=hmap[v*64+u]; if (h<WATER+300||(u>=20&&u<44&&v>=20&&v<44)) continue; boolean near=false; for (int q=0;q<ROADS;q+=2) if (iabs(roadx[q]-u*ONE)+iabs(roadz[q]-v*ONE)<ONE*7/2) near=true; if (near) continue;
		int[] t={((k&7)-4)*ONE,h-100,((k>>3)-4)*ONE,(short)(hash(u,v)*16),3300+(hash(u,v+9)>>1),r}; tree[n++]=t; } } treeat[64]=n; }
	static void land(int far,int trees) { int cx=(camx>>15)&7,cz=(camz>>15)&7,n=(far>>15)+1; if (n>4) n=4; int e=n>3?3:n; for (int pass=0;pass<(trees>0?2:1);pass++) for (int j=-n;j<=e;j++) for (int i=-n;i<=e;i++) { int a=(cx+i)&7,b=(cz+j)&7,x=((cx+i)*8+4)*ONE-camx,z=((cz+j)*8+4)*ONE-camz; if (!seen(x,-camy,z,7*ONE,far)) continue; if (pass==0) { int ax=iabs(x),az=iabs(z); chunk(a,b,x,-camy,z,ax>az?ax+az/2:az+ax/2); continue; }
		for (int k=treeat[b*8+a];k<treeat[b*8+a+1];k++) { int[] t=tree[k]; if (t[5]>=trees) continue; int q=x+t[0],y=t[1]-camy,w=z+t[2]; if (!seen(q,y+ONE,w,ONE,far)) continue; stand(w1,q,y,w,t[3],0,t[4],t[4],t[4]); mesh(M_TREE,w1,0xffffff); } } }
	static void house(int i,int k,int x,int y,int z) { int h=hash(i,k+77),o=(k!=0?1:-1)*(3*ONE+(h>>2)),c=fcos(roada[i]),s=fsin(roada[i]); if (((i/HOUSESTEP)&1)!=0) { o-=(k!=0?1:-1)*(ONE*6/5); stand(w1,x+fmul(c,o),y-200,z-fmul(s,o),roada[i]+(k!=0?32768:0),0,ONE,ONE,ONE); mesh(M_LAMP,w1,0xb0b0b0); } else { stand(w1,x+fmul(c,o),y-600,z-fmul(s,o),roada[i],0,ONE,ONE+h,ONE); mesh(M_HOUSE,w1,tint[h&7]|0x909090); } }
	static void draw() { npoly=0; for (int i=0;i<OT;i++) ot[i]=-1; if (scene==3) for (int i=0;i<TS*TS;i++) tx[T_FIRE][i]=(byte)(fire[i]>>3); looking(); sky(); scenery(); for (int i=OT-1;i>=0;i--) for (int k=ot[i];k>=0;k=next[k]) paint(k*PS); }
	static void scenery() {
		if (scene==0) { land(FAR0,TREES); for (int i=0;i<N_SHIP;i++) { Ship p=ship[i]; int x=wrap(p.x-camx),y=p.y-camy,z=wrap(p.z-camz); if (!seen(x,y,z,ONE,40*ONE)) continue; stand(w1,x,y,z,p.kind==2?step*900:p.a,p.kind==2?0:-p.b,ONE,ONE,ONE); mesh(p.kind==2?M_SAUCER:M_SHIP,w1,tint[i&7]); }
			for (int i=0;i<N_SHIP;i++) { Ship p=ship[i]; if (p.kind==2) continue; int x=wrap(p.x-fsin(p.a)*3/4-camx),y=p.y-camy,z=wrap(p.z-fcos(p.a)*3/4-camz); if (seen(x,y,z,ONE,24*ONE)) bill(T_GLOW,x,y,z,1300+((step&3)<<7),1300,0xc0ffa040); } }
		if (scene==1) { land(FAR1,TREES*2/3); for (int i=0;i<ROADS;i++) { int x=wrap(roadx[i]-camx),z=wrap(roadz[i]-camz),y=roady[i]-camy; if (seen(x,y,z,2*ONE,FAR1)) road(i,x,y,z); if (i%HOUSESTEP!=0||!seen(x,y+ONE,z,6*ONE,FAR1)) continue; for (int k=0;k<2;k++) { int o=(k!=0?1:-1)*4*ONE; if (seen(x+fmul(fcos(roada[i]),o),y+ONE,z-fmul(fsin(roada[i]),o),2*ONE,FAR1)) house(i,k,x,y,z); } }
			for (int i=0;i<N_CAR;i++) { Car c=car[i]; int x=wrap(c.x-camx),y=c.y-camy,z=wrap(c.z-camz); if (seen(x,y+60,z,ONE,FAR1)) { stand(w1,x,y+60,z,c.a+(c.want-c.lane)*2,(c.want-c.lane)/4,ONE,ONE,ONE); mesh(M_CAR,w1,tint[i&7]); mesh(M_WHEELS,w1,0x404040); } if (!seen(x,y,z,ONE,16*ONE)) continue; shadow(x,y+100,z,ONE*9/10); int a=fsin(c.a),b=fcos(c.a); for (int k=-1;k<2;k+=2) bill(T_GLOW,x-a*8/10+k*b/4,y+1300,z-b*8/10-k*a/4,900,900,0xd0ff3030); } }
		if (scene>1) land(FAR2,0);
		if (scene==2) { for (int i=0;i<256;i++) { int x=i&15,y=i>>4; if (x==0||y==0||x==15||y==15||!wall[(y*2)*WAY+x*2]) continue; int X=wrap((24+x)*ONE+ONE/2-camx),Z=wrap((24+y)*ONE+ONE/2-camz); if (!seen(X,-camy,Z,ONE,FAR2)) continue; stand(w1,X,-camy,Z,0,0,ONE*95/100,ONE*9/10,ONE*95/100); mesh(M_CRATE,w1,0xe8d8c0); }
			for (int i=0;i<N_MAN;i++) { Man m=man[i]; figure(m.x,m.z,m.a,m.ph,m.hit,ONE*6/5,m.team!=0?0xf06050:0x4080f0,m.team!=0?0x503030:0x304050); int x=wrap(m.x-camx),z=wrap(m.z-camz); if (seen(x,-camy,z,ONE,FAR2)) shadow(x,120-camy,z,ONE/2); if (m.hit!=0) bill(T_GLOW,x,ONE*3/2-camy,z,ONE/2,ONE/2,m.hit*6<<24|0xffff60); } }
		if (scene==3) { for (int i=0;i<N_BALL;i++) { Ball b=ball[i]; int x=wrap(b.x-camx),y=b.y-camy,z=wrap(b.z-camz); if (!seen(x,y,z,ONE*6/10,FAR2)) continue; stand(w1,x,y,z,b.x*2+b.z,b.y*3,ONE,ONE,ONE); mesh(M_BALL,w1,tint[i&7]|0x808080); }
			for (int i=0;i<4;i++) { int a=i*16384+step*40; figure(32*ONE+3*fsin(a),32*ONE+3*fcos(a),(a+16384)&65535,(step*450+i*9000)&65535,0,3*ONE,tint[i],0x505050); }
			for (int i=0;i<N_FIRE;i++) { int a=i*65536/N_FIRE+step*30,r=4+(i&1)*2,x=wrap(32*ONE+r*fsin(a)-camx),z=wrap(32*ONE+r*fcos(a)-camz); if (seen(x,ONE-camy,z,2*ONE,FAR2)) bill(T_FIRE,x,ONE*5/4-camy,z,ONE,ONE*3/2,0xe0ffffff); }
			for (int i=0;i<N_BEAM;i++) { int a=step*(200+i*37)+i*9000,X=wrap(32*ONE-camx),Z=wrap(32*ONE-camz),s=fsin(a),c=fcos(a),px=c/8,pz=-s/8,y0=3*ONE-camy,y1=ONE+iabs(fsin(a*2+i*3000))*2-camy; at(0,X-px,y0+1000,Z-pz); at(1,X+px,y0-1000,Z+pz); at(2,X+9*s+px*4,y1-3000,Z+9*c+pz*4); at(3,X+9*s-px*4,y1+3000,Z+9*c-pz*4); sheet(T_GLOW,0xb0000000|tint[i&7],true); }
			for (int i=0;i<N_SPARK;i++) { Spark p=spark[i]; int x=wrap(p.x-camx),y=p.y-camy,z=wrap(p.z-camz); if (!seen(x,y,z,ONE/4,FAR2)) continue; int t=p.t>31?31:p.t; bill(T_GLOW,x,y,z,ONE/6,ONE/6,t*8<<24|((i&1)!=0?0xffb040:0xff6030)); } } }
}
