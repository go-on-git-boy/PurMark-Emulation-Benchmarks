/* bench.c: the four scenes for MicroW8 (320 x 240, 256 colours) and WASM-4 (160 x 160, 4 shades).
   Whole numbers only, one step for each picture, so that every run is the same. data.h comes from gen.py */
typedef unsigned char u8; typedef signed char s8; typedef short s16; typedef unsigned short u16; typedef int i32; typedef unsigned u32;
#include "data.h"
#define EXP(n) __attribute__((export_name(n)))
#define IMP(n) __attribute__((import_module("env"),import_name(n)))
#ifdef W4
#define W 160
#define NT 48
#define ND 72
#define H 160
#define buf ((u8*)39936) /* the last 25600 bytes */
IMP("tone") void tone(u32 f,u32 d,u32 v,u32 fl);
#else
#define W 320
#define NT 192
#define ND 320
#define H 240
#define buf ((u8*)120)
IMP("playNote") void playNote(i32 c,i32 n);
#endif
#define STEPS 630
#define TQ (TN*TN)
static i32 scene,step,seed,shown; static u32 ha; static i32 ybuf[W];
static i32 rnd(i32 n) { seed=(seed*1103515245u+12345u)&0x7fffffff; return (seed>>12)%n; }
static i32 sn(i32 a) { i32 i=a>>8&255,f=a&255; return SIN[i]+((SIN[(i+1)&255]-SIN[i])*f>>8); } /* a: 65536 to the round, result 4096 */
static i32 cs(i32 a) { return sn(a+16384); }
static void mark(i32 v) { ha=(ha^(u32)v)*16777619u; ha^=ha>>13; }
static i32 dark(i32 c,i32 d) {
#ifdef W4
	return c>d?c-d:1;
#else
	i32 k=(c&15)-d; return (c&240)|(k<0?0:k>15?15:k);
#endif
}
/* four neighbouring points read the texture a part of a texel apart: smooths it. In quarters of a texel */
static const u8 JU[4]={1,3,2,0},JV[4]={0,2,3,1};
#define FINE(u,v) (((TEX[TQ*2+((v)&(TN-1))*TN+((u)&(TN-1))]&15)-8)>>2)
static i32 lx[4],ly[4],nl;
static i32 light(i32 x,i32 y) { i32 b=0; for (i32 i=0;i<nl;i++) { i32 a=x-lx[i],c=y-ly[i],q=(90000-a*a-c*c)>>14; if (q>0) b+=q; } return b; }
static void fill(i32 x0,i32 y0,i32 x1,i32 y1,i32 c) { if (x0<0) x0=0; if (y0<0) y0=0; if (x1>W) x1=W; if (y1>H) y1=H; for (i32 y=y0;y<y1;y++) for (i32 x=x0;x<x1;x++) buf[y*W+x]=c; }
/* a figure with its feet at cx,by and h rows high. z: hidden where ybuf is nearer (if z>0). row: other colour in place of red */
static void spr(i32 id,i32 cx,i32 by,i32 h,i32 z,i32 flip,i32 row,i32 dk) {
	i32 sw=SPR[id][0],sh=SPR[id][1],w=h*sw/sh; const u8 *s=PIX+SPR[id][2]; if (h<1||w<1||h>H*2) return;
	i32 x0=cx-w/2,y0=by-h,du=(sw<<16)/w,dv=(sh<<16)/h,xa=x0<0?0:x0,xb=x0+w>W?W:x0+w,ya=y0<0?0:y0,yb=by>H?H:by;
	for (i32 x=xa;x<xb;x++) { if (z>0&&ybuf[x]<z) continue; i32 u=(x-x0)*du>>16; if (u>=sw) u=sw-1; if (flip) u=sw-1-u; i32 v=(ya-y0)*dv; const u8 *q=s+u; u8 *d=buf+ya*W+x;
		for (i32 y=ya;y<yb;y++,d+=W,v+=dv) { i32 c=q[(v>>16)*sw]; if (c) {
#ifndef W4
			if (row&&(c>>4)==1) c+=row*16;
#endif
			if (dk) c=dark(c,dk); *d=c; } } }
}
static i32 txt(const char *t,i32 x,i32 y,i32 c,i32 k) {
	for (;*t;t++,x+=6*k) { i32 g=*t-32; if (g<0||g>63) continue; for (i32 r=0;r<7;r++) for (i32 b=0;b<5;b++) if (FONT[g][r]>>(4-b)&1) { fill(x+b*k+1,y+r*k+1,x+b*k+k+1,y+r*k+k+1,BLACK); } for (i32 r=0;r<7;r++) for (i32 b=0;b<5;b++) if (FONT[g][r]>>(4-b)&1) fill(x+b*k,y+r*k,x+b*k+k,y+r*k+k,c); } return x; }
static i32 len(const char *t) { i32 n=0; while (t[n]) n++; return n; }
static void mid(const char *t,i32 y,i32 c,i32 k) { txt(t,(W-len(t)*6*k)/2,y,c,k); }
/* ---- things that move */
typedef struct { i32 x,y,z,a,v,k,t,hot; } Th; static Th T[NT]; static i32 nt; static struct { i32 x,y,z,vx,vy,t; } S[NS]; static i32 si;
static struct { i32 z,x,y,h,id,row,flip,dk; } D[ND]; static i32 nd;
static void draw(i32 zb) { /* far ones first */
	for (i32 i=1;i<nd;i++) { typeof(D[0]) q=D[i]; i32 j=i-1; while (j>=0&&D[j].z<q.z) { D[j+1]=D[j]; j--; } D[j+1]=q; }
	for (i32 i=0;i<nd;i++) spr(D[i].id,D[i].x,D[i].y,D[i].h,zb?D[i].z:0,D[i].flip,D[i].row,D[i].dk); nd=0; }
static void put(i32 z,i32 x,i32 y,i32 h,i32 id,i32 row,i32 flip,i32 dk) { if (nd<ND) { D[nd].z=z; D[nd].x=x; D[nd].y=y; D[nd].h=h; D[nd].id=id; D[nd].row=row; D[nd].flip=flip; D[nd].dk=dk; nd++; } }
static void shot(i32 x,i32 y,i32 z,i32 vx,i32 vy,i32 t) { S[si].x=x; S[si].y=y; S[si].z=z; S[si].vx=vx; S[si].vy=vy; S[si].t=t; si=(si+1)%NS; }
static void lights(i32 cx,i32 cy) { /* the four shots nearest to the eye */
	i32 dd[4]; nl=0; for (i32 i=0;i<NS;i++) if (S[i].t>0) { i32 a=S[i].x-cx,c=S[i].y-cy; if (a>4000||a<-4000||c>4000||c<-4000) continue; i32 d=a*a+c*c,j; if (nl<4) j=nl++; else if (dd[3]>d) j=3; else continue;
		while (j>0&&dd[j-1]>d) { dd[j]=dd[j-1]; lx[j]=lx[j-1]; ly[j]=ly[j-1]; j--; } dd[j]=d; lx[j]=S[i].x; ly[j]=S[i].y; } }
/* ---- FLIGHT: a land of heights, seen from above, with ships */
static i32 land(i32 x,i32 y) { return HGT[((y>>8)&(LN-1))*LN+((x>>8)&(LN-1))]; }
static void flight_start(void) { nt=44; for (i32 i=0;i<nt;i++) { T[i].x=rnd(20*256)-10*256; T[i].y=rnd(41*256)+3*256; T[i].z=rnd(420)-160; T[i].a=rnd(65536); T[i].k=i%3==0; T[i].v=20+rnd(20); T[i].hot=0; } }
static void flight(void) {
	i32 a=sn(step*90)*2,cx=step*26,cy=step*34,c=cs(a),s=sn(a),z=256,hor=H/3+(sn(step*200)*(H/20)>>12),ch=(land(cx,cy)+land(cx-(s*2>>4),cy+(c*2>>4)))*REL/2+230+(sn(step*140)*40>>12);
	for (i32 y=0;y<H;y++) { i32 k=y<hor+H/8?SKY0+y*SKYN/(hor+H/8):SKY0+SKYN-1; u8 *d=buf+y*W; for (i32 x=0;x<W;x++) d[x]=k; }
	for (i32 x=0;x<W;x++) ybuf[x]=H;
	for (i32 n=0;n<LAYERS;n++) { /* from near to far, each column fills upwards */
		i32 px=cx+(s*(z>>2)>>10)-(c*(z>>2)>>10),py=cy+(c*(z>>2)>>10)+(s*(z>>2)>>10),dx=(c*(z>>2)>>1)/(W/4),dy=-(s*(z>>2)>>1)/(W/4),k=(FOC*4096)/z,fog=n*FOGN/LAYERS; px<<=8; py<<=8;
		dx=dx; dy=dy;
		for (i32 x=0;x<W;x++,px+=dx,py+=dy) { i32 X=px>>16&(LN-1),Y=(py>>16&(LN-1))*LN,X1=(X+1)&(LN-1),Y1=(Y+LN)&(LN*LN-1),fx=px>>8&255,fy=py>>8&255,h0=HGT[Y+X]*(256-fx)+HGT[Y+X1]*fx,h1=HGT[Y1+X]*(256-fx)+HGT[Y1+X1]*fx,y=hor+((ch-((h0*(256-fy>>1)+h1*(fy>>1))*REL>>15))*k>>12); if (y<0) y=0; if (y<ybuf[x]) { i32 j=n&3,q=dark(COL[((py+JV[j]*16384>>16)&(LN-1))*LN+((px+JU[j]*16384>>16)&(LN-1))],fog-FINE(px>>11,py>>11)); u8 *d=buf+y*W+x; for (i32 l=ybuf[x]-y;l>0;l--,d+=W) *d=q; ybuf[x]=y; } }
		z+=z*6/256+24; }
	for (i32 i=0;i<nt;i++) { Th *t=T+i; if (t->hot) { t->hot--; if (!t->hot) { t->x=rnd(20*256)-10*256; t->y=44*256; } }
		t->a+=t->k?500:-420; i32 wx=t->x+(cs(t->a)*900>>12),wy=t->y+(sn(t->a)*700>>12); t->y-=t->v/6; if (t->y<2*256) { t->y+=42*256; t->x=rnd(20*256)-10*256; }
		mark(wx); mark(wy+t->z); if (wy>300) { i32 h=(t->k?SAUCH:SHIPH)*FOC/wy; put(wy,W/2+wx*(FOC/2)/wy,hor-t->z*(FOC/2)/wy+h/2,h,t->hot?BLAST+(20-t->hot)/5:t->k?SAUCER:SHIP,i%4==1?2:0,sn(t->a)>0,0); }
		if (rnd(90)==0) shot(wx,wy,t->z,(rnd(80)-40),t->k?-110:130,50); }
	for (i32 i=0;i<NS;i++) if (S[i].t>0) { S[i].t--; S[i].x+=S[i].vx; S[i].y+=S[i].vy; if (S[i].y<300) { S[i].t=0; continue; } mark(S[i].x+S[i].y); put(S[i].y,W/2+S[i].x*(FOC/2)/S[i].y,hor-S[i].z*(FOC/2)/S[i].y,30*FOC/S[i].y+2,SHOT,0,0,0);
		for (i32 j=0;j<nt;j++) { Th *t=T+j; if (t->hot) continue; i32 ex=t->x+(cs(t->a)*900>>12)-S[i].x,ey=t->y+(sn(t->a)*700>>12)-S[i].y; if (ex<200&&ex>-200&&ey<200&&ey>-200&&S[i].t<40) { t->hot=20; S[i].t=0; break; } } }
	draw(0); }
/* ---- RACE: a road, line by line */
static i32 bend(i32 d) { return (sn(d*9)*3+sn(d*23)*2)>>4; }
static void race_start(void) { nt=52; for (i32 i=0;i<nt;i++) { T[i].y=600+i*560; T[i].x=(i*97%5-2)*70; T[i].v=52+i%7*4; T[i].k=i%4; T[i].a=rnd(65536); } }
static i32 roadx[H];
static void race(void) {
	i32 pos=step*88,hor=H*2/5+(sn(step*300)*(H/40)>>12),cam=sn(step*350)*60>>12,b0=bend(pos>>5),b1=bend((pos>>5)+16)-b0;
	for (i32 y=0;y<hor;y++) { i32 k=SKY0+y*SKYN/hor,z=24000/(hor-y+6),v=(z*24+step*30)>>8,u=step*90-z*(W/2)+(b0*2<<8),fade=y*8/hor; u8 *d=buf+y*W; for (i32 x=0;x<W;x++,u+=z) { i32 a=HGT[((v+(JV[(y&1)*2+(x&1)]>>1))&(LN-1))*LN+((u+JU[(y&1)*2+(x&1)]*1024>>12)&(LN-1))]-36; d[x]=a>0?dark(CLOUD,fade+(a>90?0:a>50?1:a>20?3:5)):k; } }
	i32 pan=(b0*W/160)>>3; for (i32 x=0;x<W;x++) { i32 q=x*(320/W)+pan,m=hor-((sn(q*260)*(H/14)+sn(q*730)*(H/22)+sn(q*1900)*(H/60))>>12)-H/8,lit=sn((q+3)*730)>sn(q*730); u8 *d=buf+(m<0?0:m)*W+x; for (i32 y=m;y<hor;y++,d+=W) *d=lit?HILL1:HILL0; }
	for (i32 y=hor;y<H;y++) { i32 z=RK/(y-hor+1),wz=(z+pos)>>6,far=z>>5,cx; i32 b=bend((pos+z)>>5)-b0-(b1*far>>4); if (z>32000) b=0; cx=W/2+(b*(y-hor+1)*(W/160)>>9)*1-(cam*(y-hor+1)*2/H); roadx[y]=cx; i32 hw=(y-hor+1)*(W*7/8)/(H-hor)+1,kw=hw/9+1,fog=(H-y)*FOGR/(H-hor); u8 *d=buf+y*W;
		i32 g=dark(wz&8?GRAS1:GRAS0,fog),kb=dark(wz&4?KERB1:KERB0,fog),r0=wz&8?ROAD1:ROAD0; u32 tu=0; i32 du=(256<<8)/(hw+1);
		i32 cv=((z+pos)>>7&(LN-1))*LN; for (i32 x=0;x<W;x++) { i32 e=x-cx,j=(y&1)*2+(x&1),u=(x-cx)*du,sh=HGT[cv+((u+JU[j]*512>>13)&(LN-1))]-60,fine=FINE(u>>5,(z+pos)>>1)-(sh>0?sh>40?2:1:0); if (e<0) e=-e; if (e>hw+kw) d[x]=dark(g,(TEX[((wz*3+(JV[j]>>1))&(TN-1))*TN+((u+JU[j]*64>>8)&(TN-1))]>>7&1)-fine); else if (e>hw) d[x]=kb; else if (e<hw/40+1&&(wz&8)) d[x]=LINE; else { tu=(u+JU[j]*32>>7)&(TN-1); d[x]=dark(r0,(TEX[((z+pos+JV[j]*2)>>3&(TN-1))*TN+tu]&3)+fog-fine); } } }
	for (i32 i=0;i<52;i++) { i32 q=(i*420+(1<<20)-pos%420)%(52*420)+300,w=(pos+q)/420; i32 y=hor-1+RK/q; if (y>=H) y=H-1; i32 h=RK/q; for (i32 s=-1;s<2;s+=2) { i32 id=(w*7+s*3)%5==0?LAMP:TREE; put(q,roadx[y]+s*h*(W*7/8)/(H-hor)*(14+(w*13+s)%5)/10,hor+RK/q,h*(id==LAMP?LAMPH:TREEH)/64,id,0,0,q>5000?FOGR/3:0); } }
	for (i32 i=0;i<nt;i++) { Th *t=T+i; t->y+=t->v-88; if (t->y<330) { t->y+=52*560; t->k=(t->k+1)%4; } i32 off=t->x+(sn(step*t->v*4+t->a)*24>>12),q=t->y,y=hor-1+RK/q; mark(q+off); if (y>=H) y=H-1; i32 h=RK/q; put(q,roadx[y]+off*h*(W*7/8)/(H-hor)/200,hor+RK/q,h*CARH/64+1,CAR,t->k*3,0,q>6000?FOGR/4:0); }
	draw(0); }
/* ---- CROWD: a turning floor full of figures */
static void crowd_start(void) { nt=CROWDN; for (i32 i=0;i<nt;i++) { T[i].x=rnd(3000)-1500; T[i].y=rnd(3000)-1500; T[i].a=rnd(65536); T[i].v=5+rnd(6); T[i].k=i%5; T[i].hot=0; T[i].t=rnd(200); } }
static void crowd(void) {
	i32 a=step*70,c=cs(a),s=sn(a),cx=-(s*1500>>12),cy=-(c*1500>>12),hor=H/3-(sn(step*160)*(H/16)>>12),ch=260+(sn(step*260)*110>>12);
	for (i32 y=0;y<hor;y++) { i32 k=SKY0+y*SKYN/hor; u8 *d=buf+y*W; for (i32 x=0;x<W;x++) d[x]=k; }
	lights(cx+(s*900>>12),cy+(c*900>>12)); i32 wh=H/9; for (i32 x=0;x<W;x++) { i32 u=((a>>5)+x*2*(320/W))&(TN-1); u8 *d=buf+(hor-wh)*W+x; for (i32 y=0;y<wh+2;y++,d+=W) *d=dark(TEX[(y*TN/wh&(TN-1))*TN+u],1+FOGR/8); }
	for (i32 y=hor+1;y<H;y++) { i32 z=ch*FOC/(y-hor)/2*2; i32 fog=(z>5200?5200:z)*FOGR/5200; u8 *d=buf+y*W; if (z>12000) z=12000; i32 q=z*2/FOC*256/2,dx=(c*q>>12)*(1),dy=-(s*q>>12)*(1),px=(cx+(s*z>>12))*256-dx*(W/2),py=(cy+(c*z>>12))*256-dy*(W/2);
		for (i32 x=0;x<W;x++,px+=dx,py+=dy) { i32 j=(y&1)*2+(x&1); d[x]=dark(FLR[((py+JV[j]*64>>FSH)&(FN-1))*FN+((px+JU[j]*64>>FSH)&(FN-1))],fog-FINE(px>>6,py>>6)-light(px>>8,py>>8)); } }
	for (i32 i=0;i<nt;i++) { Th *t=T+i; i32 dead=t->hot; if (t->hot) { t->hot--; if (!t->hot) { t->x=rnd(3000)-1500; t->y=rnd(2)?1700:-1700; } } else { t->x+=cs(t->a)*t->v>>12; t->y+=sn(t->a)*t->v>>12; if (t->x>1700||t->x<-1700||t->y>1700||t->y<-1700) { t->a+=32768+rnd(8000); t->x=t->x*31/32; t->y=t->y*31/32; } if (--t->t<0) { t->t=60+rnd(200); shot(t->x,t->y,60,cs(t->a)*28>>12,sn(t->a)*28>>12,60); }
			Th *o=T+(i+step)%nt; i32 ex=o->x-t->x,ey=o->y-t->y; if (o!=t&&ex<70&&ex>-70&&ey<70&&ey>-70) t->a+=9000; }
		mark(t->x*3+t->y); i32 rx=t->x-cx,ry=t->y-cy,z=(rx*s+ry*c)>>12,x=(rx*c-ry*s)>>12; if (z<220) continue; i32 id=dead?FALL:t->k==4?BEAST+(step/8+i)%BEASTN:WALK+(step/6+i)%WALKN; put(z,W/2+x*(FOC)/z,hor+ch*FOC/z,(dead?FALLH:t->k==4?BEASTH:WALKH)*FOC/z,id,t->k==4?0:t->k*(t->k==3?1:4),((t->a-a)&32767)<16384,z>2600?FOGR/4:0); }
	for (i32 i=0;i<NS;i++) if (S[i].t>0) { S[i].t--; S[i].x+=S[i].vx; S[i].y+=S[i].vy; mark(S[i].x+S[i].y); i32 rx=S[i].x-cx,ry=S[i].y-cy,z=(rx*s+ry*c)>>12,x=(rx*c-ry*s)>>12; if (S[i].t<54) for (i32 j=0;j<nt;j++) if (!T[j].hot) { i32 ex=T[j].x-S[i].x,ey=T[j].y-S[i].y; if (ex<50&&ex>-50&&ey<50&&ey>-50) { T[j].hot=45; if (z>220) put(z-9,W/2+x*FOC/z,hor+ch*FOC/z,150*FOC/z,BLAST+1,0,0,0); S[i].t=0; break; } }
		if (z>220&&S[i].t>0) put(z,W/2+x*FOC/z,hor+(ch-60)*FOC/z,40*FOC/z+1,SHOT,0,0,0); }
	draw(0); }
/* ---- BATTLE: a maze */
static i32 wall(i32 x,i32 y) { x>>=8; y>>=8; return x<0||y<0||x>=MN||y>=MN?1:MAZE[y][x]; }
static void battle_start(void) { nt=BOTN; for (i32 i=0;i<nt;i++) { T[i].x=BOTS[i][0]*256+128; T[i].y=BOTS[i][1]*256+128; T[i].a=rnd(65536); T[i].k=i&3; T[i].t=rnd(90)+20; T[i].hot=0; } }
static i32 yaw; static s16 wt[W],wb[W];
static void battle(void) {
	i32 sp=step*(WAYN-2)*256/STEPS,i=sp>>8,f=sp&255,cx=(WAY[i][0]*(256-f)+WAY[i+1][0]*f)+128,cy=(WAY[i][1]*(256-f)+WAY[i+1][1]*f)+128,g=sp+230,gi=g>>8; if (gi>WAYN-2) gi=WAYN-2; g&=255;
	i32 tx=(WAY[gi][0]*(256-g)+WAY[gi+1][0]*g)+128-cx,ty=(WAY[gi][1]*(256-g)+WAY[gi+1][1]*g)+128-cy; /* turn towards the way in front */
	i32 cr=(cs(yaw)*ty-sn(yaw)*tx)>>8,dt=cs(yaw)*tx+sn(yaw)*ty; if (step==0) { yaw=ty>0?16384:0; cr=0; } yaw+=dt<0?(cr>0?700:-700):cr>120?620:cr<-120?-620:cr*4;
	lights(cx,cy); i32 c=cs(yaw),s=sn(yaw),hor=H/2+(sn(step*700)*(H/80)>>12);
	for (i32 x=0;x<W;x++) { i32 k=(2*x-W)*4096/W,rx=c-(s*k>>12),ry=s+(c*k>>12); /* step from one line of squares to the next */
		i32 mx=cx>>8,my=cy>>8,ax=rx<0?-rx:rx,ay=ry<0?-ry:ry; if (ax<8) ax=8; if (ay<8) ay=8; i32 ddx=(4096<<8)/ax,ddy=(4096<<8)/ay,sx=rx<0?-1:1,sy=ry<0?-1:1,ex=(rx<0?cx&255:256-(cx&255))*ddx>>8,ey=(ry<0?cy&255:256-(cy&255))*ddy>>8,sd=0,w=0;
		for (i32 n=0;n<40;n++) { if (ex<ey) { ex+=ddx; mx+=sx; sd=0; } else { ey+=ddy; my+=sy; sd=1; } if ((w=MAZE[my][mx])) break; }
		i32 z=sd?ey-ddy:ex-ddx; if (z<16) z=16; ybuf[x]=z; i32 h=H*256/z,y0=hor-h/2,u=sd?cx+(rx*z>>12):cy+(ry*z>>12); u&=255; const u8 *t=TEX+(w-1)*TQ; i32 dv=(TN<<16)/h,v=0,ya=y0,yb=y0+h,fog=z>1800?FOGN:z*FOGN/1800; fog+=(sd?FOGN/8:0)-light(cx+(rx*z>>12),cy+(ry*z>>12)); if (ya<0) { v=-ya*dv; ya=0; } if (yb>H) yb=H; wt[x]=ya; wb[x]=yb; u8 *d=buf+ya*W+x;
		if ((mx*7+my*5)%4==0&&((step/6+mx)%7)<2) fog/=3; for (i32 y=ya;y<yb;y++,d+=W,v+=dv) { i32 j=(y&1)*2+(x&1); *d=dark(t[((v+JV[j]*16384)>>16&(TN-1))*TN+((u*TN+JU[j]*64>>8)&(TN-1))],fog-FINE(u,v>>14)); } }
	for (i32 y=0;y<H;y++) { i32 e=y<hor?hor-y:y-hor; if (e<4) e=4; i32 z=(H/2)*256/e,fog=z>1500?FOGN:z*FOGN/1500; u8 *d=buf+y*W; if (z>4000) z=4000; const u8 *tex=y<hor?TEX+TQ*2:FLR; i32 fm=y<hor?TN-1:FN-1,fw=y<hor?TN:FN,sh=y<hor?10:FN==128?9:10; i32 px=(cx<<8)+((c*z)>>4)+((s*z)>>4),py=(cy<<8)+((s*z)>>4)-((c*z)>>4),dx=-((s*z)>>3)/W,dy=((c*z)>>3)/W; 
		for (i32 x=0;x<W;x++,px+=dx,py+=dy) { if (y>=wt[x]&&y<wb[x]) continue; i32 j=(y&1)*2+(x&1); d[x]=dark(tex[((py+(JV[j]<<sh>>2)>>sh)&fm)*fw+((px+(JU[j]<<sh>>2)>>sh)&fm)],fog-FINE(px>>8,py>>8)-light(px>>8,py>>8)); } }
	for (i32 i=0;i<nt;i++) { Th *t=T+i; if (t->hot) { t->hot--; } else { t->a+=300; } i32 X=t->x+(cs(t->a)*50>>12),Y=t->y+(sn(t->a)*50>>12); mark(X*5+Y); i32 rx=X-cx,ry=Y-cy,z=(rx*c+ry*s)>>12,x=(ry*c-rx*s)>>12; if (!t->hot&&rx<1500&&rx>-1500&&ry<1500&&ry>-1500&&--t->t<0) { t->t=50+rnd(90); i32 m=(rx<0?-rx:rx)+(ry<0?-ry:ry)+1; shot(X,Y,0,-rx*26/m,-ry*26/m,70); }
		if (z<60) continue; i32 fog=z>1800?FOGN/2:z*(FOGN/2)/1800; put(z,W/2+x*(W/2)/z,hor+(H/2)*256/z,(t->hot?FALLH2:ROBH)*(H/2)*2/z,t->hot?(t->hot>36?BLAST+(45-t->hot)/3:FALL):i&3?ROBOT+(step/10+i)%ROBN:WALK+(step/8+i)%WALKN,0,0,fog); }
	if (step%18==0) shot(cx,cy,1,c*44>>12,s*44>>12,60);
	for (i32 i=0;i<NS;i++) if (S[i].t>0) { S[i].t--; S[i].x+=S[i].vx; S[i].y+=S[i].vy; mark(S[i].x+S[i].y); i32 rx=S[i].x-cx,ry=S[i].y-cy,z=(rx*c+ry*s)>>12,x=(ry*c-rx*s)>>12; i32 hit=wall(S[i].x,S[i].y); if (S[i].z) for (i32 j=0;j<nt;j++) if (!T[j].hot) { i32 ex=T[j].x-S[i].x,ey=T[j].y-S[i].y; if (ex<70&&ex>-70&&ey<70&&ey>-70) { T[j].hot=45; hit=1; } } if (hit) S[i].t=0; if (z>50) put(hit?z-8:z,W/2+x*(W/2)/z,hor+(hit?60:20)*(H/2)*2/z,(hit?110:34)*(H/2)*2/z,hit?BLAST+1:SHOT,0,0,0); }
	draw(1); spr(GUN,W*5/8+(sn(step*700)*(W/80)>>12),H+H/60+(step%18<5?H/40:0),GUNH*H/240,0,0,0,0); }
/* ---- tune: a bass, a run of notes and a drum */
static void tune(void) { i32 q=step+scene*STEPS; if (q%7) return; i32 n=q/7,b=n/16%8,r=BASS[(b+scene)&7];
#ifdef W4
	if (n%2==0) tone((r-12+(n%8==6?12:0))|0,6,40,2|64); tone(r+12+ARP[(n+b)%8],3|(4<<8),16,0|8|64); if (n%4==0) tone(n%8?600:120|(40<<16),2|(5<<8),n%8?14:30,3); if (n%16==0||n%16==6||n%16==10) tone(r+24+ARP[(n*3+b)%8],10|(10<<8),22,1|4|64);
#else
	if (n%2==0) playNote(0,r-12+(n%8==6?12:0)); playNote(1,r+12+ARP[(n+b)%8]); if (n%16==0||n%16==6||n%16==10) playNote(2,r+24+ARP[(n*3+b)%8]); if (n%4==0) playNote(3,n%8?70:36);
#endif
}
static void (*const go[6])(void)={0,flight,race,crowd,battle,0}; static void (*const start[6])(void)={0,flight_start,race_start,crowd_start,battle_start,0};
static const char *const NAME[]={"","SCENE 1 OF 4: FLIGHT","SCENE 2 OF 4: RACE","SCENE 3 OF 4: CROWD","SCENE 4 OF 4: BATTLE"};
static void back(void) { for (i32 y=0;y<H;y++) for (i32 x=0;x<W;x++) buf[y*W+x]=dark(TEX[TQ*2+(y&(TN-1))*TN+(x&(TN-1))],DIM); }
static void show(void) {
#ifdef W4
	u8 *f=(u8*)0xa0; const u8 *s=buf; for (i32 y=0;y<H;y++) for (i32 x=0;x<W;x+=4) { i32 b=0; for (i32 k=0;k<4;k++) { i32 v=(s[k]+BAY[(y&3)*4+k])>>4; b|=(v>3?3:v)<<(k*2); } *f++=b; s+=4; }
	u32 *p=(u32*)4; for (i32 k=0;k<4;k++) p[k]=PALS[scene][k];
#endif
}
static void setup(void) {
#ifdef W4
	*(u8*)0x1f=3; /* the picture stays, no buttons drawn over it */
#else
	u32 *p=(u32*)0x13000; for (i32 k=0;k<256;k++) p[k]=PAL32[k];
#endif
}
#ifdef W4
EXP("update")
#else
EXP("upd")
#endif
void upd(void) {
	if (scene==0) { if (step==0) { setup(); ha=2166136261u; seed=4711; back(); mid(TITLE,H/16,YEL,2); mid("ENGINE BENCHMARK",H/16+20,YEL,W>200?2:1); mid("FOUR SCENES OF",H*9/32,WHITE,1); mid("ABOUT 10 SECONDS",H*9/32+12,WHITE,1); mid("IT PLAYS BY ITSELF",H*9/32+24,WHITE,1);
			mid("TAKE THE TIME FROM THE",H*17/32,YEL,1); mid("FIRST SCENE (FLIGHT)",H*17/32+12,YEL,1); mid("TO THE RESULT PAGE",H*17/32+24,YEL,1); mid("VERSION 2",H*17/32+38,WHITE,1); spr(WALK,W/8,H-4,H/5,0,0,0,0); spr(BEAST,W*3/8,H-4,H/7,0,0,0,0); spr(CAR,W*5/8,H-4,H/7,0,0,0,0); spr(ROBOT,W*7/8,H-4,H/5,0,0,0,0); show(); }
		if (++step>=240) { scene=1; step=0; } return; }
	if (scene<5) { if (step==0) { nd=0; for (i32 i=0;i<NS;i++) S[i].t=0; start[scene]();
		} go[scene](); for (i32 i=step%37;i<W*H;i+=997) mark(buf[i]); if (step<150) { i32 n=len(NAME[scene])*6; fill((W-n)/2-4,3,(W+n)/2+4,14,BLACK); mid(NAME[scene],5,WHITE,1); } tune(); show(); if (++step>=STEPS) { scene++; step=0; } return; }
	if (step==0) { step=1; char t[40]; back();
#ifndef W4
		for (i32 k=0;k<4;k++) playNote(k,0); /* let go of the last notes */
#endif
	 mid(TITLE,H/16,YEL,2); mid("RESULT",H/16+20,YEL,W>200?2:1); i32 y=W>200?84:45;
		mid("FULL SPEED IS",y,WHITE,1); mid("42.0 SECONDS",y+12,WHITE,1); mid("SPEED IN PER CENT =",y+30,YEL,1); mid("4200 / SECONDS",y+42,YEL,1); mid("SAME RUN CHECK",y+62,WHITE,1); for (i32 k=0;k<8;k++) t[k]="0123456789ABCDEF"[ha>>(28-k*4)&15]; t[8]=0; mid(t,y+74,WHITE,1); mid(ha==CHECK?"AS IT SHOULD BE":"NOT AS IT SHOULD BE",y+86,YEL,1); show(); }
}
