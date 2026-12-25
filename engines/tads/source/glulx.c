/* The four scenes with pictures, for Glulx. The picture is thought 640 points wide and 400 high; box() and pic() fit it to the window.
   Here numbers may have 32 bits */
int shade(int c,int n)
{
 /* colour c, n of 64 parts bright */
 return c/65536*n/64*65536+c/256%256*n/64*256+c%256*n/64;
}
int flight_draw()
{
 int x; int y; int a; int b; int c; int i; int s; int j; int w;
 x=zz*2%640; pic(P_SKY,-x,0,640,170); pic(P_SKY,640-x,0,640,170);
 x=zz/2%640; pic(P_HILLS,-x,104,640,66); pic(P_HILLS,640-x,104,640,66);
 for (y=170; y<400; y=y+5) {
  a=16000/(y-155); b=(a*3+zz*8)/90; w=6*(y-160)/7; if (w<10) { w=10; }
  c=0x4a9838; j=0x3c8030; if (b%2==0) { c=0x3c8030; j=0x4a9838; }
  if (y<195) { c=shade(c,50)+0x202838; j=shade(j,50)+0x202838; }
  box(0,y,640,5,c);
  x=320-(shx-160)*(y-160)/60; x=(x+w*200)%(w*2)-w*2;
  while (x<640) { box(x,y,w,5,j); x=x+w*2; }
 }
 for (a=70; a>=4; a=a-1) {
  for (j=0; j<N_SHIP; j=j+1) {
   if (Z[j]==a) {
    x=320+X[j]*48/a; y=180+Y[j]*48/a; w=640/a; s=0;
    if (w<48) { s=1; } if (w<32) { s=2; } if (w<20) { s=3; }
    if (x>-80 && x<720) { if (j%2==0) { pic(P_FOE+s,x-w/2,y-w/2,w,w); } else { pic(P_UFO+s,x-w/2,y-w/2,w,w); } }
   }
  }
 }
 i=2-SN[(tick*2+64)%256]/50; pic(P_SHIP+i,shx*2-40,290,80,80);
 for (i=100; i<100+N_FLAKE; i=i+1) { w=2+U[i]+2; box(X[i]*2,Y[i]*2,w,w,0xffffff); }
 return 0;
}
int race_draw()
{
 int x; int y; int a; int b; int c; int i; int w; int d; int k;
 x=(zz/2+cam*2+1280)%640; pic(P_DUSK,-x,0,640,160); pic(P_DUSK,640-x,0,640,160);
 pic(P_SUN,440-cam/2,40,80,80);
 x=(cam*3+1280)%640; pic(P_RIDGE,-x,100,640,62); pic(P_RIDGE,640-x,100,640,62);
 for (y=160; y<400; y=y+4) {
  d=y-148; a=9600/d-22; c=320+(cam*(400-y)/240*(400-y)-cam*(400-y))/60; w=d*20/25; b=(a+zz)/12; k=d/12+1;
  box(0,y,640,4,0x58a040+(b%2)*0x0c1008);
  if (c-w<640 && c+w>0) {
   box(c-w-k,y,w*2+k*2,4,0xe03838+(b%2)*0x10b8b8); box(c-w,y,w*2,4,0x505058+(b%2)*0x040404);
   if (b%2==0) { box(c-w/3-k/4,y,k/2+1,4,0xf0f0f0); box(c+w/3-k/4,y,k/2+1,4,0xf0f0f0); }
  }
 }
 for (a=246; a>=4; a=a-1) {
  y=0;
  for (i=0; i<100+N_CAR; i=i+1) {
   if (i==N_TREE) { i=100; }
   if (Z[i]==a) {
    d=9600/(a+22); y=148+d; x=320+(cam*(400-y)/240*(400-y)-cam*(400-y))/60+X[i]*d/75; 
    if (i<100) { w=d*2/3; } else { w=d/2; }
    c=0; if (w<96) { c=1; } if (w<48) { c=2; } if (w<24) { c=3; }
    if (x>-w && x<640+w) { if (i<100) { pic(P_TREE+c,x-w/2,y-w,w,w); } else { pic(P_CAR+c,x-w/2,y-w,w,w); } }
   }
  }
 }
 pic(P_OWN,250+SN[(tick*3)%256]/6,260,140,140);
 return 0;
}
int crowd_draw()
{
 int x; int y; int i; int a; int b; int c;
 pic(P_NIGHT,0,0,640,250);
 x=zz%640; pic(P_RANGE,-x,120,640,130); pic(P_RANGE,640-x,120,640,130);
 x=zz*3%640; pic(P_WOOD,-x,170,640,190); pic(P_WOOD,640-x,170,640,190);
 for (i=0; i<3; i=i+1) { for (x=0; x<20; x=x+1) { if ((x/2+i)%5!=0) { pic(P_FLOOR,x*32,218+i*60,32,20); } } }
 for (y=358; y<400; y=y+3) {
  box(0,y,640,3,0x3060b0);
  for (x=0; x<40; x=x+1) {
   b=SN[(x*20+zz*5+y*9)%256]+SN[(x*6-zz*3+y*4+4096)%256];
   if (b>40) { c=0x5090d8; if (b>140) { c=0xa8e0ff; } box(x*16+b/16,y,16,3,c); }
  }
 }
 for (i=100; i<100+N_CRYS; i=i+1) { x=(X[i]+zz*2)%320*2; pic(P_CRYS+(zz/4+i)%4,x-10,Y[i]*2+SN[(zz*4+i*20)%256]/8+6,20,20); }
 for (i=0; i<N_MAN; i=i+1) { a=(X[i]/4+K[i]+64)%4; if (V[i]!=0) { a=1; } pic(P_CRIT+a,X[i]*2-18,Y[i]*2-34,36,36); }
 return 0;
}
int battle_draw()
{
 int c; int n; int x; int y; int dx; int dy; int h; int i; int m; int u; int r; int s; int t;
 for (y=0; y<200; y=y+20) { box(0,y,640,20,shade(0x384870,64-y/4)); }
 for (r=1; r<=22; r=r+1) {
  n=1600/r; h=200+r*9; s=r*3;
  box(0,h,640,11,shade(0x605040,s)); 
  dx=fx-fy*160/208; dy=fy+fx*160/208; x=px+(fx+fy*160/208)*n/10; y=py+(fy-fx*160/208)*n/10; dx=dx-(fx+fy*160/208); dy=dy-(fy-fx*160/208);
  for (c=0; c<32; c=c+1) { if (((x+dx*c*n/320)/512+(y+dy*c*n/320)/512)%2==0) { box(c*20,h,20,11,shade(0x887058,s)); } }
 }
 for (c=0; c<N_COL; c=c+1) {
  i=c*2-N_COL+1; dx=fx-fy*i*100/N_COL/130; dy=fy+fx*i*100/N_COL/130; x=px; y=py; n=0;
  while (MAP[y/1024*12+x/1024]==0) { x=x+dx; y=y+dy; n=n+8; }
  x=x-dx; y=y-dy; n=n-8;
  for (h=4; h>0; h=h/2) { if (MAP[(y+dy*h/8)/1024*12+(x+dx*h/8)/1024]==0) { x=x+dx*h/8; y=y+dy*h/8; n=n+h; } }
  m=MAP[(y+dy/8)/1024*12+(x+dx/8)/1024]; if (m==0) { m=MAP[(y+dy/4)/1024*12+(x+dx/4)/1024]; }
  u=x%1024; s=0; if ((x+dx/8)/1024!=x/1024) { u=y%1024; s=1; }
  n=n*16; if (n<64) { n=64; } WZ[c]=n; WU[c]=u; WM[c]=m*2+s;
 }
 for (i=0; i<N_ROBOT; i=i+1) { x=(X[i]-px)/64; y=(Y[i]-py)/64; OR[i]=x*fx/128+y*fy/128; }
 /* from far to near: walls and robots together */
 for (t=192; t>=0; t=t-1) {
  for (c=0; c<N_COL; c=c+1) { if (WZ[c]/64==t) { column(c); } }
  for (i=0; i<N_ROBOT; i=i+1) {
   if (OR[i]==t && t>3) {
    x=(X[i]-px)/64; y=(Y[i]-py)/64; s=y*fx/128-x*fy/128; n=4000/t;
    if (s<t*2 && s>-t*2) { m=0; if (n<160) { m=1; } if (n<80) { m=2; } if (n<40) { m=3; } x=320+s*416/t; pic(P_BOT+m,x-n/2,200+3300/t-n,n,n); if (Z[i]>0) { box(x-n/8,200-n/20,n/4,n/5,0xffe080); } }
   }
  }
 }
 for (i=100; i<100+N_SPARK; i=i+1) { if (Z[i]>0) { n=Z[i]/4+3; m=0xffd040; if (Z[i]<16) { m=0xff8020; } if (Z[i]<8) { m=0xa03018; } box(X[i]*2-n/2,Y[i]*2-n/2,n,n,m); } }
 return 0;
}
/* one strip of wall with its bricks */
int column(int c)
{
 int n; int h; int u; int l; int x; int w; int y; int r; int b; int k; int e; int top;
 n=WZ[c]; h=426000/n; u=WU[c]; l=70-n/220; if (l<10) { l=10; }
 b=0x4060a0; r=WM[c]/2; if (r==1) { b=0xa04030; } if (r==2) { b=0x3a7a48; } if (r==6) { b=0x508898; }
 if (WM[c]%2==1) { l=l*3/4; }
 b=shade(b,l); k=b/2/65536*65536+b/2/256%256/2*256+b%256/3; if (l>64) { l=64; }
 w=640/N_COL; x=c*w; top=200-h/2; if (h>5000) { return 0; }
 if (top<-3000) { return 0; }
 box(x,top,w,h,b);
 if (h<24) { return 0; }
 e=h/64+1;
 for (r=0; r<8; r=r+1) {
  y=top+r*h/8;
  if (y<400 && y+h/8>0) {
   box(x,y,w,e,k);
   if ((u+r%2*128)%256<1+n/40+6) { box(x,y,w,h/8,k); } else { y=(u/43*7+r*13)%5; if (y==0) { box(x,top+r*h/8+e,w,h/8-e,shade(b,54)); } if (y==1) { box(x,top+r*h/8+e*2,w,h/16,b+0x0a0a0a); } }
  }
 }
 return 0;
}
int WZ[160]; int WU[160]; int WM[160];
