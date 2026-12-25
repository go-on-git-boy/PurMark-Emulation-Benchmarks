/* The benchmark, written once in a small part of C. cc.py turns it into Inform 6 (Z-machine, Glulx) and into TADS 3 program code; a PC compiler takes it as it is.
   Rules: every number fits into 16 bits with a sign; only int; no ?:, no ^, no +=; "text" means its place in the list TXT */
#include "conf.h"
int RR[17]; int ri; int rj; int c1; int c2;
int fr; int tick; int scene;
int CC[1320]; int CA[1320];
int X[200]; int Y[200]; int Z[200]; int U[200]; int V[200]; int K[200]; int OR[200];
int ZB[60]; int CV[21];
int px; int py; int an; int wp; int fx; int fy; int cam; int zz; int shx;

int rnd(int n)
{
 ri=ri+1; if (ri>=17) { ri=0; }
 rj=rj+1; if (rj>=17) { rj=0; }
 RR[ri]=(RR[ri]+RR[rj])%10007;
 return RR[ri]%n;
}
int mix(int v)
{
 v=v%1000+1000;
 c1=(c1*3+v)%10007; c2=(c2*2+v)%12007;
 return 0;
}
int seed(int s)
{
 int i;
 ri=0; rj=5;
 for (i=0; i<17; i=i+1) { s=(s*101+37)%251; RR[i]=s*39+i; }
 for (i=0; i<60; i=i+1) { rnd(2); }
 return 0;
}
int put(int x,int y,int c,int f,int b)
{
 int i;
 if (x<0) { return 0; }
 if (x>=60) { return 0; }
 if (y<0) { return 0; }
 if (y>=21) { return 0; }
 i=y*60+x; if (b>7) { b=CA[i]/8; }
 CC[i]=c; CA[i]=f+b*8;
 return 0;
}
int clear(int a)
{
 int i;
 for (i=0; i<1320; i=i+1) { CC[i]=32; CA[i]=a; }
 return 0;
}
int words(int x,int y,int t,int a)
{
 y=y*60+x;
 while (TXT[t]!=0) { CC[y]=TXT[t]; CA[y]=a; y=y+1; t=t+1; }
 return 0;
}
int number(int x,int y,int v,int n)
{
 y=y*60+x+n;
 while (n>0) { y=y-1; CC[y]=48+v%10; v=v/10; n=n-1; }
 return 0;
}
int hex4(int x,int y,int v)
{
 int i; int d;
 y=y*60+x+3;
 for (i=0; i<4; i=i+1) { d=v%16; v=v/16; if (d>9) { d=d+7; } CC[y-i]=48+d; }
 return 0;
}
/* a figure: its middle x and its lowest line y */
int sprite(int s,int x,int y)
{
 int o; int w; int h; int i; int j; int c; int q;
 o=SO[s]; w=SP[o]; h=SP[o+1]; o=o+2;
 x=x-w/2; y=y-h+1;
 for (j=0; j<h; j=j+1) {
  if (y+j>=0 && y+j<21) {
   q=(y+j)*60+x;
   for (i=0; i<w; i=i+1) {
    c=SP[o];
    if (c!=0 && x+i>=0 && x+i<60) {
     CC[q+i]=c; c=SP[o+1];
     if (c>=64) { CA[q+i]=CA[q+i]/8*8+c-64; } else { CA[q+i]=c; }
    }
    o=o+2;
   }
  } else { o=o+w*2; }
 }
 return 0;
}
int status()
{
 int i; int n;
 for (i=1260; i<1320; i=i+1) { CC[i]=32; CA[i]=7; }
 words(1,21,TXS[scene],7);
 n=fr*20/STEPS;
 for (i=0; i<20; i=i+1) { CC[1293+i]=45; if (i<n) { CC[1293+i]=35; CA[1293+i]=3; } }
 return 0;
}

/* ---- FLIGHT: ships from far away, everyone with everyone, snow, a land in perspective */
int flight_new(int i)
{
 X[i]=rnd(320)-160; Y[i]=rnd(110)-60; Z[i]=56+rnd(16); K[i]=1+rnd(3); U[i]=rnd(5)-2; V[i]=rnd(3)-1;
 return 0;
}
int flight_set()
{
 int i;
 for (i=0; i<N_SHIP; i=i+1) { flight_new(i); Z[i]=4+rnd(66); }
 for (i=100; i<100+N_FLAKE; i=i+1) { X[i]=rnd(320); Y[i]=rnd(200); U[i]=rnd(3)-1; V[i]=2+rnd(4); }
 return 0;
}
int flight_step()
{
 int i; int j; int d;
 for (i=0; i<N_SHIP; i=i+1) {
  if (tick%2==0) { Z[i]=Z[i]-K[i]; }
  X[i]=X[i]+U[i]; if (tick%3==0) { Y[i]=Y[i]+V[i]; }
  if (Z[i]<4) { flight_new(i); }
  if (X[i]>200) { U[i]=-1; }
  if (X[i]<-200) { U[i]=1; }
  for (j=i+1; j<N_SHIP; j=j+1) {
   d=Z[i]-Z[j];
   if (d<3 && d>-3) {
    d=X[i]-X[j];
    if (d<14 && d>-14) {
     d=Y[i]-Y[j];
     if (d<10 && d>-10) {
      if (X[i]<X[j]) { U[i]=-2; U[j]=2; } else { U[i]=2; U[j]=-2; }
      V[i]=-V[i]; V[j]=-V[j]; mix(i+j); noise(1);
     }
    }
   }
  }
 }
 for (i=100; i<100+N_FLAKE; i=i+1) {
  X[i]=X[i]+U[i]+4; Y[i]=Y[i]+V[i];
  if (Y[i]>=200) { Y[i]=0; X[i]=rnd(320); }
  if (X[i]>=320) { X[i]=X[i]-320; }
 }
 shx=160+SN[(tick*2)%256]*3/4; zz=(zz+3)%4096;
 return 0;
}
int flight_draw()
{
 int x; int y; int a; int b; int c; int i; int s; int j;
 for (y=0; y<9; y=y+1) {
  a=(zz/6+y*y*3)%64;
  for (x=0; x<60; x=x+1) {
   i=y*60+x; CC[i]=32; CA[i]=4*8+7;
   if (y>0 && y<6) { b=(x+a)%64; c=CLOUD[(y-1)*64+b]; if (c==1) { CA[i]=7*8+6; } if (c==2) { CA[i]=6*8+7; CC[i]=126; } }
   if (y>5) { if (HILL[(x+zz/24)%64]>=9-y) { CA[i]=5*8; CC[i]=94; } }
  }
 }
 for (y=9; y<21; y=y+1) {
  a=1600/((y-8)*8); b=a+zz; c=(shx-160)/8;
  for (x=0; x<60; x=x+1) {
   i=y*60+x; s=((x-30)*(a/4+1)/6+c+2000)/8+b/12;
   if (s%2==0) { CA[i]=2*8; CC[i]=GR[(x*7+b)%16]; } else { CA[i]=3*8+2; CC[i]=GR[(x*5+b)%16]; }
  }
 }
 for (a=70; a>=4; a=a-1) {
  for (j=0; j<N_SHIP; j=j+1) {
   if (Z[j]==a) {
    x=(160+X[j]*24/a)*3/16; y=(90+Y[j]*24/a)/10; s=0;
    if (a<36) { s=1; }
    if (a<18) { s=2; }
    if (x>-4 && x<64) { if (j%2==0) { sprite(S_FOE+s,x,y); } else { sprite(S_UFO+s,x,y); } }
   }
  }
 }
 sprite(S_SHIP,shx*3/16,17);
 for (i=100; i<100+N_FLAKE; i=i+1) { put(X[i]*3/16,Y[i]/10,42,7,8); }
 return 0;
}

/* ---- RACE: a road with bends, cars and trees sorted by distance */
int race_set()
{
 int i;
 for (i=0; i<N_TREE; i=i+1) { Z[i]=(i*8)%240+4; X[i]=66+rnd(60); if (i%2==0) { X[i]=-X[i]; } K[i]=0; U[i]=0; }
 for (i=100; i<100+N_CAR; i=i+1) { Z[i]=(i-100)*240/N_CAR+4; X[i]=(rnd(3)-1)*44; K[i]=1; U[i]=1+rnd(2); }
 return 0;
}
int race_step()
{
 int i; int j; int d;
 zz=(zz+3)%4096; cam=SN[tick%256]/2+SN[(tick*3)%256]/6;
 for (i=0; i<N_TREE; i=i+1) { Z[i]=Z[i]-3; if (Z[i]<4) { Z[i]=Z[i]+240; X[i]=66+rnd(60); if (i%2==0) { X[i]=-X[i]; } } }
 for (i=100; i<100+N_CAR; i=i+1) {
  Z[i]=Z[i]-U[i];
  for (j=100; j<100+N_CAR; j=j+1) {
   d=Z[i]-Z[j];
   if (j!=i && d>0 && d<14) { d=X[i]-X[j]; if (d>-34 && d<34) { if (X[i]<=0) { X[i]=X[i]+2; } else { X[i]=X[i]-2; } mix(j); } }
  }
  if (Z[i]<4) { Z[i]=Z[i]+240; X[i]=(rnd(3)-1)*44; U[i]=1+rnd(2); mix(X[i]); }
 }
 return 0;
}
int race_draw()
{
 int x; int y; int a; int b; int c; int i; int w; int d;
 for (y=0; y<8; y=y+1) {
  a=1; if (y>2) { a=5; } if (y>5) { a=3; }
  for (x=0; x<60; x=x+1) {
   i=y*60+x; CC[i]=32; CA[i]=a*8+7;
   d=(x-40)*(x-40)/4+(y-4)*(y-4); if (d<6) { CA[i]=7*8+3; CC[i]=58; }
   b=(x+zz/9+cam/4+64)%64; if (y<5) { c=CLOUD[y*64+(b*2)%64]; if (c==1 && d>=6) { CA[i]=3*8+1; CC[i]=126; } }
   if (HILL[(x+cam/3+64)%64]>=8-y) { CA[i]=0*8+5; CC[i]=94; }
  }
 }
 for (y=8; y<21; y=y+1) {
  a=480/((y-7)*2)-15; d=(y-7); c=30+cam*(21-y)*(21-y)/400-cam*(21-y)/60; w=2+d*2; CV[y]=c; b=(a+zz)/12;
  for (x=0; x<60; x=x+1) {
   i=y*60+x; CC[i]=GR[(x*7+b*3)%16]; CA[i]=2*8+b%2*3;
   if (x>=c-w && x<=c+w) {
    CC[i]=32; CA[i]=0*8+7; if ((x*5+b*7)%11==0) { CC[i]=46; }
    if (x<=c-w+d/5 || x>=c+w-d/5) { CA[i]=(7-b%2*6)*8; }
    if (b%2==0) { if (x==c || (d>8 && x==c-1)) { CA[i]=7*8; } }
   }
  }
 }
 for (a=246; a>=4; a=a-1) {
  y=480/((a+15)*2)+7;
  for (i=0; i<100+N_CAR; i=i+1) {
   if (i==N_TREE) { i=100; }
   if (Z[i]==a) {
    if (y>20) { y=20; }
    b=y-7; x=CV[y]+X[i]*b/33; c=0;
    if (a<130) { c=1; }
    if (a<60) { c=2; }
    if (a<22) { c=3; }
    if (y>7) { if (i<100) { sprite(S_TREE+c,x,y); } else { sprite(S_CAR+c,x,y); } }
   }
  }
 }
 sprite(S_CAR+4,30+SN[(tick*3)%256]/40,20);
 return 0;
}

/* ---- CROWD: figures that jump and push each other, crystals, water */
int crowd_set()
{
 int i;
 for (i=0; i<N_MAN; i=i+1) { X[i]=rnd(300)+10; Y[i]=rnd(120); U[i]=1+rnd(3); if (i%2==0) { U[i]=-U[i]; } V[i]=0; K[i]=rnd(8); }
 for (i=100; i<100+N_CRYS; i=i+1) { X[i]=(i-100)*320/N_CRYS; Y[i]=10+rnd(40); }
 return 0;
}
int crowd_step()
{
 int i; int j; int d; int o;
 for (i=0; i<N_MAN; i=i+1) {
  o=Y[i]; V[i]=V[i]+1; if (V[i]>9) { V[i]=9; }
  Y[i]=Y[i]+V[i]; X[i]=X[i]+U[i];
  if (X[i]<6) { X[i]=6; U[i]=-U[i]; }
  if (X[i]>314) { X[i]=314; U[i]=-U[i]; }
  if (V[i]>0) {
   for (j=0; j<3; j=j+1) {
    d=109+j*30;
    if (o<=d && Y[i]>=d && (X[i]/32+j)%5!=0) { Y[i]=d; V[i]=0; if (rnd(20)<2) { V[i]=-7-rnd(4); mix(i); } }
   }
  }
  if (Y[i]>180) { Y[i]=0; X[i]=rnd(300)+10; V[i]=0; mix(X[i]); }
  for (j=i+1; j<N_MAN; j=j+1) {
   d=X[i]-X[j];
   if (d<6 && d>-6) { d=Y[i]-Y[j]; if (d<8 && d>-8) { d=U[i]; U[i]=U[j]; U[j]=d; if (X[i]<X[j]) { X[i]=X[i]-1; } else { X[i]=X[i]+1; } mix(j); } }
  }
 }
 zz=(zz+1)%4096;
 return 0;
}
int crowd_draw()
{
 int x; int y; int i; int a; int b;
 for (y=0; y<18; y=y+1) {
  for (x=0; x<60; x=x+1) {
   i=y*60+x; CC[i]=32; CA[i]=0;
   if (y<9) { if ((x*13+y*29+zz/12)%47==0) { CC[i]=46; CA[i]=7; } }
   if (HILL[(x+zz/8)%64]*2+HILL[(x*2+zz/4)%64]>=15-y) { CA[i]=4*8+6; if ((x+zz/8+y*3)%7==0) { CC[i]=94; } }
   if (HILL[(x*3+zz/2)%64]*2>=20-y) { CA[i]=2*8; CC[i]=GR[(x*3+zz/2+y*5)%16]; }
  }
 }
 a=(x+zz/20)%60;
 for (y=1; y<4; y=y+1) { for (x=46; x<52; x=x+1) { b=(x-49)*(x-49)+(y-2)*(y-2)*4; if (b<8) { put(x,y,32,0,7); } } }
 for (i=0; i<3; i=i+1) { for (x=0; x<60; x=x+1) { if ((x*16/3/32+i)%5!=0) { put(x,11+i*3,61,3,1); } } }
 for (y=18; y<21; y=y+1) {
  for (x=0; x<60; x=x+1) {
   b=SN[(x*12+zz*(3+y%3)*2+y*40)%256]; i=y*60+x; CC[i]=126; CA[i]=4*8+6;
   if (b>50) { CA[i]=6*8+7; }
   if (b>110) { CA[i]=7*8+6; }
  }
 }
 for (i=100; i<100+N_CRYS; i=i+1) { x=(X[i]+zz*2)%320*3/16; put(x,(Y[i]+SN[(zz*4+i*20)%256]/16+8)/10,KR[(zz/3+i)%4],6,8); }
 for (i=0; i<N_MAN; i=i+1) { a=(X[i]/8+K[i])%2; if (V[i]!=0) { a=2; } sprite(S_MAN+a+(i%3)*3,X[i]*3/16,Y[i]/10); }
 return 0;
}

/* ---- BATTLE: a maze seen from inside. One ray for every column, walls with bricks, a floor with squares, robots, sparks */
int wall(int x,int y)
{
 return MAP[y/1024*12+x/1024];
}
int battle_set()
{
 int i;
 px=1536; py=1536; an=0; wp=1;
 for (i=0; i<N_ROBOT; i=i+1) {
  X[i]=1536; Y[i]=1536;
  while (X[i]<3000 && Y[i]<3000 || wall(X[i],Y[i])!=0) { X[i]=rnd(12)*1024+512; Y[i]=rnd(12)*1024+512; }
  K[i]=rnd(4); Z[i]=0;
 }
 for (i=100; i<100+N_SPARK; i=i+1) { Z[i]=0; }
 return 0;
}
int battle_step()
{
 int i; int d; int x; int y; int g; int j;
 x=WAY[wp*2]*1024+512; y=WAY[wp*2+1]*1024+512;
 if (px==x && py==y) { wp=wp+1; if (wp>=N_WAY) { wp=0; } mix(wp); x=WAY[wp*2]*1024+512; y=WAY[wp*2+1]*1024+512; }
 g=0; if (y>py) { g=64; } if (x<px) { g=128; } if (y<py) { g=192; }
 d=(g-an+640)%256; if (d>=128) { d=d-256; }
 if (d>6) { d=6; } if (d<-6) { d=-6; }
 an=(an+d+256)%256;
 if (d<6 && d>-6) {
  if (g==0) { px=px+128; } if (g==64) { py=py+128; } if (g==128) { px=px-128; } if (g==192) { py=py-128; }
 }
 fx=SN[(an+64)%256]; fy=SN[an];
 for (i=0; i<N_ROBOT; i=i+1) {
  if (Z[i]>0) { Z[i]=Z[i]-1; }
  x=X[i]; y=Y[i]; d=K[i];
  if (d==0) { x=x+64; } if (d==1) { y=y+64; } if (d==2) { x=x-64; } if (d==3) { y=y-64; }
  if (x%1024==512 && y%1024==512) { if (rnd(3)==0) { K[i]=rnd(4); } }
  X[i]=x; Y[i]=y; d=K[i];
  g=x; j=y; if (d==0) { g=g+576; } if (d==1) { j=j+576; } if (d==2) { g=g-576; } if (d==3) { j=j-576; }
  if (wall(g,j)!=0) { K[i]=(d+1+rnd(3))%4; mix(i+K[i]); }
  if (d%2!=K[i]%2) { X[i]=x/1024*1024+512; Y[i]=y/1024*1024+512; }
  /* does it see the player */
  g=(px-x)/16; j=(py-y)/16; d=0;
  while (d<16) { if (wall(x+g*d,y+j*d)!=0) { d=99; } d=d+1; }
  if (d==16) { V[i]=1; if (tick%30==i) { Z[i]=10; boom(i); } } else { V[i]=0; }
 }
 for (i=100; i<100+N_SPARK; i=i+1) {
  if (Z[i]>0) {
   Z[i]=Z[i]-1; X[i]=X[i]+U[i]; Y[i]=Y[i]+V[i]; if (tick%2==0) { V[i]=V[i]+1; }
   if (Y[i]>195) { Y[i]=195; V[i]=-V[i]/2; }
  }
 }
 return 0;
}
int boom(int r)
{
 int i; int n; int qx; int qy; int f; int s;
 qx=(X[r]-px)/64; qy=(Y[r]-py)/64;
 f=qx*fx/128+qy*fy/128; s=qy*fx/128-qx*fy/128;
 if (f<4) { return 0; }
 s=160+s*277/f; n=0; if (s<0) { return 0; } if (s>319) { return 0; }
 mix(s); noise(0);
 for (i=100; i<100+N_SPARK; i=i+1) {
  if (Z[i]==0 && n<16) { n=n+1; Z[i]=12+rnd(20); X[i]=s; Y[i]=100; U[i]=rnd(17)-8; V[i]=rnd(11)-8; }
 }
 return 0;
}
int battle_draw()
{
 int c; int n; int x; int y; int dx; int dy; int h; int i; int m; int u; int r; int s; int t;
 for (r=11; r<21; r=r+1) {
  n=160/(r-10);
  for (c=0; c<60; c=c+1) {
   dx=fx-fy*(c*2-59)/104; dy=fy+fx*(c*2-59)/104; x=px+dx*n/2; y=py+dy*n/2; i=r*60+c;
   CC[i]=32; CA[i]=0; if ((x/512+y/512)%2==0) { CC[i]=46; CA[i]=3; if (r>13) { CC[i]=58; } if (r>16) { CC[i]=37; } }
  }
 }
 for (i=0; i<660; i=i+1) { CC[i]=32; CA[i]=4*8; if (i>=240) { CC[i]=45; } if (i>=420) { CA[i]=0; CC[i]=32; } }
 for (c=0; c<60; c=c+1) {
  dx=fx-fy*(c*2-59)/104; dy=fy+fx*(c*2-59)/104; x=px; y=py; n=0;
  while (MAP[y/1024*12+x/1024]==0) { x=x+dx; y=y+dy; n=n+8; }
  x=x-dx; y=y-dy; n=n-8;
  for (h=4; h>0; h=h/2) { if (MAP[(y+dy*h/8)/1024*12+(x+dx*h/8)/1024]==0) { x=x+dx*h/8; y=y+dy*h/8; n=n+h; } }
  m=MAP[(y+dy/8)/1024*12+(x+dx/8)/1024]; if (m==0) { m=MAP[(y+dy/4)/1024*12+(x+dx/4)/1024]; }
  u=x%1024; s=0; if ((x+dx/8)/1024!=x/1024) { u=y%1024; s=1; }
  n=n*16; if (n<256) { n=256; } ZB[c]=n; h=20480/n; if (h<2) { h=2; }
  t=m*8; if (m==0) { t=8; } i=h/2; if (i>10) { i=10; }
  for (r=10-i; r<=10+i; r=r+1) {
   y=(r-10)*32/h+16; x=u; if (y/4%2==1) { x=(u+128)%1024; }
   dx=32; if (n<4200) { if (x%256<56) { dx=124; } } if (n<3000) { if (y%4==0) { dx=95; } }
   if (dx==32 && s==1) { dx=58; }
   CC[r*60+c]=dx; CA[r*60+c]=t; if (m==4 && dx==58) { CA[r*60+c]=t+7; }
  }
 }
 for (t=190; t>=4; t=t-1) {
  for (i=0; i<N_ROBOT; i=i+1) {
   if (t==190) { x=(X[i]-px)/64; y=(Y[i]-py)/64; OR[i]=x*fx/128+y*fy/128; }
   if (OR[i]==t) {
    x=(X[i]-px)/64; y=(Y[i]-py)/64; s=y*fx/128-x*fy/128;
    if (s<t*2 && s>-t*2) { m=3; if (t>12) { m=2; } if (t>24) { m=1; } if (t>48) { m=0; } robot(m,30+s*52/t,10+160/t,t*64,Z[i]); }
   }
  }
 }
 for (i=100; i<100+N_SPARK; i=i+1) { if (Z[i]>0) { m=3; if (Z[i]<8) { m=1; } put(X[i]*3/16,Y[i]/10,42,m,8); } }
 return 0;
}
/* like sprite, but only where no wall stands in front */
int robot(int s,int x,int y,int d,int hit)
{
 int o; int w; int h; int i; int j; int c;
 o=SO[S_BOT+s]; w=SP[o]; h=SP[o+1]; o=o+2; if (y>20) { y=20; }
 x=x-w/2; y=y-h+1;
 for (j=0; j<h; j=j+1) {
  for (i=0; i<w; i=i+1) {
   c=SP[o];
   if (c!=0 && x+i>=0 && x+i<60) { if (ZB[x+i]>d) { if (hit>0) { put(x+i,y+j,c,1,3); } else { put(x+i,y+j,c,SP[o+1]%8,SP[o+1]/8); } } }
   o=o+2;
  }
 }
 return 0;
}

int sums(int n)
{
 int i;
 for (i=0; i<n; i=i+1) { mix(X[i]); mix(Y[i]); mix(Z[i]); }
 return 0;
}
int step()
{
 tick=tick+1;
 if (scene==0) { flight_step(); if (tick%15==0) { sums(N_SHIP); } }
 if (scene==1) { race_step(); if (tick%15==0) { sums(N_TREE); } mix(cam); }
 if (scene==2) { crowd_step(); if (tick%15==0) { sums(N_MAN); } }
 if (scene==3) { battle_step(); if (tick%15==0) { sums(N_ROBOT); } mix(px); mix(an); }
 return 0;
}
int draw()
{
 if (scene==0) { flight_draw(); }
 if (scene==1) { race_draw(); }
 if (scene==2) { crowd_draw(); }
 if (scene==3) { battle_draw(); }
 status();
 return 0;
}
int title()
{
 clear(0);
 words(6,3,"##############################################",3);
 words(6,5,TXNAME,7);
 words(6,7,"##############################################",3);
 words(6,10,"FOUR SCENES, EACH 10 SECONDS. IT PLAYS BY",7);
 words(6,11,TX1,7);
 words(6,12,TX2,7);
 words(6,15,"VERSION 1",6);
 return 0;
}
int results()
{
 clear(0);
 words(6,2,TXNAME,3);
 results_own();
 words(6,14,"CHECK",7); hex4(13,14,c1); hex4(17,14,c2);
 for (fr=0; fr<8; fr=fr+1) { CA[14*60+13+fr]=7; }
 if (c1==EXP1 && c2==EXP2) { words(6,15,"AS IT SHOULD BE",2); } else { words(6,15,"NOT AS IT SHOULD BE!",1); }
 return 0;
}
int game()
{
 int p;
 c1=1; c2=1; clear(0); title(); show(1); pause(40); begin();
 for (scene=0; scene<4; scene=scene+1) {
  seed(scene+3); tick=0; zz=0; cam=0; fr=0;
  if (scene==0) { flight_set(); }
  if (scene==1) { race_set(); }
  if (scene==2) { crowd_set(); }
  if (scene==3) { battle_set(); }
  sound(scene+1);
  while (fr<STEPS) {
   for (p=0; p<PER; p=p+1) { step(); }
   fr=fr+PER; draw(); show(0); beat();
  }
  ends(scene);
 }
 sound(0); results(); show(1);
 return 0;
}
