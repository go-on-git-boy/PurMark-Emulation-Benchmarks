/* Apple II Benchmark: four scenes that always play the same, for the Apple II with 48 KB and one disc drive. Once loaded it uses the hardware only, no ROM.
   The computer has no clock and no picture signal that all its models share, so every scene is a fixed number of steps, each as fast as the processor can do it: 10.5 seconds a scene at 1.02 MHz. */
#ifndef PART
#define PART -1
#endif
#define VERSION 2
#include "plat.h"   /* the steps of each scene, what is left over, and the right check number */
/* how much there is of everything */
#define NSHIP 6
#define NCAR 6
#define NALL 18 /* cars and trees */
#define NLANE 8
#define NMEN 48
#define NBOT 16
#define NACT 26 /* robots and shots */
static const unsigned int STEPS[4]={S_FLIGHT,S_RACE,S_CROWD,S_BATTLE}; static const unsigned char REST[4]={R_FLIGHT,R_RACE,R_CROWD,R_BATTLE}; /* hundredths of a second that are left over */
static const unsigned char RATE[4]={(S_FLIGHT*20+10)/21,(S_RACE*20+10)/21,(S_CROWD*20+10)/21,(S_BATTLE*20+10)/21}; /* tenths of pictures a second at that speed */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
extern u8 x0,y0,x1,y1,page,wide,high,pitch,vc,stripe; extern u16 cx,px,pz,yaw; extern s16 curve; extern const u8 *src;
#pragma zpsym("x0")
#pragma zpsym("y0")
#pragma zpsym("x1")
#pragma zpsym("y1")
#pragma zpsym("page")
#pragma zpsym("wide")
#pragma zpsym("high")
#pragma zpsym("pitch")
#pragma zpsym("vc")
#pragma zpsym("stripe")
#pragma zpsym("cx")
#pragma zpsym("px")
#pragma zpsym("pz")
#pragma zpsym("yaw")
#pragma zpsym("curve")
#pragma zpsym("src")
extern u8 depth[32],place[96];
s16 __fastcall__ smul(s8); u16 __fastcall__ umul(u8); void line(void); void clear(void); void road(void); void plot(void); void figure(void); void gone(void); void rays(void); void show(void); void thing(void); void __fastcall__ click(u8); void __fastcall__ pause(u8); void wipe(void); void __fastcall__ put(u8);
extern const u8 sine[],maze[],cars[],trees[],men[],robot[],shot[],tune[],colx[],adr_l[],adr_h[];
#define sn(a) ((s8)sine[(u8)(a)])
#define cs(a) ((s8)sine[(u8)((a)+64)])
static u16 rs; static u8 rnd(void) { rs=rs*13+0x3DB5; rs^=rs>>9; return (u8)rs^(rs>>8); }
#define MAX 48
static s16 ay[MAX],ax[MAX]; static s8 vy[NACT]; static u8 kind[NACT];
#pragma bss-name(push,"ZEROPAGE")
static s8 vx[MAX]; static u8 timer[MAX],hit[MAX];
#pragma bss-name(pop)
static u8 nact,scn; static u16 step;
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
#define ROW(y) ((u8*)((u16)(u8)(adr_h[y]^page)<<8|adr_l[y]))
static void say(u8 x,u8 y,const char* t) { x0=x; y0=y; while (*t) put(*t++); }
/* name of the scene and how far it is, in the lines below the picture */
static void hud(void) { u8 i,l; u8* d; say(1,176,NAME[scn]); for (l=176;l<184;++l) { d=ROW(l); for (i=12;i<39;++i) d[i]=l==176||l==183?0x7F:0; d[12]|=1; d[38]|=0x40; } }
static void bar(void) { u8 i=(u16)(step+1)*25/STEPS[scn],l,k; if (i) for (l=178;l<182;++l) { u8* d=ROW(l)+12+i; for (k=i;k;--k) { *d--=0x7F; if (i-k>3) break; } } }

/* FLIGHT: over hills made of lines */
#define COLS 11
#define ROWS 8
static u8 land[8][COLS];
static u8 scl[200]; static u8 first,frac;
static void hills(u8 r) { u8 i,*p=land[r&7]; for (i=0;i<COLS;++i) p[i]=i==COLS/2?rnd()&7:rnd()&31; }
static void flight_in(void) { u8 i; u16 v;  for (i=0;i<200;++i) { v=i<8?255:4000/i; scl[i]=v>255?255:v; } for (i=0;i<8;++i) hills(i); first=0; frac=0; px=0; nact=NSHIP; for (i=0;i<NSHIP;++i) { ax[i]=38+i*36; ay[i]=24+(rnd()&31); vx[i]=(rnd()&1)?2:-2; vy[i]=1; timer[i]=rnd(); hit[i]=0; }
	}
static void flight(void) { u8 i,k; s16 d; frac+=4; if (frac>23) { frac-=24; ++first; hills(first+7); } px=sn(step*2)>>2; for (i=0;i<NSHIP;++i) { timer[i]+=5; ax[i]+=vx[i]; ay[i]+=vy[i]; if (ax[i]<30||ax[i]>226) vx[i]=-vx[i]; if (ay[i]<20||ay[i]>60) vy[i]=-vy[i]; k=i==NSHIP-1?0:i+1; d=ax[i]-ax[k]; if (d<24&&d>-24) { d=ay[i]-ay[k]; if (d<16&&d>-16&&!hit[i]) { hit[i]=20; vx[i]=-vx[i]; } } if (hit[i]) --hit[i]; } }
static const s8 SX[7]={-20,20,0,0,-8,8,0}, SY[7]={2,2,-12,5,-3,-3,-3}; static const u8 SL[18]={0,4,4,2,2,5,5,1,0,3,3,1,4,3,3,5,2,3};
static u8 lx[COLS],ly[COLS],qx[7],qy[7];
static void flight_out(void) { u8 r,i,s,z,ox,oy,a; s16 x,y,dd; const u8* p; clear();
	for (r=ROWS;r;) { --r; z=r*24+32-frac; s=scl[z]; p=land[first+r&7]; dd=s*20; x=0x800-dd*(COLS/2); cx=s>>1; x-=smul((s8)px);
		for (i=0;i<COLS;++i,x+=dd) { a=x<0?0:x>4095?255:(u8)(x>>4); cx=s; y=48+((u8)(umul(44-p[i])>>6)); if (y>163) y=163;
			x1=a; y1=y; if (i&&!(a==ox&&(a==0||a==255))) { x0=ox; y0=oy; line(); } if (r<ROWS-1&&!(a==lx[i]&&(a==0||a==255))) { x0=lx[i]; y0=ly[i]; x1=a; y1=y; line(); } ox=a; oy=y; lx[i]=a; ly[i]=y; } }
	for (r=0;r<NSHIP;++r) { a=sn(timer[r])>>3; if (hit[r]) a=hit[r]*13; vc=cs(a); s=sn(a); for (i=0;i<7;++i) { cx=(u8)SX[i]; x=smul(vc); y=smul(s); cx=(u8)SY[i]; x-=smul(s); y+=smul(vc); qx[i]=ax[r]+(s8)(x>>7); qy[i]=ay[r]+(s8)(y>>7); }
		for (i=0;i<18;) { a=SL[i++]; x0=qx[a]; y0=qy[a]; a=SL[i++]; x1=qx[a]; y1=qy[a]; line(); } }
	bar(); show(); }

/* RACE */
static const u8 CW[5]={8,5,3,2,1}, CH[5]={34,22,13,8,4}, TW[5]={6,4,3,2,1}, TH[5]={44,30,20,12,6}; static const u16 CO[5]={0,544,764,842,874}, TO[5]={0,528,768,888,936};
static u8 ord[NALL]; static s16 dz[NACT],dl[NACT]; static u8 od[NACT];
static void race_in(void) { u8 i,l,c,h; u8* d; static u8 top[40]; for (i=0;i<40;++i) top[i]=48-(sn(i*11)>>3)-(sn(i*29+40)>>4); for (c=0;c<2;++c) { for (l=0;l<66;++l) { d=ROW(l); for (i=0;i<40;++i) { h=top[i]; if (l<h) h=i&1?0xAA:0xD5; else if (l==h) h=0x7F; else h=i&1?0x2A:0x55; d[i]=h; } } page^=0x60; }
	nact=NALL; for (i=0;i<NALL;++i) { ord[i]=i; if (i<NCAR) { kind[i]=0; ax[i]=(s16)(i%3-1)*9; ay[i]=60+i*45; vx[i]=0; vy[i]=2+i%3; } else { kind[i]=1; ax[i]=i&1?20:-20; ay[i]=50+(i-NCAR)*25; vy[i]=6; } hit[i]=0; timer[i]=rnd(); } stripe=0; }
static void race(void) { u8 i,k; s16 d; stripe+=5; curve=(s16)sn(step*6)*5; for (i=0;i<NALL;++i) { ay[i]-=vy[i]; if (ay[i]<36) ay[i]+=300; if (i<NCAR) { for (k=0;k<NCAR;++k) if (k!=i) { d=ay[k]-ay[i]; if (d<30&&d>-30) { d=ax[k]-ax[i]; if (d<7&&d>-7) { if (!hit[i]) hit[i]=12; vx[i]=d>0?-1:1; } } } if (hit[i]) --hit[i]; else if (!(++timer[i]&15)) { vx[i]=(rnd()&1)?1:-1; vy[i]=1+(rnd()&3); } ax[i]+=vx[i]; if (ax[i]>9) { ax[i]=9; vx[i]=-1; } if (ax[i]<-9) { ax[i]=-9; vx[i]=1; } } } }
static void race_out(void) { u8 i,j,k,s,y,w,h; s16 x; road(); for (i=1;i<NALL;++i) { k=ord[i]; for (j=i;j&&ay[ord[j-1]]<ay[k];--j) ord[j]=ord[j-1]; ord[j]=k; }
	for (i=0;i<NALL;++i) { k=ord[i]; y=3584/ay[k]-4; if (y>95) y=95; if (y<4) continue; s=y>66?0:y>46?1:y>30?2:y>18?3:4; if (kind[k]) { w=TW[s]; h=TH[s]; src=trees+TO[s]; } else { w=CW[s]; h=CH[s]; src=cars+CO[s]; }
		cx=y+5; x=place[y]+(smul((s8)ax[k]*6)>>7)+35; if (x<0||x>209) continue; x=(s16)colx[x]-10-(w>>1); pitch=w<<1; if (x<0) { s=-x; if (s>=w) continue; src+=s<<1; w-=s; x=0; } else if (x+w>40) { if (x>39) continue; w=40-x; } x0=x; y0=72+y-h; wide=w; high=h; plot(); }
	bar(); show(); }

/* CROWD: figures that run in six lanes */
static u8 was[2][NMEN];
static void crowd_in(void) { u8 i,l; for (i=0;i<2;++i) { for (l=0;l<6;++l) { u8 j; u8* d=ROW(l*27+22); for (j=1;j<39;++j) d[j]=l&1?(j&1?0xAA:0xD5):(j&1?0xD5:0xAA); } page^=0x60; } nact=NMEN; for (i=0;i<NMEN;++i) { ax[i]=(i&7)*30+(rnd()&15); ay[i]=i>>3; vx[i]=(rnd()&1)?3:-3; if (!(rnd()&3)) vx[i]*=2; timer[i]=rnd(); hit[i]=0; was[0][i]=was[1][i]=ax[i]; } }
static void crowd(void) { u8 i,k,b,e,a; s8 v; for (b=0;b<NMEN;b=e) { e=b+NLANE; for (i=b;i<e;++i) { a=(u8)ax[i]+vx[i]; if (a>240) a=vx[i]<0?240:0; ax[i]=a; if (hit[i]) { --hit[i]; continue; } ++timer[i]; v=vx[i]; for (k=b;k<e;++k) if (k!=i&&(u8)((u8)ax[k]-a+10)<20) { vx[i]=-v; hit[i]=16; break; } } } }
static u8 rest7(u8 x) { x+=12; while (x>=70) x-=70; while (x>=7) x-=7; return x; }
static const u16 POSE[4]={0,336,672,1008}; static const u16 SHIFT[7]={0,48,96,144,192,240,288};
static void crowd_out(void) { u8 i; u8* w=was[page?1:0]; for (i=0;i<NMEN;++i) { x0=w[i]; y0=(u8)ay[i]*27+5; gone(); } for (i=0;i<NMEN;++i) { w[i]=x0=(u8)ax[i]; y0=(u8)ay[i]*27+5; src=men+POSE[vx[i]<0?3-(timer[i]&3):timer[i]&3]+SHIFT[rest7(x0)]; figure(); } bar(); show(); }

/* BATTLE: through a maze, a ray for every strip */
#define wall(x,y) maze[(u8)((y)<<4|(x))]
static u8 turn;
static void battle_in(void) { u8 k,x,y; ax[NACT]=ay[NACT]=0x180; yaw=256; turn=0; nact=NACT; for (k=0;k<nact;++k) { hit[k]=0; timer[k]=0; vx[k]=vy[k]=0; kind[k]=k>=NBOT; if (k<NBOT) { do { x=rnd()&15; y=rnd()&15; } while (wall(x,y)||x+y<5); ax[k]=x<<8|128; ay[k]=y<<8|128; timer[k]=rnd()&3; } }
	}
/* one step on in direction d; 1 when a wall is in the way */
static u8 go(u8 i,u8 d,u8 v) { s16 a=(d&1)?ay[i]:ax[i],b; b=v+(v>>1)+60; if (d&2) b=-b; b+=a; if ((d&1)?wall(ax[i]>>8,b>>8):wall(b>>8,ay[i]>>8)) return 1; if (d&2) a-=v; else a+=v; if (d&1) ay[i]=a; else ax[i]=a; return 0; }
static const u8 SIDE[4]={16,255,240,1}; /* the field to the right */
static void battle(void) { u8 i,k; s16 d; if (turn) { --turn; yaw=yaw+32&1023; } else { k=yaw>>8; if (go(NACT,k,120)) turn=maze[(u8)(((u16)ay[NACT]>>8<<4|(u8)((u16)ax[NACT]>>8))+SIDE[k])]?24:8; }
	px=ax[NACT]; pz=ay[NACT]; for (i=0;i<nact;++i) { if (i<NBOT) { if (go(i,timer[i],30)) timer[i]=rnd()&3; if (hit[i]) { hit[i]--; continue; } d=ax[i]-px; if (d<900&&d>-900) { d=ay[i]-pz; if (d>900||d<-900) d=1000; } if (d>900||d<-900) { if (!(step+i&15)) { ax[i]=px; ay[i]=pz; for (k=4;k;--k) go(i,yaw>>8,250); } continue; } hit[i]=15; for (k=NBOT;k<nact;++k) if (!timer[k]) { timer[k]=12; ax[k]=ax[i]; ay[k]=ay[i]; d=px-ax[i]; vx[k]=d>>4; d=pz-ay[i]; vy[k]=d>>4; break; } }
		else if (timer[i]) { --timer[i]; ax[i]+=(s16)vx[i]*2; ay[i]+=(s16)vy[i]*2; if (wall(ax[i]>>8,ay[i]>>8)) timer[i]=0; } } }
static void battle_out(void) { u8 i,j,c0,w,h,f,o,m; s16 x,y,z,l; s8 c=cs(yaw>>2),e=sn(yaw>>2); rays(); m=0;
	for (i=0;i<nact;++i) { if (i>=NBOT&&!timer[i]) continue; x=ax[i]-(s16)px>>4; y=ay[i]-(s16)pz>>4; if (x>120||x<-120||y>120||y<-120) continue; cx=(u8)c; z=smul(x); l=smul(y); cx=(u8)e; z+=smul(y); l-=smul(x); z>>=7; if (z<6) continue; dz[i]=z; dl[i]=l>>5; for (j=m;j&&dz[od[j-1]]<z;--j) od[j]=od[j-1]; od[j]=i; ++m; }
	for (j=0;j<m;++j) { i=od[j]; z=dz[i]; l=16+(dl[i]*39>>2)/z; if (l<-8||l>40) continue; f=z<9?80:700/z; if (i<NBOT) { h=f+(f>>1); w=h<24?1:h<60?2:4; o=80+f-h; } else { h=f>>1; w=h<14?1:2; o=80-(h>>1); }
		for (c0=0;c0<w;++c0) { x=l-(w>>1)+c0; if (x<0||x>31||depth[x]>f) continue; x0=x; y0=o; high=h; wide=h; src=(i<NBOT?robot:shot)+((u8)(w-1+c0)<<4); thing(); } }
	bar(); show(); }

/* ---- pages with letters */
static void number(u8 x,u8 y,u16 v,u8 point) { char b[8]; u8 k=0,i=7; b[7]=0; do { b[--i]='0'+(u8)(v%10); v/=10; if (++k==point) b[--i]='.'; } while (v||k<=point); say(x-7+i,y,b+i); } /* ends at x */
static void hex(u8 x,u8 y,u16 v) { u8 i=4,k; x0=x; y0=y; while (i--) { k=v>>12; put(k<10?'0'+k:'A'+k-10); v<<=4; } }
static u16 ch,ck;
static void scene(u8 k) { u8 i; scn=k; rs=k*7919+1; step=0; page=0x60; show(); wipe(); hud(); page=0x60; hud(); page=0; pause(REST[k]); if (k==0) flight_in(); else if (k==1) race_in(); else if (k==2) crowd_in(); else battle_in();
	for (;step<STEPS[k];++step) { if (k==0) { flight(); flight_out(); } else if (k==1) { race(); race_out(); } else if (k==2) { crowd(); crowd_out(); } else { battle(); battle_out(); } vc=tune[step&31]; click(k==0?60:30); }
	for (i=0;i<nact;++i) { ch=(ch<<1|ch>>15)^(u16)ax[i]; ck=(ck<<1|ck>>15)+ay[i]+ch; ch+=((u16)(u8)vx[i]<<8)+timer[i]; ck^=ch<<3; } ck+=rs; }
static void begin(void) { wipe(); page=0; show(); page=0; }
static void title(void) { ch=ck=0; begin(); say(10,24,"APPLE II BENCHMARK"); say(5,60,"FOUR SCENES, 10 SECONDS EACH."); say(1,74,"IT PLAYS BY ITSELF, NOTHING TO PRESS."); say(2,100,"TAKE THE TIME WITH A WATCH FROM THE"); say(2,112,"FIRST SCENE TO THE RESULT PAGE."); say(2,176,"VERSION"); put(' '); put('0'+VERSION); }
static void result(void) { u8 i; begin(); say(6,12,"APPLE II BENCHMARK: RESULTS"); say(2,36,"SCENE      PICTURES     APPLE FPS"); for (i=0;i<4;++i) { say(2,50+i*12,NAME[i]); number(21,50+i*12,STEPS[i],0); number(35,50+i*12,RATE[i],1); }
	say(2,108,"SCORE = 42000 / SECONDS WITH A WATCH"); say(2,120,"FROM THE FIRST SCENE TO THIS PAGE."); say(2,132,"42 SECONDS ARE FULL SPEED: 1000."); say(2,152,"SAME RUN CHECK"); hex(18,152,ch); hex(22,152,ck); say(2,164,ch==(u16)(EXPECT>>16)&&ck==(u16)EXPECT?"AS IT SHOULD BE":"NOT AS IT SHOULD BE"); say(2,180,"VERSION"); put(' '); put('0'+VERSION); }
void main(void) { u8 k; if (PART>=0) while (1) scene(PART); title(); pause(200); pause(200); for (k=0;k<4;++k) scene(k); result(); while (1); }
