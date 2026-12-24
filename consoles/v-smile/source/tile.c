/* The benchmark's four scenes for consoles that show squares ("tiles") and things in front ("sprites"). The same game on every one of them;
   what the console itself has to do is in its own file (see plat.h). It plays by itself, the same way every time. */
#include "plat.h"
static u16 pic; static u8 p1; /* the picture, its low byte */
static u16 rs;
static u8 rnd(void) { u16 r=rs; r^=r<<7; r^=r>>9; r^=r<<8; rs=r; return (u8)(r>>4); }
#define sn(a) (sine[(u8)(a)])
#define cs(a) (sine[(u8)((a)+64)])
#ifndef mul8
#define mul8(a,b) ((u16)((u16)(u8)(a)*(u8)(b)))
#endif
#ifndef mulh
static u16 mulh(u16 a,u8 b) { u16 r=mul8((u8)a,b)>>8; if (a>>8) r+=mul8((u8)(a>>8),b); return r; }
#endif
static s16 smul(s16 a,u8 b) { return a<0?-(s16)mulh((u16)-a,b):(s16)mulh((u16)a,b); } /* a*b/256 */
#ifndef muls
static s16 muls(s8 a,s8 b) { u16 r=mul8((u8)(a<0?-a:a),(u8)(b<0?-b:b)); return (a^b)<0?-(s16)r:(s16)r; }
#endif
#ifndef FAR /* where a console has little room at one place: a part of the program that lies elsewhere */
#define FAR
#define FAR_ON
#endif
/* ---- who moves */
#ifndef xx
static u8 xx[MAX],yy[MAX];
#endif
static u8 kind[MAX],tim[MAX],hit[MAX]; static s8 vx[MAX],vy[MAX]; static u8 nact;
#ifndef bx
static s16 bx[MAX];
#endif
#ifndef by
static s16 by[MAX];
#endif
static u16 pos; static s16 bend; static u16 px,pz,yaw; static u8 turn; static u16 seen;
static const u8 TICKS_[4]={T_FLIGHT,T_RACE,T_CROWD,T_BATTLE};
#ifndef HZ
#define HZ 60
#define SECS "42.2"
#endif
#define SLOT (HZ*21/2)
#define SETUP (HZ*7/15)
#define PICS(n) (HZ*10/TICKS_[n])

/* FLIGHT: land in perspective, others in the air, flakes */
static void flight_in(void) { u8 i; nact=N_FLIGHT+N_FLAKES; for (i=0;i<nact;i++) { xx[i]=rnd(); yy[i]=8+rnd()%(LAND-8); vx[i]=(s8)rnd()>>6; if (!vx[i]) vx[i]=1; vy[i]=(rnd()&1)?1:-1; kind[i]=rnd()&3; tim[i]=rnd(); hit[i]=0; } for (;i<MAX;i++) xx[i]=0; }
/* what follows is in small parts: a simple compiler keeps the variables of a short function in the processor */
#ifndef INL
#define INL
#endif
static INL void meet(u8 i,u8 k) { s8 v; if ((u8)(xx[i]-xx[k]+14)<28&&(u8)(yy[i]-yy[k]+12)<24) { v=vx[i]; vx[i]=vx[k]; vx[k]=v; hit[i]=16; if (!(rnd()&3)) bang=6; } }
static INL void flyer(u8 i) { u8 q=tim[i]+=2,a=xx[i]+vx[i],y=yy[i]; if (q&8) { if (q&128) a++; else a--; } xx[i]=a; if (!(q&6)) y+=vy[i]; if (y<10) vy[i]=1; if (y>LAND+4) vy[i]=-1; yy[i]=y; }
static INL void show_flyer(u8 i,u8 left) { u8 a=xx[i],y=yy[i],o; if (a>=W&&a<240) return; o=y<LAND/3?0:y<(LAND*2)/3?1:2; o+=kind[i]&2?UFO:FOE; obj(o,a>239?(s16)a-256:(s16)a,y,left); }
static INL void flyers(void) { u8 i,k,left; for (i=0;i<N_FLIGHT;i++) { left=vx[i]<0; flyer(i); if (hit[i]) --hit[i]; else { k=i+1; if (k==N_FLIGHT) k=0; meet(i,k); } if (!(hit[i]&2)) show_flyer(i,left); } }
static INL void flakes(void) { u8 i,a,y; for (i=N_FLIGHT;i<nact;i++) { a=xx[i]-1-(i&3); y=yy[i]+1+(i&1); if (y>=H-20) { y=0; a=rnd(); } xx[i]=a; yy[i]=y; if (a<W-8) obj(FLAKE,a,y,0); } }
static INL void fields(void) { u16 w=pos>>2; s16 c=(s16)(w&63)-32; u16 q=(u16)(c<0?-c:c),st=q*(u16)LAND_ST; u8 l,m=(u8)(p1<<PH_FLIGHT)+((w&64)?32:0); const u8* d=deep; q=q*(u16)LAND_A0; if (c<0) { st=-st; q=-q; } if (LS>1) st*=LS; for (l=0;l<LH;l+=LS) { LINE(q>>8,(u8)(*d+m)&32); d+=LS; q+=st; } }
static void flight(void) { u8 k; s8 h=sn(p1); pos+=h>>3; k=(u8)(((s8)cs(p1)>>5)+4)>>1; if (k>4) k=4;
	if (!(hit[0]&2)) obj(SHIP+k,W/2-16+(h>>2),LAND+LH/2-16+((s8)sn((u8)(p1<<1))>>4),0);
	flyers(); flakes(); FILL(0,LAND,(pic>>2)+(pos>>3)); fields(); }

/* RACE: a road that bends, every line new */
static u8 ord[MAX]; 
#ifndef rx_
static u8 rx_[LH];
#endif

static void race_in(void) { u8 i; nact=N_CARS+N_TREES; for (i=0;i<nact;i++) { ord[i]=i; if (i<N_CARS) { kind[i]=0; xx[i]=(rnd()&127)-64; yy[i]=(u8)(i*(250/N_CARS)); } else { kind[i]=1; xx[i]=(i&1)?100+(rnd()&15):156-(rnd()&15); yy[i]=(u8)((i-N_CARS)*(256/N_TREES)); } vx[i]=0; tim[i]=rnd(); hit[i]=0; } }
static u8 key_[MAX]; static u8 now_;
static INL void one_car(u8 i,u8 k) { s8 x=xx[i],e; u8 d; if (i!=k) { d=yy[k]-yy[i]+6; if (d<12) { e=(s8)xx[k]-x; if (e>-26&&e<26) { if (e>0) x-=3; else x+=3; if (!hit[i]) { hit[i]=30; bang=4; } } } } if (x>70) x=70; if (x<-70) x=-70; xx[i]=x; }
static INL void cars(void) { u8 i,d,k=p1%N_CARS; for (i=0;i<N_CARS;i++) { d=tim[i]+3+(i&3); if (d&64) { d&=63; yy[i]++; } tim[i]=d; one_car(i,k); if (hit[i]) hit[i]--; } }
static INL void road(void) { u16 q2=(W/2)<<8; s16 st=0,b=bend>>1; u8 l;
#ifdef BENDS
	bs=bend<-60?0:bend>60?2:1; b=((s16)bs-1)*64;
#endif
	if (LS>1) { b<<=1; for (l=LH;l;) { u8 v=(u8)(q2>>8); l-=2; rx_[l]=v; rx_[(u8)(l+1)]=v; q2+=st>>3; st+=b; } } else for (l=LH;l;) { rx_[--l]=(u8)(q2>>8); q2+=st>>4; st+=b; } }
static INL void road_lines(void) { u8 l,a=(u8)(pos<<1); const u8* dp=deep; const u8* r=rx_; for (l=0;l<LH;l+=LS) { LINE(*r-(W/2),(u8)(*dp+a)&32); dp+=LS; r+=LS; } }
/* the nearest first */
static INL void sort(void) { u8 i,j,k,d; for (i=0;i<nact;i++) key_[i]=yy[i]-now_; for (i=1;i<nact;i++) { k=ord[i]; d=key_[k]; j=i; do { u8 o=ord[(u8)(j-1)]; if (key_[o]<=d) break; ord[j]=o; } while (--j); ord[j]=k; } }
static INL s16 across(s8 x,u8 w,u8 s) { s16 q=(s16)(mul8((u8)(x<0?-x:x),w)>>s); return x<0?-q:q; }
static INL void roadside(u8 k,u8 d) { u8 l=zline[d],j=zsize[d],z=SIZEPX[j]; s16 q; if (hit[k]&2) return; q=kind[k]?across((s8)xx[k],zwide[d],6):across((s8)xx[k],zwide[d],7); q+=rx_[l]; q-=z>>1; if (q<-24||q>=W) return; obj((kind[k]?TREE:CAR)+j,q,(s16)(LAND+l)-z,0); }
static void race(void) { u8 i,k,d; pos+=3; bend=(s16)sn(pos>>4)+((s16)sn(pos>>3)>>1); cars(); road(); FILL(0,LAND,(pos>>5)+(bend>>5)); road_lines(); obj(CAR,W/2-16+((s8)sn(p1*3)>>4),H-8-33,0); now_=(u8)(pos>>1); sort(); for (i=0;i<nact;i++) { k=ord[i]; d=key_[k]; if (d<NEAR||d>FAR_) continue; roadside(k,d); } }

/* CROWD: figures on floors, parts of the picture that move at different speeds, water in waves */
static void crowd_in(void) { u8 i; nact=N_CROWD; for (i=0;i<nact;i++) { xx[i]=rnd(); yy[i]=16+(rnd()&31); vx[i]=(s8)rnd()>>6; if (!vx[i]) vx[i]=2; vy[i]=0; kind[i]=floors[i&3]; tim[i]=rnd(); hit[i]=0; } }
static INL void jump(u8 i) { u8 y; s8 v=vy[i]; xx[i]+=vx[i]; y=yy[i]+(v>>1); if (y>200) y=0; if (!(p1&1)) v++; if (v>=0&&y>=kind[i]) { y=kind[i]; v=-(s8)(5+(rnd()&7)); if (y<20) v=0; } vy[i]=v; yy[i]=y; tim[i]++; }
static INL void push(u8 i,u8 b) { s8 t; if ((u8)(xx[b]-xx[i]+9)<18&&(u8)(yy[b]-yy[i]+9)<18&&!hit[b]) { t=vx[i]; vx[i]=vx[b]; vx[b]=t; hit[i]=hit[b]=15; if (!(rnd()&3)) bang=3; } }
static INL void show_figure(u8 k) { u8 a=xx[k],p; if (a>=W&&a<240) return; p=hit[k]>9?1:tim[k]>>2&3; obj(CRIT+p,a>239?(s16)a-256:(s16)a,(s16)yy[k]-15,vx[k]<0); }
static INL void figures(void) { u8 i,b,k=1+(p1&3); for (i=0;i<nact;i++) { jump(i); if (hit[i]) hit[i]--; else { b=i+k; if (b>=nact) b-=nact; push(i,b); } } k=first_; if (k>=nact) k=0; first_=k+5; for (i=nact;i;i--) { if (k>=nact) k=0; show_figure(k); k++; } }
static INL void crystals(void) { u8 i,a,t=p1; for (i=0;i<N_CRYS;i++) { a=(u8)(pos+i*37); if (a<W-8) obj(CRYS+((u8)t>>2&3),a,14+((s8)sn((u8)(p1*2+i*20))>>4),0); t+=3; } }
static INL void water(void) { u8 a=(u8)(pic<<2),l; for (l=BAND3;l<H-8;l+=LS) { LINE(-(s16)pic+((s8)sn(a)>>4),0); a+=11*LS; } }
static void crowd(void) { pos++; figures(); crystals(); FILL(0,BAND1,-(s16)(pic>>2)); FILL(BAND1,BAND2,-(s16)(pic>>1)); FILL(BAND2,BAND3,-(s16)pic); water(); }

/* BATTLE: through a maze, one ray for each column */
#define wall(x,y) maze[(u8)((u8)((y)<<4)|(u8)(x))]
#ifndef HHSS
static u8 hh[NC],ss[NC];
#endif
#ifndef zb
static u8 zb[NC]; /* height, kind times 16, distance */
#endif
#ifdef WALLS
WALLS
#endif
static FAR void battle_in(void) { u8 k,x,y; px=0x180; pz=0x180; yaw=0; turn=0; seen=0; nact=N_ROBOTS+N_SPARKS; for (k=0;k<nact;k++) { hit[k]=0; tim[k]=0; vx[k]=vy[k]=0; bx[k]=by[k]=0; kind[k]=0; if (k<N_ROBOTS) { do { x=1+rnd()%14; y=1+rnd()%14; } while (wall(x,y)||x+y<5); bx[k]=(u16)x<<8|128; by[k]=(u16)y<<8|128; tim[k]=rnd()&0xC0; } } }
static FAR u8 go(s16* x,s16* y,u8 a,u8 s) { s16 dx=(s16)cs(a)>>s,dy=(s16)sn(a)>>s; u16 n; u8 t=0; n=*x+dx+(dx>2?70:dx<-2?-70:0); if (wall(n>>8,(u16)*y>>8)) t=1; else *x+=dx; n=*y+dy+(dy>2?70:dy<-2?-70:0); if (wall((u16)*x>>8,n>>8)) t=1; else *y+=dy; return t; }
static FAR void battle(void) { u8 i,k,a=(u8)(yaw>>1); s16 d;
	if (turn) { turn--; yaw=(yaw+16)&511; } else if (go((s16*)&px,(s16*)&pz,a,1)) { yaw=(yaw+16)&0x180; a=(u8)(yaw>>1); turn=wall((u16)(px-(s16)sn(a)*3)>>8,(u16)(pz+(s16)cs(a)*3)>>8)?24:8; if (wall((u16)(px+(s16)sn(a)*3)>>8,(u16)(pz-(s16)cs(a)*3)>>8)&&turn==24) turn=16; }
	for (i=0;i<nact;i++) { if (i<N_ROBOTS) { if (go(&bx[i],&by[i],tim[i],3)) tim[i]=rnd()&0xC0; if (hit[i]) { hit[i]--; continue; } d=bx[i]-(s16)px; if (d>700||d<-700) continue; d=by[i]-(s16)pz; if (d>700||d<-700) continue; hit[i]=16; bang=8; for (k=N_ROBOTS;k<nact;k++) if (!tim[k]) { bx[k]=bx[i]; by[k]=by[i]; vx[k]=(s8)rnd()>>2; vy[k]=(s8)rnd()>>2; tim[k]=8+(rnd()&7); kind[k]=rnd()&31; if (rnd()<30) break; } } else if (tim[i]) { tim[i]--; bx[i]+=vx[i]; by[i]+=vy[i]; } } }
#ifndef LOCAL
#define LOCAL
#endif
static FAR void cast(void) { LOCAL u8 i,a,qd,m; u8 n,cell,s; LOCAL s8 ix,iz; LOCAL u16 q,dx,dz; u16 sx,sz,d;
	for (i=0;i<NC;i++) { q=(yaw+fan[i])&511; qd=(u8)(q>>7); a=(u8)q&127; if (qd&1) a=128-a; dx=delta[a]; dz=delta[128-a]; cell=(u8)(pz>>8)<<4|(u8)(px>>8);
		if (qd==0||qd==3) { ix=1; m=(u8)-(u8)px; sx=m?mulh(dx,m):dx; } else { ix=-1; sx=mulh(dx,(u8)px); }
		if (qd<2) { iz=16; m=(u8)-(u8)pz; sz=m?mulh(dz,m):dz; } else { iz=-16; sz=mulh(dz,(u8)pz); }
		for (n=0;;n++) { if (sx<sz) { cell+=ix; d=sx; if ((s=maze[cell])!=0) { s=(s-1)<<1; break; } sx+=dx; } else { cell+=iz; d=sz; if ((s=maze[cell])!=0) { s=(s<<1)-1; break; } sz+=dz; } if (n==30) { s=1; break; } }
#ifdef TEXU
		m=(u8)(q>>1); if (s&1) { n=(u8)px; ix=cs(m); } else { n=(u8)pz; ix=sn(m); } m=(u8)mulh(d,ix<0?-ix:ix)<<1; tu[i]=ix<0?n-m:n+m; /* where on the wall */
#endif
		d=mulh(d,flat[i]);
#ifdef FINE
		FINE
#endif
		d>>=4; if (d>255) d=255; zb[i]=(u8)d; ss[i]=s<<4; hh[i]=high[(u8)d]; seen=(seen<<1|seen>>15)+hh[i]+s; } }
#define MID ((H/8-1)/2)
#ifndef draw_walls
static u8 rowb[NC];
static void draw_walls(void) { u8 r,k,i,h,t,up; for (r=0;r<H/8-1;r++) { if (r<MID) { up=1; k=MID-1-r; } else { up=0; k=r-MID; } t=k<<3;
		for (i=0;i<NC;i++) { h=hh[i]; if (h<=t) rowb[i]=up?SKY_T:FLOOR_T+((k+1)>>2); else { h-=t; rowb[i]=ss[i]+WALL_T+(h>=8?(u8)(r&1):up?h+1:h+8); } } wall_row(r,rowb); } }
#endif
#ifndef HORIZ
#define HORIZ (MID*8)
#define ZB(x) ((x)>>3)
#endif
static FAR void battle_things(void) { u8 i,j,n=0,s,f; s16 x,y,z,l; s8 c=cs(yaw>>1),e=sn(yaw>>1); 
#ifndef dl
	static s16 dl[MAX];
#endif
#ifndef dz_
	static u8 dz_[MAX];
#endif

	for (i=0;i<nact;i++) { if (i>=N_ROBOTS&&!tim[i]) continue; x=(bx[i]-(s16)px)>>4; y=(by[i]-(s16)pz)>>4; if (x>250||x<-250||y>250||y<-250) continue; x>>=1; y>>=1; z=(muls((s8)x,c)+muls((s8)y,e))>>6; if (z<8) continue; l=(muls((s8)y,c)-muls((s8)x,e))>>1; if (l<0?-l>z*22:l>z*22) continue; if (z>250) continue; dz_[i]=(u8)z; dl[i]=l; for (j=n;j&&dz_[ord[j-1]]>(u8)z;j--) ord[j]=ord[j-1]; ord[j]=i; n++; }
	for (j=0;j<n;j++) { i=ord[j]; z=dz_[i]; x=W/2+smul(dl[i],side_[(u8)z>>1]); if (x<2||x>=W-2) continue; if (zb[(u8)ZB(x)]<(u8)z) continue; f=high[(u8)z]; if (i<N_ROBOTS) { s=rsize[(u8)z]; if (hit[i]&2) continue; obj(ROBOT+s,x-(SIZEPX[s]>>1),HORIZ+f-SIZEPX[s],0); } else obj(SPARK,x-4,HORIZ-(s16)kind[i]+(tim[i]),0); } }

/* ---- pages with letters: a line is 12 points high, every second one stands half in one row and half in the next */
#define TX0 ((W/8-20)/2)
#ifndef TY0
#define TY0 ((H/8-18)/2)
#endif
#ifndef OWNTEXT
static void row_of(u8 x,u8 y,const char* t,u8 first) { while (*t) put(x++,y,(u8)(*t++-32)+first); }
static FAR void text(u8 x,u8 y,const char* t) { u8 q=y*3+1,k=q>>1; x+=TX0; k+=TY0; if (q&1) { row_of(x,k,t,64); row_of(x,k+1,t,128); } else row_of(x,k,t,0); }
#endif
static char nb[10];
static FAR void number(u8 x,u8 y,u16 v,u8 point) { /* ends at x */ u8 n=7,k=0; nb[7]=0; do { nb[--n]='0'+(char)(v%10); v/=10; if (++k==point) nb[--n]='.'; } while (v||k<=point); text(x-(7-n),y,nb+n); }
static FAR void hex(u8 x,u8 y,u16 h,u16 l) { u8 i=8,d; u16 v=l; nb[8]=0; while (i) { d=(u8)v&15; nb[--i]=d<10?'0'+d:'A'+d-10; v>>=4; if (i==4) v=h; } text(x,y,nb); }
#ifndef OWNTEXT
static void big(u8 x,u8 y,const u8* s) { x+=TX0; y+=TY0; for (;*s;s++,x+=2) { u8 t; if (*s==255) continue; t=LARGE_T+((*s-1)<<2); put(x,y,t); put(x+1,y,t+1); put(x,y+1,t+2); put(x+1,y+1,t+3); } }
#endif
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static u16 ck1,ck2; static u16 fps[4]; static u8 low[4];
static void mix(u16 v) { ck1=(ck1<<5|ck1>>11)^v; ck2=(ck2<<3)+ck2+ck1+(v>>3); ck1+=ck2>>7; }
static void scene(u8 n) { u16 start=now(),t=0,from=0,f,all=PICS(n); u16 j=0; u8 i=0,worst=HZ,per=HZ/TICKS_[n]; song=0; rs=n*7919+1; first_=0; pos=px=pz=seen=0;
	scene_load(n); every=TICKS_[n]; if (n==0) flight_in(); else if (n==1) race_in(); else if (n==2) crowd_in(); else battle_in(); status(n); song=n>1?2:1; while ((u16)(now()-start)<SETUP);
	if (PART>=0) start=now()-SETUP;
	for (pic=0;pic<all;pic++) { p1=(u8)(pic*(n==1?1:(TICKS_[n]>1?2:1))); obj_begin(); if (n==0) flight(); else if (n==1) race(); else if (n==2) crowd(); else { battle(); cast(); draw_walls(); battle_things(); }
		for (j+=40;j>=all;j-=all) bar(); present();
		if (!pic) scene_on(); else if (pic==1) from=t=shown(); else if (++i==per) { i=0; f=shown()-from; from+=f; f=f>HZ?HZ*HZ/f:HZ; if (f<worst) worst=(u8)f; } }
	t=shown()-t; f=(u16)((all-2)*TICKS_[n]); if (t<=f+1) fps[n]=per*10; else { f*=per; fps[n]=f/t*10+f%t*10/t; } worst=(u16)worst*per/HZ; low[n]=worst>per?per:worst;
	for (i=0;i<nact;i++) { mix(n<3?(u16)xx[i]<<8|yy[i]:(u16)bx[i]^(u16)by[i]<<3); mix((u16)(u8)vx[i]<<8|tim[i]); } mix(px); mix(pz); mix(pos); mix(seen); mix(rs);
	song=0; while ((u16)(now()-start)<SLOT); }
static void wait_for(u16 n) { u16 s=now(); while ((u16)(now()-s)<n); }
#ifdef OWNPAGES /* a very small picture has pages of its own */
static void title(void); static void result(void);
OWNPAGES
#elif defined SMALLPAGE /* a low picture: ten lines, the numbers of full speed in one */
static FAR void title(void) { page(); large(0,SYSNAME); large(18,"BENCHMARK"); text(0,4,"FOUR SCENES, EACH"); text(0,5,"10 SECONDS. IT PLAYS"); text(0,6,"BY ITSELF. TAKE THE"); text(0,7,"TIME FROM THE FIRST"); text(0,8,"SCENE TO THE RESULTS"); text(0,9,"VERSION"); number(9,9,VERSION,0); page_show(); wait_for(PART<0?HZ*4:4); }
static FAR void result(void) { u8 i; page(); text(0,0,SYSNAME); number(20,0,VERSION,0); text(18,0,"V"); text(0,1,"SCENE    FPS  LOWEST"); for (i=0;i<4;i++) { text(0,2+i,NAME[i]); number(13,2+i,fps[i],1); number(19,2+i,low[i],0); } text(0,6,SECS " SECONDS = 100 %"); text(0,7,"FULL"); for (i=0;i<4;i++) number(8+i*4,7,HZ/TICKS_[i],0);
	text(0,8,"CHECK"); hex(7,8,ck1,ck2); text(0,9,ck1==(u16)(EXPECT>>16)&&ck2==(u16)EXPECT?"AS IT SHOULD BE":"NOT AS IN THIS ONE!"); page_show(); for (;;) wait_for(HZ); }
#else
static FAR void title(void) { page(); BIG_TITLE text(0,5,"FOUR SCENES, EACH"); text(0,6,"10 SECONDS. IT PLAYS"); text(0,7,"BY ITSELF. TAKE THE"); text(0,8,"TIME FROM THE FIRST"); text(0,9,"SCENE TO THE RESULTS"); text(0,10,"VERSION"); number(9,10,VERSION,0); page_show(); wait_for(PART<0?HZ*4:4); }
static FAR void result(void) { u8 i; page(); text(0,0,SYSNAME); number(20,0,VERSION,0); text(18,0,"V"); text(0,1,"SCENE    FPS  LOWEST"); for (i=0;i<4;i++) { text(0,2+i,NAME[i]); number(13,2+i,fps[i],1); number(19,2+i,low[i],0); } text(0,6,SECS " SECONDS = 100 %"); text(0,7,"FULL SPEED SHOWS"); for (i=0;i<4;i++) number(2+i*4,8,HZ/TICKS_[i],0);
	text(0,9,"CHECK"); hex(7,9,ck1,ck2); text(0,10,ck1==(u16)(EXPECT>>16)&&ck2==(u16)EXPECT?"AS IT SHOULD BE":"NOT AS IN THIS ONE!"); page_show(); for (;;) wait_for(HZ); }
#endif
void game(void) { u8 k; ck1=0x1234; ck2=0x5678; FAR_ON; if (PART>=0) { title(); for (;;) scene(PART); } title(); for (k=0;k<4;k++) scene(k); FAR_ON; result(); }
