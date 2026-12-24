/* Atari 800 Benchmark and Atari 5200 Benchmark: four scenes that always play the same. The same program for both, only the addresses of the chips differ */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define CONST const
#define MORE __attribute__((section(".more"))) /* 0E40 to 0FFF, behind the letters */
#define SPARE __attribute__((section(".spare"))) /* 0800 to 097F, before the figures of the video chip */
#define ZP __attribute__((section(".zp.bss")))
#include "names.h"
#define P(a) (*(volatile u8*)(a))
#define FW 160
#define FT 2
#define FH 46
#define FSPEED 2
#define FAR 256
#define RSPEED 4
#define RMUL 1
#define CW 148
#define BTURN 8
#define BWALK 60
#define NFLY 24
#define NCAR 12
#define NTREE 12
#define FLOORS 6
#define NFIG 48
#define NROB 16
#define MAXN 48
#define ZPSMALL
extern ZP volatile u8 ticks[2]; 
#define POLL
static u16 readt(void) { u8 a,b; do { b=ticks[1]; a=ticks[0]; } while (b!=ticks[1]); return (u16)b<<8|a; }
#define tick readt()
static const u16 STEPS[4]={200,200,100,75}; static const u8 TICKS[4]={3,3,6,8}, SECOND[4]={20,20,10,8};
static void scene_in(u8 k); static void scene_out(u8 k); static void title(void); static void result(void);
#include "sim.h"
extern ZP u8 bx,by,bn,bw,beat,stage; extern u8 row0; extern ZP const u8* bp; extern ZP u16 dx,dy,rx,ry,base,rcx; extern ZP s16 rbend; extern ZP u8 rq,rdep,rside,ru,*dl;    
extern u8 pri, cols[16], rh[40], rc[40], rm[40], mid[44], race, ev_t[13], ev_p[12], ev_x[12], ev_c[12], ev_s[12], st_x[4], st_c[4], st_s[4];
void start_chips(void); void wait(void); void draw3(void); void draw4(void); void wipe3(void); void wipe4(void); void roadmid(void); void wipe(void); void fillv(void); void ray(void); void invert(void); void columns(void); void landlist(void); void roadlist(void); void show(u16); void quiet(void);
extern const u8 font[512], man[], manl[], manh[], ufo[], ufol[], ufoh[], ship[], hills[], landp[], roadz[44], roadw[44], landz[64], landx[64], car[], tree[], robot[], ph[128];
#define PMG 0x0800
#define FONT 0x0C00
#define HUD 0x0E10
#define DL ((u8*)0x0400)
#define MEM ((u8*)0x1000)
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static u8* d;
static void zero(u8* p,u16 n) { while (n>=256) { base=(u16)p; bn=0; wipe(); p+=256; n-=256; } if (n) { base=(u16)p; bn=(u8)n; wipe(); } }
static void strip(u8* p,u8 n,u8 v) { base=(u16)p; bn=n; bw=v; fillv(); }
static __attribute__((noinline)) void put(u8* p,const char* s) { while (*s) *p++=*s++-32; }
/* the list of lines for the video chip */
static void one(u8 m) { *d++=m; } static void lms(u8 m,u16 a) { *d++=m|0x40; *d++=(u8)a; *d++=a>>8; }
static void top(void) { d=DL; one(0x70); one(0x70); one(0x30); lms(0x02,HUD); one(0x80); }
static void end(void) { *d++=0x41; *d++=(u8)(u16)DL; *d++=(u16)DL>>8; show((u16)DL); }
static void bar(void) { u8 i=(u8)(step*20/STEPS[scn]); ((u8*)HUD)[17+i]=64+1; }
static void off(void) { wait(); race=0; P(DMACTL)=0; P(NMIEN)=0x40; pri=1; stage=0; }
static void colours(const u8* c) { u8 i; for (i=0;i<12;++i) cols[i]=c[i]; }
/* players: 8 points wide, 128 double lines */
static void players(u8 size) { u8 i; zero((u8*)PMG+0x180,640); for (i=0;i<4;++i) { P(GTIA+i)=0; P(GTIA+8+i)=size; } P(PMBASE)=PMG>>8; P(GRACTL)=2; }
static u8 oy[4],oh[4];
static void player(u8 n,u8 x,u8 y,const u8* p,u8 h,u8 c) { u8* q=(u8*)(PMG+0x200+((u16)n<<7)); base=(u16)q+oy[n]; bn=oh[n]; if (bn) wipe(); oh[n]=0; if (y>112) { P(GTIA+n)=0; return; } q+=y; oy[n]=y; oh[n]=h; while (h--) q[h]=p[h]; P(GTIA+n)=x; P(GTIA+0x12+n)=c; }
static const u8 C0[12]={0x98,0x0A,0x36,0xC4, 0xC4,0xC8,0,0, 0,0,0,0}, C1[12]={0x98,0x24,0x26,0x28, 0xC4,0x06,0x0E,0xC8, 0,0,0,0}, C2[12]={0x92,0x1C,0x9C,0xC6, 0,0,0,0, 0,0,0,0};
static MORE u8 ox[2][MAXN],oyy[2][MAXN]; /* two pictures: one is shown while the other is drawn, both know what has to be wiped */
static u8 *flip;
#define SKYA 0x2448
#define SKYB 0x3100
#define FLOOR 0x1F00
static const u16 ZONE[2][6]={{0x1000,0x13C0,0x1780,0x1B40,0x2000,0x23C0},{0x3000,0x33C0,0x3780,0x3B40,0x2780,0x2B40}}; /* 24 lines each, none over a border of 4 KB */
static void scene_in(u8 k) { u8 i,j; u16 a; off(); P(HPOSM)=0; for (i=0;i<4;++i) oh[i]=0; zero((u8*)HUD,40); put((u8*)HUD+3,NAME[k]); for (i=0;i<20;++i) ((u8*)HUD)[17+i]=64; for (i=0;i<MAXN;++i) oyy[0][i]=oyy[1][i]=255; row0=1; top();
	if (k==0) { colours(C0); players(1); zero((u8*)SKYA,3200); zero((u8*)SKYB,2280); for (a=0;a<960;++a) ((u8*)SKYA)[56*40+a]=hills[a];
		invert(); for (i=0;i<3;++i) one(0x70); flip=d+1; lms(0x0E,SKYB); for (i=0;i<56;++i) one(0x0E); lms(0x0E,SKYA+57*40); for (i=0;i<17;++i) one(0x0E); lms(0x0E,SKYA+75*40); for (i=0;i<3;++i) one(0x0E); one(0x8E); dl=d; for (i=0;i<64;++i) lms(0x0E,(u16)MEM); }
	else if (k==1) { colours(C1); players(0); for (a=0;a<1024;++a) MEM[0x2C00+a]=hills[a<960?a:0]; for (i=0;i<10;++i) one(0x70); lms(0x0E,(u16)MEM+0x2C00); for (i=0;i<22;++i) one(0x0E); one(0x8E);
		for (i=0;i<44;++i) for (j=0;j<4;++j) { u8 *p=MEM+(u16)j*0xB00+(u16)i*64,g=(j&2)?0xFF:0,l=64-roadw[i]+(j&1),r=64+roadw[i]+(j&1),x; strip(p,64,g); x=l>>1; strip(p+x+1,(r>>1)-x,0x55);
			if (l&1) { p[x]=(g&0xF0)|0x0A; p[x+1]=0xA5; } else p[x]=0xAA; x=r>>1; if (r&1) { p[x]=0x5A; p[x+1]=0xA0|(g&0x0F); } else p[x]=0xAA; if ((j&2)&&i>8) p[32]=(j&1)?0x5A:0x69; }
		dl=d; for (i=0;i<88;++i) lms(0x0E,(u16)MEM); ev_t[0]=255; race=1; }
	else if (k==2) { colours(C2); players(3); zero(MEM,0x3000); flip=d+1; for (i=0;i<6;++i) { lms(0x0E,ZONE[1][i]); for (j=0;j<23;++j) one(0x0E); lms(0x0E,FLOOR); one(0x0E); one(0x0E); one(0x10); } for (j=0;j<40;++j) { u8* p=(u8*)FLOOR; p[j]=0xFF; p[40+j]=0xFB; p[80+j]=(j&1)?0xEE:0x33; } }
	else { colours(C2); players(1); cols[0]=0x20; zero(MEM,8192); for (i=0;i<4;++i) one(0x70); dl=d; for (i=0;i<72;++i) { lms(0x0F,(u16)MEM+(u16)i*40); lms(0x0F,(u16)MEM+(u16)i*40); } row0=0; }
	end(); P(NMIEN)=0x40; scene_out(k); wait(); P(DMACTL)=0x2E; P(NMIEN)=0xC0; pri=k==3?0x41:1; }
#define GTIAW(a,v) P(GTIA+(a))=v
static u8 ord[24];
static SPARE u8 far[24];
static void sort(u8 n) { u8 i,j,k,w; s16 a; if (!step) for (i=0;i<n;++i) ord[i]=i; for (i=0;i<n;++i) { a=ay[i]; far[i]=a>255?255:(u8)a; } for (i=1;i<n;++i) { k=ord[i]; w=far[k]; for (j=i;j&&far[ord[j-1]]>w;--j) ord[j]=ord[j-1]; ord[j]=k; } }
static void flight_out(void) { u8 i,x,*px=ox[row0^=1],*py=oyy[row0]; base=row0?SKYB:SKYA;
	for (i=0;i<NFLY;++i) if (py[i]!=255) { bx=px[i]; by=py[i]; wipe4(); }
	for (i=0;i<NFLY;++i) { x=(u8)ax[i]; if (x>147) x=147; bx=x; by=(u8)ay[i]; px[i]=x; py[i]=by; x&=3; if (hit[i]) x+=4; bp=ufo+(ufoh[x]<<8|ufol[x]); draw4(); }
	rq=(u8)pos; wait(); flip[0]=(u8)base; flip[1]=base>>8; landlist(); x=sn((u8)step)/3+96; player(0,x+16,60,ship,10,0x0E); player(1,x,58,ship,10,0x1C); player(2,x+34,63,ship,10,0x46); }
static const u8 CC[6]={0x46,0x84,0x1C,0x58,0x0E,0x36}, SIZEH[5]={16,12,8,6,4};
/* 12 cars and 12 trees, up to 12 of them seen: a player is used again further down once its figure is over (see "change" in fast.s) */
#define SEEN 12
static SPARE u8 oi[SEEN],oat[SEEN],oend[SEEN],opl[SEEN],osz[SEEN],oxx[SEEN];
static void race_out(void) { u8 i,j,r,n=0,w,s=43,p,t,e,top[4]; s16 x; for (p=0;p<4;++p) top[p]=250; rbend=bend<<4; rq=(u8)pos; roadmid(); sort(nact);
	for (r=0;r<nact&&n<SEEN;++r) { i=ord[r]; w=far[i]; while (s&&roadz[s]<w) --s; if (s<3||s>42) continue; x=(ax[i]*(s16)roadw[s])/32; x=124+x-((s16)mid[s]-24)*2; if (x<44||x>204) continue; w=s>32?0:s>22?1:s>14?2:s>7?3:4;
		e=s+16; t=e-SIZEH[w]; for (p=0;p<4&&e+3>top[p];++p); if (p==4) continue; top[p]=t;
		oi[n]=i; oat[n]=t; oend[n]=e; opl[n]=p; osz[n]=w; oxx[n]=(u8)x; ++n; }
	/* which one of a player comes first, and the others from above to below */
	{ static MORE u8 q[SEEN]; u8 m=0,k; for (r=0,i=n;i--;++r) { e=oat[i]; for (j=r;j&&oat[q[j-1]]>e;--j) q[j]=q[j-1]; q[j]=i; }
	wait(); roadlist(); { u8 *z=(u8*)(PMG+0x200); bn=64; for (p=0;p<4;++p) { base=(u16)z+56; wipe(); z+=128; st_x[p]=0; } }
	for (r=0;r<n;++r) { i=q[r]; k=oi[i]; w=osz[i]; p=opl[i]; { u8* d=(u8*)(PMG+0x200+58+oat[i])+((u16)p<<7); const u8* f=(k<NCAR?car:tree)+(w<<4); j=SIZEH[w]; do { --j; d[j]=f[j]; } while (j); }
		s=k<NCAR?(hit[k]?0x0E:CC[k%6]):0xC2; if (!st_x[p]) { st_x[p]=oxx[i]; st_c[p]=s; st_s[p]=w<1; GTIAW(p,oxx[i]); GTIAW(0x12+p,s); GTIAW(8+p,w<1); }
		else { t=oat[i]; if (t<17) t=17; t-=17; ev_t[m]=t; ev_p[m]=p; ev_x[m]=oxx[i]; ev_c[m]=s; ev_s[m]=w<1; ++m; dl[(u16)t*6+3]=0xCE; } } ev_t[m]=255; } }
static void crowd_out(void) { u8 i,f,x,*px=ox[row0^=1],*py=oyy[row0],*q=flip; const u16* z=ZONE[row0];
	for (i=0;i<NFIG;++i) if (py[i]!=255) { base=z[(u8)ay[i]]; bx=px[i]; by=py[i]; wipe3(); }
	for (i=0;i<NFIG;++i) { f=(u8)ay[i]; base=z[f]; x=(u8)ax[i]; bx=x; by=8-((u8)vy[i]>>1); px[i]=x; py[i]=by; x=(x&3)|(timer[i]&12); if (f&1) x+=16; bp=man+(manh[x]<<8|manl[x]); draw3(); }
	wait(); for (f=0;f<6;++f) { q[0]=(u8)z[f]; q[1]=z[f]>>8; q+=32; }
	player(0,60+((u8)step>>1),20+((u8)sn((u8)(step*4))>>4&7),tree,16,0x9A); }
static void battle_out(void) { u8 i,r,w,n; s16 c,s,x,y,z,l; c=cs(yaw); s=sn(yaw); { s16 qx,qy; qx=(c<<4)+s*16; qy=(s<<4)-c*16; s16 ds=(s*4)/5,dc=(c*4)/5;
		for (i=0;i<40;++i) { dx=(u16)(qx>>6); dy=(u16)(qy>>6); qx-=ds; qy+=dc; rx=px; ry=pz<<4; dy<<=4; ray(); r=ph[rdep]; rh[i]=r; w=14-(rdep>>3); if (w>14) w=2; if (rside&1) w-=w>>2; if (rside&2) w=(w>>1)+1; r=w?w-1:0; rm[i]=r<<4|r; if ((ru&7)==0&&rdep<40) w=r; rc[i]=w<<4|w; ck+=rdep; } }
	base=(u16)MEM+(row0?0x1000:0); columns();
	{ u8 qx[4],qy[4],qw[4],qh[4]; /* the robots are worked out first, so that all of the picture changes at once */
	n=0; for (r=0;r<NROB&&n<4;++r) { i=r; POLL; x=(ax[i]-(s16)px)>>4; if (x>120||x<-120) continue; y=(ay[i]-(s16)pz)>>4; if (y>120||y<-120) continue; z=((s16)x*c+(s16)y*s)>>7; if (z<8) continue; w=(u8)(z>>1); l=(y*c-x*s)>>7; x=80+l*80/z; if (x<6||x>150) continue; if ((ph[w]>>1)<rh[(u8)x>>2]) continue; /* "columns" leaves half of rh */ i=ph[w]; w=z<20?0:z<30?1:z<44?2:z<70?3:4; qx[n]=(u8)x+48-(w?4:8); qy[n]=68+i-SIZEH[w]; qw[n]=w; qh[n]=hit[r]; ++n; }
	wait(); { u8 h=(u8)(base>>8),*q=dl; for (i=0;i<72;++i) { w=(q[2]&0x0F)|h; q[2]=w; q[5]=w; q+=6; } } row0^=1;
	for (r=0;r<4;++r) { if (r>=n) { player(r,0,200,man,0,0); continue; } w=qw[r]; P(GTIA+8+r)=w?0:1; player(r,qx[r],qy[r],robot+((u16)w<<4),SIZEH[w],qh[r]?0x1C:0x46); } } }
static void scene_out(u8 k) { if (k==0) flight_out(); else if (k==1) race_out(); else if (k==2) crowd_out(); else battle_out(); bar(); }
/* ---- pages with letters: 40 signs, 24 rows with a gap */
static u8* line(u8 y) { return MEM+(u16)y*40; }
static __attribute__((noinline)) void text(u8 y,u8 x,const char* s) { put(line(y)+x,s); }
static void page(void) { u8 i; off(); P(GRACTL)=0; for (i=0;i<8;++i) P(GTIA+i)=0; zero(MEM,1024); d=DL; one(0x70); one(0x70); one(0x30); for (i=0;i<14;++i) { if (i) one(0x50); lms(0x82,(u16)line(i)); } }
static void ink(void) { u8 i; for (i=0;i<14;++i) cols[i]=0; }
static void shown(void) { end(); ink(); wait(); P(DMACTL)=0x22; P(NMIEN)=0x40; }
static __attribute__((noinline)) void digits(u8 y,u8 x,u16 v,u8 point) { u8 n=0; u8* q=line(y)+x; do { *--q=(u8)(v%10)+16; v/=10; if (point&&!n) { *--q=14; ++n; } ++n; } while (v||(point&&n<3)); }
static __attribute__((noinline)) void hex(u8 y,u8 x,u16 v) { u8 i,k; u8* q=line(y)+x; for (i=0;i<4;++i) { k=(u8)(v>>12); v<<=4; *q++=k<10?16+k:23+k; } }
static void title(void) { u16 i; start_chips(); for (i=0;i<512;++i) ((u8*)FONT)[i]=font[i]; for (i=0;i<16;++i) ((u8*)FONT)[512+i]=i<8?((i==2||i==5)?255:0):((i>=10&&i<14)?255:0); quiet(); page(); text(1,4,NAME1); text(2,4,"BENCHMARK"); text(4,4,"FOUR SCENES OF 10 SECONDS."); text(5,4,"IT PLAYS BY ITSELF,"); text(6,4,"NOTHING TO PRESS."); text(8,4,"TAKE THE TIME WITH A WATCH"); text(9,4,"FROM FLIGHT TO THE RESULTS."); text(11,4,"VERSION 2"); shown(); beat=1; }
static void result(void) { u8 i; beat=0; quiet(); page(); text(0,4,NAME1); text(0,3+sizeof(NAME1)+1,"BENCHMARK 2"); text(2,4,"SCENE      GAME FPS    LOWEST"); for (i=0;i<4;++i) { text(3+i,4,NAME[i]); digits(3+i,23,fps[i],1); digits(3+i,33,low[i],0); }
#ifdef TIME
	for (i=0;i<4;++i) digits(7,10+i*7,busy[i]*100/((u16)TICKS[i]*(STEPS[i]/10))/10,0);
#else
	text(7,4,"FULL SPEED SHOWS 20 20 10 7.5");
#endif
	text(9,4,"SPEED IN PER CENT = 4200 /"); text(10,4,"SECONDS FROM FLIGHT TO HERE"); text(12,4,"SAME RUN CHECK"); hex(12,20,ch); hex(12,24,ck); text(13,4,ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT&0xFFFF)?"AS IT SHOULD BE":"NOT AS IT SHOULD BE"); shown(); }
void main(void) { run(); }
