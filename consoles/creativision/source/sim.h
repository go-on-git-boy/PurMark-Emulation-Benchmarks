/* sim.h: what moves in the four scenes, the same steps on every run, and the run itself. The console's own part draws it.
   Needs: NFLY NCAR NTREE NFIG NROB, STEPS[] TICKS[] SECOND[], poll() that counts pictures in "tick", scene_in(k), scene_out(k), title(), result() */
#ifndef PART
#define PART -1
#endif
#ifndef HZ
#define HZ 60
#endif
#define SLOT (HZ*10+HZ/2)
#define SETUP (HZ/2)
#define sn(a) ((s8)sine[(u8)(a)])
#define cs(a) ((s8)sine[(u8)((u8)(a)+64)])
extern CONST u8 sine[256], maze[256];
ZP u16 step; static ZP u16 rs, ch, ck, pos, px, pz, begin; static ZP u8 nact, scn, yaw, turn; static ZP s16 bend;
#ifdef CRV
static s8 vx[MAXN], vy[MAXN]; static u8 timer[MAXN], hit[MAXN];
#else
extern s8 vx[MAXN], vy[MAXN]; extern u8 timer[MAXN], hit[MAXN]; void crowdstep(void);
#endif
#ifdef CRV
static s16 ax[MAXN], ay[MAXN];
#else
extern s16 ax[MAXN], ay[MAXN];
#endif
static u16 fps[4]; static u8 low[4];
static u8 rnd(void) { rs=(u16)(rs*13u+0x3DB5u); rs^=rs>>9; return (u8)((u8)rs^(u8)(rs>>8)); }
#define absd(a) ((a)<0?-(a):(a))

/* FLIGHT: ships that bounce off the edges and off each other, over land that comes nearer */
static void flight_start(void) { u8 i; nact=NFLY; pos=0; for (i=0;i<NFLY;++i) { ax[i]=16+(s16)(rnd()%(FW-32)); ay[i]=FT+4+(s16)(rnd()%(FH-8)); vx[i]=(rnd()&1)?2:-2; vy[i]=(rnd()&1)?1:-1; if (rnd()&1) vx[i]+=vx[i]>>1; timer[i]=rnd(); hit[i]=0; } }
static void flight_step(void) { u8 i,k; s16 d,x,y; pos+=FSPEED;
	for (i=0;i<NFLY;++i) { x=ax[i]+vx[i]; y=ay[i]; if (x<4) { x=4; vx[i]=-vx[i]; } else if (x>FW-20) { x=FW-20; vx[i]=-vx[i]; } if (++timer[i]&1) { y+=vy[i]; if (y<FT) { y=FT; vy[i]=-vy[i]; } else if (y>FT+FH) { y=FT+FH; vy[i]=-vy[i]; } } ax[i]=x; ay[i]=y; }
	POLL; i=(u8)step%NFLY; x=ax[i]; y=ay[i]; if (hit[i]) hit[i]-=1; for (k=0;k<NFLY;++k) if (k!=i) { d=ax[k]-x; if (d<14&&d>-14) { d=ay[k]-y; if (d<10&&d>-10) { hit[i]=3; hit[k]=3; vx[i]=-vx[i]; vy[k]=-vy[k]; } } } }

#define near rb /* the lowest byte is enough */
/* RACE: cars in lanes and trees beside the road. ay: how far, ax: how far from the middle */
static void race_start(void) { u8 i; nact=NCAR+NTREE; pos=0; bend=0; for (i=0;i<nact;++i) { hit[i]=0; timer[i]=rnd(); if (i<NCAR) { ay[i]=20+(s16)i*(FAR/NCAR); ax[i]=((s16)(i%3)-1)*40; vx[i]=0; vy[i]=1+(i&3); } else { ay[i]=(s16)(i-NCAR)*(FAR/NTREE)+10; ax[i]=(i&1)?100:-100; vx[i]=0; vy[i]=5; } } }
static void race_step(void) { u8 i,k,v; s16 d; pos+=RSPEED; bend=sn((u8)(step*(HZ/20)/(STEPS[1]/200+1)))>>1; bend+=sn((u8)(pos>>4))>>2;
	for (i=0;i<nact;++i) { d=ay[i]-vy[i]*RMUL; if (d<4) { d+=FAR-8; if (i<NCAR) vy[i]=1+(rnd()&3); } ay[i]=d; }
	POLL; for (i=0;i<NCAR;++i) near[i]=(u8)ay[i];
	for (i=0;i<NCAR;++i) { if (hit[i]) hit[i]-=1; else if (!(++timer[i]&15)) vx[i]=(rnd()&1)?2:-2; ax[i]+=vx[i]; if (ax[i]>52) { ax[i]=52; vx[i]=0; } else if (ax[i]<-52) { ax[i]=-52; vx[i]=0; }
		v=near[i]+11; for (k=i+1;k<NCAR;++k) { if ((u8)(v-near[k])>22) continue; d=ay[i]-ay[k]; if (d<12&&d>-12) { d=ax[i]-ax[k]; if (d<24&&d>-24&&!hit[i]) { hit[i]=10; if (d<0) { vx[i]=-3; vx[k]=3; } else { vx[i]=3; vx[k]=-3; } } } } } }

/* CROWD: figures on floors that run, jump and push. ay: floor, vy: height of the jump */
CONST u8 JUMP[16]={0,4,8,11,13,15,16,16,16,16,15,13,11,8,4,0};
#define PER (NFIG/FLOORS)
static void crowd_start(void) { u8 i; nact=NFIG; for (i=0;i<NFIG;++i) { ay[i]=i/PER; ax[i]=(s16)(i%PER)*(CW/PER)+(rnd()&7); vx[i]=(rnd()&1)?1:-1; if (rnd()&1) vx[i]*=2; timer[i]=rnd(); vy[i]=0; hit[i]=0; } }
#ifdef CRV
static void crowd_step(void) { u8 i,k,b,e,w,x; s8 v; for (b=0;b<NFIG;b=e) { e=b+PER; POLL; for (i=b;i<e;++i) near[i]=(u8)ax[i]; for (i=b;i<e;++i) { v=vx[i]; x=near[i]+(u8)v; near[i]=x; ax[i]=x; ++timer[i]; if (hit[i]) { hit[i]-=1; vy[i]=JUMP[hit[i]]; continue; } if ((timer[i]&63)==7) { hit[i]=15; continue; }
			if ((timer[i]^(u8)step)&1) continue; w=x-10; for (k=b;k<e;++k) if ((u8)(near[k]-w)<21&&k!=i&&!hit[k]) { { vx[i]=near[k]<x?absd(v):-absd(v); hit[k]=15; break; } } } } }
#else
static void crowd_step(void) { u8 i; for (i=0;i<NFIG;++i) near[i]=(u8)ax[i]; crowdstep(); for (i=0;i<NFIG;++i) ax[i]=near[i]; }
#endif

/* BATTLE: a walk through a maze of 16 by 16 fields; 256 is one field */
#define wall(x,y) maze[(u8)((u8)((y)>>4)&0xF0|(u8)((x)>>8))]
static u8 go(u8 i,u8 d,s16 v) { s16 x=ax[i],y=ay[i],b=v+70; switch (d&3) { case 0: if (wall(x+b,y)) return 1; ax[i]=x+v; break; case 1: if (wall(x,y+b)) return 1; ay[i]=y+v; break; case 2: if (wall(x-b,y)) return 1; ax[i]=x-v; break; default: if (wall(x,y-b)) return 1; ay[i]=y-v; } return 0; }
static void battle_start(void) { u8 i,x,y; nact=NROB+1; yaw=0; turn=0; for (i=0;i<=NROB;++i) { do { x=rnd()&15; y=rnd()&15; } while (maze[(u8)(y<<4|x)]); if (i==NROB) x=y=1; ax[i]=((s16)x<<8)+128; ay[i]=((s16)y<<8)+128; vx[i]=rnd()&3; vy[i]=0; timer[i]=rnd(); hit[i]=0; } px=ax[NROB]; pz=ay[NROB]; }
static void battle_step(void) { u8 i,d; s16 e; if (turn) { --turn; yaw+=BTURN; } else { d=yaw>>6; if (go(NROB,d,BWALK)) turn=wall(d==0?px:d==1?px-256:d==2?px:px+256, d==0?pz+256:d==1?pz:d==2?pz-256:pz)?128/BTURN:64/BTURN; } px=ax[NROB]; pz=ay[NROB];
	POLL; for (i=0;i<NROB;++i) { if (hit[i]) hit[i]-=1; else if (go(i,vx[i],BWALK/3)) vx[i]=rnd()&3; e=ax[i]-(s16)px; if (e<500&&e>-500) { e=ay[i]-(s16)pz; if (e<500&&e>-500&&!hit[i]) { hit[i]=12; timer[i]+=1; } }
		else if (!(((u8)step+i*8)&63)) { ax[i]=px; ay[i]=pz; d=yaw>>6; for (e=0;e<4;++e) if (go(i,d,180)) break; vx[i]=rnd()&3; } } }

static void sum(u8 i) { ch=(u16)(ch<<1|ch>>15)^(u16)ax[i]; ck=(u16)(ck<<1|ck>>15)+(u16)ay[i]+ch; ch+=(u16)((u16)(u8)vx[i]<<8)+timer[i]; ck^=(u16)(hit[i]<<4); }
static u16 now(void) { POLL; return tick; }
#ifdef TIME
static u16 busy[4]; /* pictures of 60 a second that were free while waiting, counted in loops */
#endif
static void scene(u8 k) { u16 start,from,last,t,f; u8 worst=255,i=0; start=now(); scn=k; rs=(u16)k*7919u+1; step=0; if (k==0) flight_start(); else if (k==1) race_start(); else if (k==2) crowd_start(); else battle_start(); scene_in(k);
	while ((u16)(now()-start)<SETUP); from=last=begin=now();
	for (;PART>=0||step<STEPS[k];++step) { if (k==0) flight_step(); else if (k==1) race_step(); else if (k==2) crowd_step(); else battle_step(); scene_out(k); sum((u8)step%nact);
#ifdef TIME
		busy[k]+=(u16)(now()-last);
#endif
		while ((u16)(now()-last)<TICKS[k]); last=now(); if (++i==SECOND[k]) { t=last-from; f=(HZ*(u16)SECOND[k]+(t>>1))/(t?t:1); if (f<worst) worst=(u8)f; from=last; i=0; } }
	t=now()-begin; from=STEPS[k]*HZ; f=from/t; fps[k]=f*10+(from-f*t)*10/t; low[k]=worst; for (i=0;i<nact;++i) sum(i); ck+=rs;
	while ((u16)(now()-start)<SLOT); }
static void run(void) { u8 k; u16 t; ch=ck=0;
	if (PART>=0) scene(PART);
	title(); t=now(); while ((u16)(now()-t)<HZ*4); for (k=0;k<4;++k) scene(k); result(); while (1) { POLL; } }
