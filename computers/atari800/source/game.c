/* Atari 800 Benchmark and Atari 5200 Benchmark: four scenes that always play the same. The same program for both, only the addresses of the chips differ */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define CONST const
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
#define NFLY 10
#define NCAR 6
#define NTREE 6
#define FLOORS 6
#define NFIG 24
#define NROB 6
#define MAXN 24
#define ZPSMALL
extern volatile u8 ticks[2]; 
#define POLL
#pragma zpsym("ticks")
static u16 readt(void) { u8 a,b; do { b=ticks[1]; a=ticks[0]; } while (b!=ticks[1]); return (u16)b<<8|a; }
#define tick readt()
static const u16 STEPS[4]={200,200,150,50}; static const u8 TICKS[4]={3,3,4,12}, SECOND[4]={20,20,15,5};
static void scene_in(u8 k); static void scene_out(u8 k); static void title(void); static void result(void);
#pragma bss-name(push,"ZEROPAGE")
#include "sim.h"
extern u8 bx,by,bn,bw,row0,beat,stage; extern const u8* bp; extern u16 dx,dy,rx,ry,base,rcx; extern s16 rbend; extern u8 rq,rdep,rside,*dl;
#pragma zpsym("bx")
#pragma zpsym("by")
#pragma zpsym("bn")
#pragma zpsym("bw")
#pragma zpsym("beat")
#pragma zpsym("stage")
#pragma zpsym("bp")
#pragma zpsym("dx")
#pragma zpsym("dy")
#pragma zpsym("rx")
#pragma zpsym("ry")
#pragma zpsym("base")
#pragma zpsym("rcx")
#pragma zpsym("rbend")
#pragma zpsym("rq")
#pragma zpsym("rdep")
#pragma zpsym("rside")
#pragma zpsym("dl")
extern u8 pri, cols[16], rh[40], rc[40], mid[44];
void start_chips(void); void wait(void); void blit(void); void wipe(void); void fillv(void); void ray(void); void invert(void); void columns(void); void landlist(void); void roadlist(void); void __fastcall__ show(u16); void quiet(void);
extern const u8 font[512], man[], ufo[], hills[], landp[], roadz[44], roadw[44], landz[64], landx[64], car[], tree[], robot[], ph[128];
#define PMG 0x0800
#define FONT 0x0C00
#define HUD 0x0E10
#define DL ((u8*)0x0400)
#define MEM ((u8*)0x1000)
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static u8* d;
static void zero(u8* p,u16 n) { while (n>=256) { base=(u16)p; bn=0; wipe(); p+=256; n-=256; } if (n) { base=(u16)p; bn=(u8)n; wipe(); } }
static void strip(u8* p,u8 n,u8 v) { base=(u16)p; bn=n; bw=v; fillv(); }
static void put(u8* p,const char* s) { while (*s) *p++=*s++-32; }
/* the list of lines for the video chip */
static void one(u8 m) { *d++=m; } static void lms(u8 m,u16 a) { *d++=m|0x40; *d++=(u8)a; *d++=a>>8; }
static void top(void) { d=DL; one(0x70); one(0x70); one(0x30); lms(0x02,HUD); one(0x80); }
static void end(void) { *d++=0x41; *d++=(u8)(u16)DL; *d++=(u16)DL>>8; show((u16)DL); }
static void bar(void) { u8 i=(u8)(step*20/STEPS[scn]); ((u8*)HUD)[17+i]=64+1; }
static void off(void) { wait(); P(DMACTL)=0; P(NMIEN)=0x40; pri=1; stage=0; }
static void colours(const u8* c) { u8 i; for (i=0;i<12;++i) cols[i]=c[i]; }
/* players: 8 points wide, 128 double lines */
static void players(u8 size) { u8 i; zero((u8*)PMG,1024); for (i=0;i<4;++i) { P(GTIA+i)=0; P(GTIA+8+i)=size; } P(PMBASE)=PMG>>8; P(GRACTL)=2; }
static u8 oy[4],oh[4];
static void player(u8 n,u8 x,u8 y,const u8* p,u8 h,u8 c) { u8* q=(u8*)(PMG+0x200+((u16)n<<7)); base=(u16)q+oy[n]; bn=oh[n]; if (bn) wipe(); oh[n]=0; if (y>112) { P(GTIA+n)=0; return; } q+=y; oy[n]=y; oh[n]=h; while (h--) q[h]=p[h]; P(GTIA+n)=x; P(GTIA+0x12+n)=c; }
static const u8 C0[12]={0x98,0x0A,0x36,0xC4, 0xC4,0xC8,0,0, 0,0,0,0}, C1[12]={0x98,0x24,0x26,0x28, 0xC4,0x06,0x0E,0xC8, 0,0,0,0}, C2[12]={0x92,0x1C,0x9C,0xC6, 0,0,0,0, 0,0,0,0};
static u8 ox[24],oyy[24];
static void scene_in(u8 k) { u8 i,j; u16 a; off(); P(HPOSM)=0; for (i=0;i<4;++i) oh[i]=0; zero((u8*)HUD,40); put((u8*)HUD+3,NAME[k]); for (i=0;i<20;++i) ((u8*)HUD)[17+i]=64; for (i=0;i<24;++i) oyy[i]=255; top();
	if (k==0) { colours(C0); players(1); zero(MEM+0x2000,3200); for (a=0;a<960;++a) MEM[0x2000+56*40+a]=hills[a];
		invert(); for (i=0;i<3;++i) one(0x70); lms(0x0E,(u16)MEM+0x2000); for (i=0;i<78;++i) one(0x0E); one(0x8E); dl=d; for (i=0;i<64;++i) lms(0x0E,(u16)MEM+(u16)i*64); }
	else if (k==1) { colours(C1); players(0); for (a=0;a<1024;++a) MEM[0x2C00+a]=hills[a<960?a:0]; for (i=0;i<10;++i) one(0x70); lms(0x0E,(u16)MEM+0x2C00); for (i=0;i<22;++i) one(0x0E); one(0x8E);
		for (i=0;i<44;++i) for (j=0;j<4;++j) { u8 *p=MEM+(u16)j*0xB00+(u16)i*64,g=(j&2)?0xFF:0,l=64-roadw[i]+(j&1),r=64+roadw[i]+(j&1),x; strip(p,64,g); x=l>>1; strip(p+x+1,(r>>1)-x,0x55);
			if (l&1) { p[x]=(g&0xF0)|0x0A; p[x+1]=0xA5; } else p[x]=0xAA; x=r>>1; if (r&1) { p[x]=0x5A; p[x+1]=0xA0|(g&0x0F); } else p[x]=0xAA; if ((j&2)&&i>8) p[32]=(j&1)?0x5A:0x69; }
		dl=d; for (i=0;i<88;++i) lms(0x0E,(u16)MEM); rcx=0; }
	else if (k==2) { colours(C2); players(3); zero(MEM,7056); lms(0x0E,(u16)MEM+16); for (i=0;i<101;++i) one(0x0E); lms(0x0E,(u16)MEM+0x1000); for (i=0;i<73;++i) one(0x0E); for (i=0;i<6;++i) { a=16+(u16)(28+i*29)*40; for (j=0;j<40;++j) { MEM[a+j]=0xFF; MEM[a+40+j]=0xFB; MEM[a+80+j]=(j&1)?0xEE:0x33; } } }
	else { colours(C2); players(1); cols[0]=0x20; zero(MEM,8192); for (i=0;i<4;++i) one(0x70); dl=d; for (i=0;i<72;++i) { lms(0x0F,(u16)MEM+(u16)i*40); lms(0x0F,(u16)MEM+(u16)i*40); } row0=0; }
	end(); wait(); P(DMACTL)=k==3?0x2E:0x2E; P(NMIEN)=0xC0; pri=k==3?0x41:1; }
static u8 ord[12];
static void sort(u8 n) { u8 i,j,k; for (i=0;i<n;++i) { k=i; for (j=i;j&&ay[ord[j-1]]>ay[k];--j) ord[j]=ord[j-1]; ord[j]=k; } }
static void flight_out(void) { u8 i,x; bn=9; bw=4; base=(u16)MEM+0x2000; wait(); rq=(u8)pos; landlist(); rq=(u8)(step>>1); 
	for (i=0;i<NFLY;++i) { if (oyy[i]!=255) { bp=0; bx=ox[i]; by=oyy[i]; blit(); } x=(u8)ax[i]; if (x>147) x=147; bx=x; by=(u8)ay[i]; ox[i]=bx; oyy[i]=by; bp=ufo+(u16)(x&3)*36+(hit[i]?144:0); blit(); }
	x=sn((u8)step)/3+96; player(0,x+16,60,man+192*4,10,0x0E); player(1,x,58,man+192*4,10,0x1C); player(2,x+34,63,man+192*4,10,0x46); }
static const u8 CC[6]={0x46,0x84,0x1C,0x58,0x0E,0x36}, SIZEH[5]={16,12,8,6,4};
static void race_out(void) { u8 i,r,n=0,w,s; s16 x; rcx=0; rbend=bend<<4; rq=(u8)pos; wait(); roadlist(); sort(nact); for (r=0;r<nact&&n<4;++r) { i=ord[r]; w=ay[i]>255?255:(u8)ay[i]; for (s=43;s&&roadz[s]<w;--s); if (s<3||s>42) continue; x=(ax[i]*(s16)roadw[s])/32; x=124+x-((s16)mid[s]-24)*2; if (x<44||x>204) continue; w=s>32?0:s>22?1:s>14?2:s>7?3:4;
		player(n,(u8)x,74+s-SIZEH[w],(i<NCAR?car:tree)+((u16)w<<4),SIZEH[w],i<NCAR?(hit[i]?0x0E:CC[i]):0xC2); P(GTIA+8+n)=w<1?1:0; ++n; } for (;n<4;++n) player(n,0,200,man,0,0); }
static void crowd_out(void) { u8 i,r,x,y; bn=16; bw=3; base=(u16)MEM+16; r=(u8)step&1; for (i=r;i<NFIG;i+=2) { if (oyy[i]!=255) { bp=0; bx=ox[i]; by=oyy[i]; blit(); } x=(u8)ax[i]; y=(u8)ay[i]*29+12-((u8)vy[i]>>1); bx=x; by=y; ox[i]=x; oyy[i]=y; bp=man+(u16)(x&3)*48+(u16)((timer[i]>>2)&3)*192; if (ay[i]&1) bp+=832; blit(); }
	player(0,60+((u8)step>>1),20+((u8)sn((u8)(step*4))>>4&7),tree,16,0x9A); }
static void battle_out(void) { u8 i,r,w,n; s16 c,s,x,y,z,l; c=cs(yaw); s=sn(yaw); { s16 qx,qy; qx=(c<<4)+s*16; qy=(s<<4)-c*16; dx=0;
		for (i=0;i<40;++i) { dx=(u16)(qx>>6); dy=(u16)(qy>>6); qx-=(s*4)/5; qy+=(c*4)/5; rx=px; ry=pz; ray(); r=ph[rdep]; rh[i]=r; w=14-(rdep>>3); if (w>14) w=2; if (rside&1) w-=w>>2; if (rside&2) w=(w>>1)+1; rc[i]=w<<4|w; ck+=rdep; } }
	base=(u16)MEM+(row0?0x1000:0); columns(); wait(); { u8 h=(u8)(base>>8),*q=dl; for (i=0;i<72;++i) { w=(q[2]&0x0F)|h; q[2]=w; q[5]=w; q+=6; } } row0^=1;
	n=0; for (r=0;r<NROB;++r) { i=r; x=(ax[i]-(s16)px)>>4; y=(ay[i]-(s16)pz)>>4; if (x>120||x<-120||y>120||y<-120) continue; z=(x*c+y*s)>>7; if (z<8) continue; l=(y*c-x*s)>>7; x=80+l*80/z; if (x<6||x>150) continue; w=(u8)(z>>1); if (ph[w]<rh[(u8)x>>2]) continue; w=z<20?0:z<30?1:z<44?2:z<70?3:4; if (n<4) { player(n,(u8)x+48-(w?4:8),57+ph[(u8)(z>>1)]-SIZEH[w],robot+((u16)w<<4),SIZEH[w],hit[i]?0x1C:0x46); P(GTIA+8+n)=w?0:1; ++n; } } for (;n<4;++n) player(n,0,200,man,0,0); }
static void scene_out(u8 k) { if (k==0) flight_out(); else if (k==1) race_out(); else if (k==2) crowd_out(); else battle_out(); bar(); }
/* ---- pages with letters: 40 signs, 24 rows with a gap */
static u8* line(u8 y) { return MEM+(u16)y*40; }
static void text(u8 y,u8 x,const char* s) { put(line(y)+x,s); }
static void page(void) { u8 i; off(); P(GRACTL)=0; for (i=0;i<8;++i) P(GTIA+i)=0; zero(MEM,1024); d=DL; one(0x70); one(0x70); one(0x30); for (i=0;i<14;++i) { if (i) one(0x50); lms(0x82,(u16)line(i)); } }
static void ink(void) { u8 i; for (i=0;i<14;++i) cols[i]=0; }
static void shown(void) { end(); ink(); wait(); P(DMACTL)=0x22; P(NMIEN)=0x40; }
static void digits(u8 y,u8 x,u16 v,u8 point) { u8 n=0; u8* q=line(y)+x; do { *--q=(u8)(v%10)+16; v/=10; if (point&&!n) { *--q=14; ++n; } ++n; } while (v||(point&&n<3)); }
static void hex(u8 y,u8 x,u16 v) { u8 i,k; u8* q=line(y)+x; for (i=0;i<4;++i) { k=(u8)(v>>12); v<<=4; *q++=k<10?16+k:23+k; } }
static void title(void) { u16 i; start_chips(); for (i=0;i<512;++i) ((u8*)FONT)[i]=font[i]; for (i=0;i<16;++i) ((u8*)FONT)[512+i]=i<8?((i==2||i==5)?255:0):((i>=10&&i<14)?255:0); quiet(); page(); text(1,4,NAME1); text(2,4,"BENCHMARK"); text(4,4,"FOUR SCENES OF 10 SECONDS."); text(5,4,"IT PLAYS BY ITSELF,"); text(6,4,"NOTHING TO PRESS."); text(8,4,"TAKE THE TIME WITH A WATCH"); text(9,4,"FROM FLIGHT TO THE RESULTS."); text(11,4,"VERSION 1"); shown(); beat=1; }
static void result(void) { u8 i; beat=0; quiet(); page(); text(0,4,NAME1); text(0,3+sizeof(NAME1)+1,"BENCHMARK 1"); text(2,4,"SCENE      GAME FPS    LOWEST"); for (i=0;i<4;++i) { text(3+i,4,NAME[i]); digits(3+i,23,fps[i],1); digits(3+i,33,low[i],0); }
#ifdef TIME
	for (i=0;i<4;++i) digits(7,10+i*7,busy[i]*100/((u16)TICKS[i]*(STEPS[i]/10))/10,0);
#else
	text(7,4,"FULL SPEED SHOWS 20 20 15 4.9");
#endif
	text(9,4,"SPEED IN PER CENT = 4200 /"); text(10,4,"SECONDS FROM FLIGHT TO HERE"); text(12,4,"SAME RUN CHECK"); hex(12,20,ch); hex(12,24,ck); text(13,4,ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT&0xFFFF)?"AS IT SHOULD BE":"NOT AS IT SHOULD BE"); shown(); }
void main(void) { run(); }
