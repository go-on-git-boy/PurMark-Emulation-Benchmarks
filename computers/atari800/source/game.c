/* PurMark Emulation Benchmarks, Atari 5200 (version 3): the Dreamcast's four scenes. A still drawing of each scene is unpacked into the screen
   (160 by 192 dots, four colours that change down the picture), what moves is drawn by the players and, for the chain of cats, into the screen.
   sim.h is version 2's: the same steps, the same check number. */
#include "common.h"
#include "data.h"
extern ZP u16 step, ch, ck, px, pz; extern ZP u8 scn, yaw; extern s8 vy[MAXN]; extern u8 timer[MAXN], hit[MAXN]; extern s16 ax[MAXN], ay[MAXN]; extern u16 fps[4]; extern u8 low[4]; extern const u8 sine[256];
#define sn(a) ((s8)sine[(u8)(a)])
#define cs(a) ((s8)sine[(u8)((u8)(a)+64)])
void run(void);
extern ZP u16 dx,dy,rx,ry; extern ZP u8 rdep,rside,ru,stage,bank,snd_on,mbase,mfart,mnote,msub,cp_n,cp_row,ps_n,ps_o,cp_full,ps_y; extern ZP volatile u16 msc,mlen; extern ZP const u8 *cp_src,*cp_bg; extern ZP u8 *cp_dst; extern ZP volatile u16 dlptr[2];
void start_chips(void); void wait(void); void quiet(void); void ray(void); void compose(void); void pscroll(void); void show(u16);
#define SCR ((u8*)0x2010)
#define BGC ((u8*)0x1000)
#define SPAN ((u8*)0x0B00)
#define STRIP ((u8*)0x1600)
#define STRIPP ((u8*)0x1E80)
#define mus ((u8*)0x1C00)
#define ev0 ((u8*)0x3E10)
#define ev1 (ev0+96)
#define ev2 (ev0+192)
#define ev3 (ev0+288)
#define evp (ev0+384)
#define preg ((u8*)0x1D80)
#define pval ((u8*)0x1E00)
#define PMB 0x0800
#define PL(n) ((u8*)(0x0C00+((u16)(n)<<8)))
#define DL0 ((u8*)0x0400)
#define DL1 ((u8*)0x0900)
#define NMIEN_ 0xD40E
#define DMACTL_ 0xD400
#define PMBASE_ 0xD407
/* the music's place in memory, for the assembly */
__asm__(".globl mus\nmus = 0x1C00\n.globl ev0,ev1,ev2,ev3,evp,preg,pval\nev0=0x3E10\nev1=0x3E70\nev2=0x3ED0\nev3=0x3F30\nevp=0x3F90\npreg=0x1D80\npval=0x1E00\n");

static void set(u8* p,u8 v,u16 n) { while (n--) *p++=v; }
static void cpy(u8* d,const u8* s,u16 n) { while (n--) *d++=*s++; }
extern ZP const u8 *zs; extern ZP u8 *zd; void unzx(void);
static __attribute__((noinline)) void unpack(const u8* p,u8* d) { zs=p; zd=d; unzx(); }
/* ---- the lines of the display list and what happens at them */
#define DLB(y) ((u16)3+(y)+((y)>0?2:0)+((y)>102?2:0))
static COLD void makedl(u8* d);
static const u8* zone; static u8 nz; /* the picture's zones: n, then line and four colours each */
/* the events of a scene are made once: the zones' lines, and the lines where the players change (bands). What the players show
   there (place, colour, width) stands in pval and is changed every picture */
static u8 np,nev;
static void pair(u8 r,u8 v) { preg[np]=r; pval[np]=v; ++np; }
static void event(u8 line) { static u8 zi,zc[4]; u8 k=nev++; if (!k) zi=0; else pair(0xFF,0);
	while (zi<nz&&zone[1+zi*5]<=(u8)(line+2)) { u8 j; for (j=0;j<4;++j) zc[j]=zone[2+zi*5+j]; ++zi; }
	ev0[k]=zc[0]; ev1[k]=zc[1]; ev2[k]=zc[2]; ev3[k]=zc[3]; evp[k]=np;
	if (k) DL0[DLB(line-2)]|=0x80; }
static u8 slot[4],fl[32],fz[32];
static void slots(u8 b) { u8 p; slot[b]=np; for (p=0;p<4;++p) { pair(p,0); pair(0x12+p,0); pair(8+p,0); } }
static COLD void events(u8 prior,const u8* bl,u8 nbl) { u8 i=1,b=0; np=0; nev=0; makedl(DL0); event(0); pair(0x1B,prior); if (nbl!=0xFF) slots(0);
	while (1) { u8 z=i<nz?zone[1+i*5]:255, l=nbl!=0xFF&&b<nbl?bl[b]:255;
		if (z==255&&l==255) break;
		/* a band's line takes in a zone that starts just before or after it: two interrupts may not stand close */
		if (l!=255&&(l<=z||(u8)(l-z)<3)) { event(l); slots(++b); while (i<nz&&zone[1+i*5]<(u8)(l+3)) ++i; }
		else { event(z); ++i; } }
	pair(0xFF,0); }
static void fcol(u8 l) { fl[nev-1]=l+4; fz[nev-1]=np; pair(0x12,0); pair(0x13,0); }
static COLD void fl_events(void) { u8 i,l,last=0; np=0; nev=0; makedl(DL0); event(0); pair(0x1B,4); pair(0,104); pair(1,120); pair(8,1); pair(9,1); fcol(0);
	for (i=1;i<nz;++i) { l=zone[1+i*5]; if (l>=last+3) { event(l); fcol(l); last=l; } } pair(0xFF,0); }
static void set_(u8 b,u8 p,u8 x,u8 c,u8 w) { u8 q=(u8)(slot[b]+p*3); pval[q]=x; pval[(u8)(q+1)]=c; pval[(u8)(q+2)]=w; }
/* ---- players: 256 lines, line y of the picture is byte 32+y */
static void noplayers(void) { u8 i; set((u8*)0x0C00,0,0x400); for (i=0;i<4;++i) { P(GTIA+i)=0; P(GTIA+4+i)=0; P(GTIA+8+i)=0; } }
static void fig(u8 n,u8 y,const u8* p,u8 h) { u8* q=PL(n)+32+y; do { *q++=*p++; } while (--h); }
static void wipe(u8 n,u8 y,u8 h) { u8* q=PL(n)+32+y; do { *q++=0; } while (--h); }
/* ---- sound */
static COLD void hush(void) { snd_on=0; quiet(); }
static COLD void tune(const u8* m,u16 len,u8 fart) { snd_on=0; unpack(m,mus); msc=0; mlen=len; mbase=VOL; mfart=fart; mnote=0; msub=0; P(0xD208)=0; snd_on=1; }
/* ---- the pictures */
static COLD void off(void) { wait(); P(DMACTL_)=0; P(NMIEN_)=0x40; wait(); noplayers(); }
static COLD void makedl(u8* d) { u8 y; u8* q=d; *q++=0x70; *q++=0x70; *q++=0x70; for (y=0;y<192;++y) { if (y==0) { *q++=0x4E; *q++=0x10; *q++=0x20; } else if (y==102) { *q++=0x4E; *q++=0x00; *q++=0x30; } else *q++=0x0E; } *q++=0x41; *q++=(u8)(u16)d; *q++=(u8)((u16)d>>8); }
static COLD void load(const u8* pic,const u8* z) { off(); unpack(pic,SCR); zone=z; nz=z[0]; bank=0; events(1,0,0xFF); }
static void on(void) { wait(); P(DMACTL_)=0x3A; P(NMIEN_)=0xC0; }
/* a dot of the screen */
static void dot(u8 x,u8 y,u8 v) { u8* p=SCR+(u16)y*40+(x>>2); u8 s=(u8)((3-(x&3))<<1); *p=(u8)((*p&~(3<<s))|(v<<s)); }
/* ---- FLIGHT: the chain of cats, one out of the other, falls upward */
#define CHX 14   /* the chain's byte column */
static u8 off_;
static COLD void chain_in(void) { u16 y; u8* s=SCR+CHX; u8* d=BGC; for (y=0;y<192;++y) { cpy(d,s,8); d+=8; s+=40; } unpack(strip,STRIP); unpack(strip_p,STRIPP);
	{ u8 r; for (r=0;r<192;++r) { u8 q=r>=4?r-4:r+188, lo=8, hi=0, x; for (x=0;x<8;++x) if (STRIP[(u16)r*8+x]|STRIP[(u16)q*8+x]) { if (x<lo) lo=x; hi=x+1; } SPAN[r]=hi?(u8)(hi<<4|lo):0; } }  }
static void part(u8 from,u8 to,u8 n) { cp_row=from; cp_src=STRIP+(u16)from*8; cp_bg=BGC+(u16)to*8; cp_dst=SCR+CHX+(u16)to*40; cp_n=n; compose(); }
/* ---- FLIGHT: the colour of the cat that stands at each event's line */
static void flight_colours(u8 o) { u8 i; for (i=0;i<nev;++i) { u8 v=fl[i],c,q=fz[i]; /* the strip line at this event, less 4, goes round at 192 */
	if (v>=(u8)(192-o)) v-=(u8)(192-o); else v+=o; if (v<4) v+=188; else v-=4; c=catcol[v<48?0:v<96?1:v<144?2:3]; pval[q]=c; pval[(u8)(q+1)]=c; } }
/* 128 lines of chain (below them the big cat lies still). Half of them are moved in each picture: every second picture it has gone up 4 lines */
static u8 off_;
static void flight_out(void) { u8 y=(step&1)?64:0, s;
	if (!(step&1)) off_=(u8)((u16)(step<<1)%192)&0xFC;
	cp_full=step<2; s=(u8)(((u16)off_+y)%192); wait(); if (!y) flight_colours(off_);
	ps_o=s; ps_y=y; ps_n=64; pscroll();
	if ((u16)s+64>192) { u8 n=(u8)(192-s); part(s,y,n); part(0,y+n,(u8)(64-n)); } else part(s,y,64); }
/* ---- RACE: four bands down the road, each can show a car on every player */
static const u8 BL[3]={104,122,148}, B0[4]={92,105,123,149}, B1[4]={103,121,147,190}, BH[4]={8,12,16,24};
static u8 ord[NCAR], oy[4][4], rowy[64];
static void car_draw(u8 p,u8 y,const u8* a,u8 h) { u8* q=PL(p)+32+y; u8 i;
	if (h==24) { for (i=0;i<16;++i) { u8 v=a[i]; *q++=v; if (i&1) *q++=v; } } else do { *q++=*a++; } while (--h); }
static void race_out(void) { u8 i,j,k,m=0,n[4]={0,0,0,0}; static u8 cb[12],cq[12],ct[12];
	if (!step) { for (i=0;i<NCAR;++i) ord[i]=i; for (i=0;i<64;++i) { u16 y=87+1500/((u16)i*4+14); rowy[i]=y>188?188:(u8)y; } }
	for (i=1;i<NCAR;++i) { k=ord[i]; for (j=i;j&&ay[ord[j-1]]>ay[k];--j) ord[j]=ord[j-1]; ord[j]=k; } /* the nearest first */
	{ static u8 cx[12],cc[12];
	for (j=0;j<NCAR;++j) { u8 y,b,h,t; s16 x; k=ord[j]; y=rowy[(u8)(ay[k]>>2)];
		b=y<104?0:y<122?1:y<148?2:3; h=BH[b]; if (n[b]==4) continue;
		x=road_cx[y]+(((s16)ax[k]*road_hw[y])>>6); if (x<8||x>151) continue;
		t=y>h?y-h:0; if (t<B0[b]) t=B0[b]; if (t+h>B1[b]) t=B1[b]-h;
		cb[m]=b; cq[m]=n[b]++; ct[m]=t; cx[m]=(u8)(48+x-(b>1?8:4)); cc[m]=hit[k]?0x0E:col[k&3]; ++m; }
	/* all worked out: now it is changed in one go */
	wait();
	for (j=0;j<m;++j) set_(cb[j],cq[j],cx[j],cc[j],cb[j]>1); }
	for (i=0;i<4;++i) for (j=0;j<4;++j) if (j>=n[i]) set_(i,j,0,0,0);
	/* the new one over the old one, then only what is left of the old one goes: nothing blinks */
	{ static u8 nw[4][4]; for (i=0;i<16;++i) ((u8*)nw)[i]=0;
	for (j=0;j<m;++j) { u8 b=cb[j]; car_draw(cq[j],ct[j],car+(b==0?48:b==1?16:0),BH[b]); nw[b][cq[j]]=ct[j]; }
	for (i=0;i<4;++i) for (j=0;j<4;++j) { u8 o=oy[i][j],w=nw[i][j],h=BH[i]; oy[i][j]=w; if (!o||o==w) continue;
		if (!w||w>=o+h||o>=w+h) wipe(j,o,h); else if (w>o) wipe(j,o,w-o); else wipe(j,w+h,o-w); } } }
/* ---- CROWD: the audience opens its eyes, the eye on legs comes out of the right curtain */
static u8 eyes_open;
static void crowd_out(void) { u8 x;
	while (eyes_open<NEYES&&eye_t[eyes_open]<=(u16)step*2) { dot(eye_x[eyes_open],eye_y[eyes_open],eye_v[eyes_open]); ++eyes_open; }
	wait();
	if (step>=60) { x=step<80?(u8)(158-(u8)(step-60)):138; set_(0,3,48+x,eyecol[0],1); if (step==60) { u8 e[32],i; for (i=0;i<32;++i) e[i]=eyeman[i>>1]; fig(3,84,e,32); } } }
/* ---- BATTLE: the walls are looked for as in version 2 (they count in the check number), the kittens fly */
static u8 ky[2][4];
static void battle_out(void) { u8 i,p,b; s16 c=cs(yaw),s=sn(yaw);
	{ s16 qx,qy; qx=(c<<4)+s*16; qy=(s<<4)-c*16; s16 ds=(s*4)/5,dc=(c*4)/5;
		for (i=0;i<40;++i) { dx=(u16)(qx>>6); dy=(u16)(qy>>6); qx-=ds; qy+=dc; rx=px; ry=pz<<4; dy<<=4; ray(); ck+=rdep; } }
	wait();
	for (i=0;i<8;++i) { u8 x,y; p=i&3; b=i>>2; x=(u8)(48+14+p*36+(((u8)(ax[i]>>3))&15)); y=(u8)((b?68:30)+(((u8)(ay[i]>>5))&7));
		set_(b,p,x,hit[i]?0x0E:kitcol[b?(p+2)&3:p],1);
		if (y!=ky[b][p]) { if (ky[b][p]) wipe(p,ky[b][p],16); fig(p,y,kit,16); ky[b][p]=y; } } }
/* ---- the bar at the top right: 24 dots, lines 9 and 10 */
static u8 barn;
static void bar(u8 k) { u8 i=(u8)((u16)step*24/STEPS[k]); static const u8 V[4]={BAR_0,BAR_1,BAR_2,BAR_3}; while (barn<i) { dot(98+barn,9,V[k]); dot(98+barn,10,V[k]); ++barn; } }
#ifdef PROF
static u16 now_(void) { u8 v; u16 t; do { t=readt(); v=P(0xD40B); } while (t!=readt()); v=v>=124?v-124:v+7; return t*131+v; }
static u16 last_;
#endif
void scene_out(u8 k) {
#ifdef PROF
	u16 a=now_(); if (step) ((unsigned long*)0x0880)[k]+=(u16)(a-last_);
#endif
	if (k==0) flight_out(); else if (k==1) race_out(); else if (k==2) crowd_out(); else battle_out(); bar(k);
#ifdef PROF
	{ u16 b=now_(); if (step) ((unsigned long*)0x0890)[k]+=(u16)(b-a); last_=b; }
#endif
}
static const u8 BK[1]={58};
void scene_in(u8 k) { u8 i; hush();
	if (k==0) load(pic_flight,z_flight); else if (k==1) load(pic_race,z_race); else if (k==2) load(pic_crowd,z_crowd); else load(pic_battle,z_battle);
	barn=0; eyes_open=0; for (i=0;i<16;++i) ((u8*)oy)[i]=0; for (i=0;i<8;++i) ((u8*)ky)[i]=0; slot[0]=0;
	if (k==0) { chain_in(); fl_events(); }
	else if (k==1) events(1,BL,3); else if (k==2) { u8 m[32],n[32]; events(1,0,0); for (i=0;i<32;++i) { m[i]=(i>=18&&i<22)?0:mic[i>>1]; n[i]=(i>=18&&i<22)?mic[i>>1]:0; }
		fig(0,MICY,m,32); fig(1,MICY,n,32); set_(0,0,48+MICX-8,miccol[0],1); set_(0,1,48+MICX-8,BAR_GT,1); }
	else events(1,BK,1);
	tune(k==0?mus1:k==1?mus2:k==2?mus3:mus4,(u16)STEPS[k]*TICKS[k],k==2);
	scene_out(k); on(); }
/* ---- pages */
static void letter(u8 x,u8 y,char ch,u8 v) { const u8* g=font+((ch==' '?0:ch>='A'&&ch<='Z'?ch-'A'+1:ch>='0'&&ch<='9'?ch-'0'+27:37)*7); u8 r,k; for (r=0;r<7;++r) for (k=0;k<5;++k) if (g[r]&(16>>k)) dot(x+k,y+r,v); }
static COLD void say(u8 x,u8 y,const char* s,u8 v) { while (*s) { letter(x,y,*s++,v); x+=6; } }
static COLD void number(u8 right,u8 y,u16 n,u8 point,u8 v) { u8 c=0; do { letter(right,y,'0'+(u8)(n%10),v); right-=6; n/=10; if (point&&!c) { letter(right,y,'.',v); right-=6; } ++c; } while (n||(point&&c<2)); }
static COLD void hex(u8 x,u8 y,u16 n,u8 v) { u8 i,k; for (i=0;i<4;++i) { k=(u8)(n>>12); n<<=4; letter(x+i*6,y,k<10?'0'+k:'A'+k-10,v); } }
COLD void title(void) { u8 i; u8* p; for (p=(u8*)0x0300;p<(u8*)0x0400;++p) *p=0;
	start_chips(); P(NMIEN_)=0; for (p=(u8*)0x0800;p<(u8*)0x0880;++p) *p=0; dlptr[0]=(u16)DL0; dlptr[1]=(u16)DL1; snd_on=0; P(PMBASE_)=PMB>>8; P(GTIA+0x1D)=3; P(NMIEN_)=0x40;
	load(pic_title,z_title); tune(mus0,270,0); P(GTIA+0x1B)=1; on(); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
COLD void result(void) { u8 i,y; static const u8 Y[4]={44,55,66,77};
	hush(); load(pic_result,z_result);
	for (i=0;i<4;++i) { number(98,Y[i],fps[i],1,wrow[i]); number(140,Y[i],low[i],0,wrow[i]); }
	hex(56,140,ch,wrow[4]); hex(80,140,ck,wrow[4]);
	say(23+(ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT&0xFFFF)?12:0),149,ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT&0xFFFF)?"AS IT SHOULD BE":"NOT AS IT SHOULD BE",PINKV);
	on(); }
void main(void) { run(); }
