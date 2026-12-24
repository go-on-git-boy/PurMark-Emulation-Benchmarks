/* PC-FX Benchmark: four scenes that always play the same, for the NEC PC-FX. It uses the hardware only, never the system's ROM, except that the ROM starts it and passes interrupts on. */
#ifndef PART
#define PART -1
#endif
#define VERSION 1
#define EXPECT 0x093B6DBFu
#include "assets.h"
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned int u32; typedef int s32;
static const u16 STEPS[4]={300,300,300,300}; static const u8 TICKS[4]={2,2,2,2},SECOND[4]={30,30,30,30};
#define SLOT 630
#define SETUP 28
extern volatile u32 tick,king_ar,vdc_ar,king_n,king_line,king_ctl; extern const void* volatile king_tab; extern const void* volatile road_tab;
void irq_on(void); void copy_words(const void* p,u32 n8,u32 port);
#define OUT(port,v) asm volatile("out.h %0,%1[r0]"::"r"((u32)(v)),"i"(port))
#define OUTW(port,v) asm volatile("out.w %0,%1[r0]"::"r"((u32)(v)),"i"(port))
static inline void outp(u32 port,u32 v) { asm volatile("out.h %0,0[%1]"::"r"(v),"r"(port)); }
static inline u32 now(void) { return tick; }
static const s16* const sine=SINE; static const u8* const maze=MAZE;
#define sn(a) ((s32)sine[(a)&1023])
#define cs(a) ((s32)sine[((a)+256)&1023])
static u32 rs; static u32 rnd(void) { rs=rs*1664525+1013904223; return rs>>16&0x7FFF; }

/* ---- KING: backgrounds, its own memory */
static void king_ar_set(u32 r) { king_ar=r; asm volatile(""); OUT(0x600,r); }
static void king(u32 r,u32 v) { king_ar_set(r); OUT(0x604,v); }
static void kingw(u32 r,u32 v) { king_ar_set(r); OUTW(0x604,v); }
static void kram(u32 page,u32 a) { kingw(0x0D,page<<31|1<<18|a); king_ar_set(0x0E); }
static void kram_copy(u32 page,u32 a,const void* p,u32 bytes) { u32 w=(bytes+15)>>4; const u8* q=p; while (w) { u32 room=(0x20000-(a&0x1FFFF))>>3,n=w<room?w:room; kram(page,a); copy_words(q,n,0x604); a+=n<<3; q+=n<<4; w-=n; } }
static void kram_fill(u32 page,u32 a,u32 v,u32 n) { kram(page,a); while (n--) OUT(0x604,v); }
static void micro(const u16* m) { u32 i; king(0x15,0); king(0x13,0); king_ar_set(0x14); for (i=0;i<16;++i) OUT(0x604,m[i]); king(0x15,1); }
#define NOP 0x100
#define CG(bg,n) ((bg)<<6|(n))
#define TCG(bg,n) ((bg)<<6|8|(n))
#define BAT(bg) ((bg)<<6|0x10)
#define TURN 0x20

/* ---- the colour chip */
static void vce(u32 r,u32 v) { OUT(0x300,r); OUT(0x304,v); }
static void palette(u32 at,const u16* p,u32 n) { vce(1,at); OUT(0x300,2); while (n--) OUT(0x304,*p++); }

/* ---- the two picture chips with sprites */
static void vdc(u32 c,u32 r,u32 v) { if (c) { OUT(0x500,r); OUT(0x504,v); } else { vdc_ar=r; asm volatile(""); OUT(0x400,r); OUT(0x404,v); } }
static void vram(u32 c,u32 a) { vdc(c,0,a); if (c) OUT(0x500,2); else { vdc_ar=2; asm volatile(""); OUT(0x400,2); } }
static void vram_copy(u32 c,u32 a,const void* p,u32 bytes) { vram(c,a); copy_words(p,(bytes+15)>>4,c?0x504:0x404); }
static void vram_fill(u32 c,u32 a,u32 v,u32 n) { u32 port=c?0x504:0x404; vram(c,a); while (n--) outp(port,v); }
#define SAT 0x3F00
#define TILES 0x1000
#define SPRITES 0x4000
static u16 sat[2][256]; static u32 sat_n[2];
static void spr_go(void) { sat_n[0]=sat_n[1]=0; }
#define FLIP 0x800
static void spr(u32 c,s32 x,s32 y,u32 pattern,u32 flags) { u16* p; if (sat_n[c]>=64||x<=-32||x>=256||y<=-64||y>=240) return; p=sat[c]+(sat_n[c]++<<2); p[0]=y+64; p[1]=x+32; p[2]=pattern<<1; p[3]=flags|0x80; }
static void spr_end(void) { u32 c,i; for (c=0;c<2;++c) { for (i=sat_n[c]<<2;i<256;i+=4) sat[c][i]=0; vram_copy(c,SAT,sat[c],512); } }
#define W32 0x100
#define H32 0x1000
#define H64 0x3000
/* a thing in one of its 8 sizes, standing on y in the middle of x */
static const u8 LARGE[8]={64,48,36,27,20,15,11,8},PLACE[8]={0,16,32,48,52,56,57,58};
#define ALL 59
static u32 size_of(u32 h) { u32 s=0; while (s<7&&LARGE[s]*8>h*9) ++s; return s; }
static void thing(u32 c,s32 x,s32 y,u32 s,u32 base,u32 pal,u32 flip) { u32 b=base+PLACE[s]; flip=flip?FLIP:0; if (s<3) { spr(c,x-32,y-64,flip?b+8:b,pal|W32|H64|flip); spr(c,x,y-64,flip?b:b+8,pal|W32|H64|flip); } else if (s<5) spr(c,x-16,y-32,b,pal|W32|H32|flip); else spr(c,x-8,y-16,b,pal|flip); }

/* ---- sound: a tune on the 6 voices of the PSG, drums on the ADPCM voices */
static u32 beat,fx,lead; 
#define DRUMS 0x20000
static void psg(u32 v,u32 f,u32 vol) { OUT(0x100,v); OUT(0x104,f&255); OUT(0x106,f>>8); OUT(0x108,vol?0x80|vol:0); }
static void drum(u32 ch) { king(0x50,1<<2|(king_ctl>>8&(2>>ch))); king_ctl&=~(0x100<<ch); OUT(0x120,(king_ctl>>8&3)<<4^0x30); king_ctl|=0x100<<ch; OUT(0x120,(king_ctl>>8&3)<<4^0x30); king(0x50,1<<2|(king_ctl>>8&3)); }
static void sound_on(void) { u32 v,i; const u8* w=WAVES; static const u8 WAVE[6]={0,1,0,2,3,0};
	OUT(0x102,0xFF); for (v=0;v<6;++v) { OUT(0x100,v); OUT(0x108,0x40); OUT(0x108,0); for (i=0;i<32;++i) OUT(0x10C,w[WAVE[v]*32+i]); OUT(0x10A,0xFF); OUT(0x10E,0); } OUT(0x112,0);
	kram_copy(1,DRUMS,KICK,KICK_n); kram_copy(1,DRUMS+0x1000,SNARE,SNARE_n);
	king(0x50,0); king(0x51,0); king(0x52,0); king(0x58,DRUMS>>8); kingw(0x59,DRUMS+KICK_n/2-1); king(0x5C,(DRUMS+0x1000)>>8); kingw(0x5D,DRUMS+0x1000+SNARE_n/2-1); OUT(0x122,50); OUT(0x124,50); OUT(0x126,44); OUT(0x128,44); beat=0; }
static void sound_off(void) { u32 v; for (v=0;v<6;++v) psg(v,0,0); king_ctl&=0xFF; king(0x50,0); OUT(0x120,0); }
static void sound(void) { u32 s=beat>>2&31,t=beat&3,f=((const u16*)TUNE)[s],b=((const u16*)BASS)[s>>2]; if (!t) { lead=31; if (!(s&3)) drum(0); if ((s&3)==2) drum(1); }
	psg(0,f,lead); psg(1,f+1,lead-6); psg(2,f>>1,lead-9); psg(3,b,27); psg(4,b>>1,s&1?22:16);
	OUT(0x100,5); if (fx) { --fx; OUT(0x10E,0); psg(5,200+(12-fx)*60,20+(fx>10?10:fx)); if (!fx) psg(5,0,0); } if (lead>10) lead-=3; ++beat; }

/* ---- the players */
#define MAX 140
static s32 ax[MAX],ay[MAX],az[MAX],vx[MAX],vy[MAX],vz[MAX]; static u32 kind[MAX],timer[MAX],hit[MAX]; static u32 nact; static s32 px,pz,yaw; static u32 step; static u32 flip,turn;
#define NAMETILE 0xC0
static void hud_in(u32 n) { u32 i; static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"}; const char* t=NAME[n]; vram_fill(1,0,0x100,2048); vram_copy(1,TILES,LETTERS,LETTERS_n);
	vram(1,27*64+1); for (i=0;t[i];++i) OUT(0x504,0x100+64+t[i]-32); vram(1,27*64+20); for (i=0;i<10;++i) OUT(0x504,0x100+128); }
static void hud(u32 n) { u32 done=step*TICKS[n]/2; if (step%(60/TICKS[n]/1)==0&&done/30<10) { vram(1,27*64+20+done/30); OUT(0x504,0x100+129); } }
static void blank(void) { u32 q=now(),i; while (now()==q); vce(0,1); king_n=0; king_tab=road_tab=sat; king(0x44,0x1FF); king_ctl&=0xFF00; king(0x40,0); OUT(0x204,0); king(0x12,0); king(0x16,0); for (i=0x30;i<0x38;++i) king(i,0); vdc(0,5,8); vdc(1,5,0); vdc(0,7,0); vdc(0,8,0); vdc(1,7,0); vdc(1,8,0); spr_go(); spr_end(); vram_fill(0,0,0x100,4096); vdc(0,9,0x10); vce(14,0); }
#define SHOW(k,p,m) (vdc(0,5,0xC8|(m)),vdc(1,5,0xC0),vce(0,1|0x300|(k)))

/* sky and hills for the first scenes: KING's second memory bank */
#define SKYT 0x20000
#define SKYM 0x2E000
#define HILLM 0x2E800
static void sky_in(void) { kram_copy(0,SKYT,SKY_T,SKY_T_n); kram_fill(0,SKYM,0x1000,4096); kram_copy(0,SKYM,SKY_M,SKY_M_n); kram_copy(0,HILLM,HILL_M,HILL_M_n);
	king(0x24,SKYM>>10); king(0x25,SKYT>>10); king(0x28,HILLM>>10); king(0x29,SKYT>>10); king(0x2D,0x98); king(0x2E,0x98); king(0x16,7); }
static const u16 M_SKY[16]={CG(0,0)|TURN,CG(0,1)|TURN,CG(0,2)|TURN,CG(0,3)|TURN,NOP,NOP,NOP,NOP, BAT(1),TCG(1,0),TCG(1,1),BAT(2),TCG(2,0),TCG(2,1),NOP,NOP};

/* FLIGHT: over a turning land, every line of it turned on its own */
#define HORIZON 104
#define LINES 136
static s16 land[2][LINES][4];
static void flight_in(void) { u32 i,c; kram_copy(0,0,LAND_B,LAND_B_n); sky_in(); micro(M_SKY); king(0x10,0x0AA3); kingw(0x20,0); king(0x21,0); king(0x22,0); king(0x23,0); king(0x2C,0x9999); king(0x12,0x1000|1|2<<3|3<<6); king(0x30,0x780); king(0x31,40);
	for (c=0;c<2;++c) vram_copy(c,SPRITES,SHIP_S,SHIP_S_n); palette(0,PAL_A,256); palette(256,PAL_S,256); vce(8,3<<4|4); vce(9,0<<0|1<<4|2<<8);
	px=100<<8; pz=100<<8; yaw=0; nact=60; for (i=0;i<nact;++i) { ax[i]=(s32)(rnd()%2400)-1200; ay[i]=(s32)(rnd()%900)-200; az[i]=120+rnd()%1400; vx[i]=(s32)(rnd()%9)-4; vy[i]=(s32)(rnd()%5)-2; vz[i]=(s32)(rnd()%13)-6; timer[i]=rnd(); hit[i]=0; } }
static void flight(void) { u32 i,k; s32 d; yaw+=sn(step*4)>>6; px+=sn(yaw)*3; pz-=cs(yaw)*3;
	for (i=0;i<nact;++i) { timer[i]+=7; ax[i]+=vx[i]*2+(sn(timer[i])>>6); ay[i]+=vy[i]; az[i]+=vz[i]; d=az[i]+100; if (ax[i]>d) vx[i]=-1-(rnd()&3); if (ax[i]<-d) vx[i]=1+(rnd()&3); if (ay[i]>d>>1) vy[i]=-1-(rnd()&1); if (ay[i]<-(d>>2)) vy[i]=1+(rnd()&1); if (az[i]<130) vz[i]=2+(rnd()&3); if (az[i]>1500) vz[i]=-3-(rnd()&3);
		for (k=i+1;k<nact;++k) { d=az[i]-az[k]; if (d>60||d<-60) continue; d=ax[i]-ax[k]; if (d>70||d<-70) continue; d=ay[i]-ay[k]; if (d>50||d<-50||hit[i]||hit[k]) continue; d=vx[i]; vx[i]=vx[k]; vx[k]=d; d=vy[i]; vy[i]=vy[k]; vy[k]=d; hit[i]=hit[k]=20; fx=12; } if (hit[i]) --hit[i]; } }
static s32 key[MAX]; static u32 order[MAX];
static void sort(u32 n) { static const u8 GAP[4]={23,10,4,1}; u32 g,i,j; for (g=0;g<4;++g) { u32 h=GAP[g]; for (i=h;i<n;++i) { u32 o=order[i]; s32 k=key[o]; for (j=i;j>=h&&key[order[j-h]]>k;j-=h) order[j]=order[j-h]; order[j]=o; } } }
static void flight_out(void) { u32 i,l,n=0; s32 S=sn(yaw),C=cs(yaw); s16 (*t)[4]=land[flip];
	for (l=0;l<LINES;++l) { s32 q=(6200<<8)/(s32)(l+6),raw=HORIZON+l+40,s=q*149>>14,a=s*C>>8,c=s*S>>8,x=px+(q*S>>8),y=pz-(q*C>>8); x=(x&0x1FFFF)-0x10000; y=(y&0x1FFFF)-0x10000; t[l][0]=a; t[l][1]=x/raw; t[l][2]=c; t[l][3]=y/raw; }
	for (i=0;i<nact;++i) { key[i]=az[i]; order[i]=i; } sort(nact); spr_go();
	for (n=0;n<nact;++n) { s32 z,x,y,h; i=order[n]; z=az[i]; h=(s32)8200/z; x=128+ax[i]*110/z; y=100+ay[i]*110/z; thing(n&1,x,y+(h>>1),size_of(h),(SPRITES>>6)+(vx[i]>1?2:vx[i]<-1?0:1)*ALL,hit[i]&2?3:i&3,0); } hud(0); }
static void flight_show(void) { king_tab=land[flip]; king_line=22+HORIZON; king_n=LINES; king_ctl=(king_ctl&0xFF00)|2; king(0x40,2); flip^=1; king(0x32,yaw>>1&0x3FF); king(0x34,yaw&0x3FF); SHOW(0x1C00,0,0); }

/* RACE: a road that bends, every line shifted by an interrupt of the picture chip */
#define ROADTOP 128
static s32 pos,bend; static s16 lines[2][114][3]; static s32 off[112]; static u8 zl[112],ytab[256];
static void race_in(void) { u32 i,c; static const u16 m[16]={NOP,NOP,NOP,NOP,NOP,NOP,NOP,NOP,BAT(1),TCG(1,0),TCG(1,1),BAT(2),TCG(2,0),TCG(2,1),NOP,NOP}; sky_in(); micro(m); king(0x10,0x0AA0); king(0x12,2<<3|3<<6);
	vram_copy(0,TILES,ROAD_T,ROAD_T_n); vram_copy(0,0,ROAD_M,ROAD_M_n); vram_fill(0,2048,0x1100,2048); vdc(0,9,0x50); for (c=0;c<2;++c) { vram_copy(c,SPRITES,CAR_S,CAR_S_n); vram_copy(c,SPRITES+0x1000,TREE_S,TREE_S_n); } palette(0,PAL_A,256); palette(16*16,PAL_S,256);
	/* the road's two rows of colours take the place of ground and fog */ palette(16,PAL_ROAD,32); palette(64,((const u16*)PAL_A)+16,16); 
	kram(0,SKYM); { const u16* p=SKY_M; for (i=0;i<1024;++i) OUT(0x604,(p[i]&0xFFF)|0x4000); } kram(0,HILLM); { const u16* p=HILL_M; for (i=0;i<1024;++i) OUT(0x604,(p[i]&0xFFF)|0x4000); }
	vce(8,3<<4|2); vce(9,0<<4|1<<8);
	for (i=0;i<112;++i) zl[i]=3584/(i+4)>255?255:3584/(i+4); for (i=0;i<256;++i) { s32 y=i<4?111:1792/(s32)i-3; ytab[i]=y>111?111:y<0?0:y; }
	pos=0; bend=0; nact=62; for (i=0;i<nact;++i) { if (i<14) { kind[i]=0; ax[i]=(s32)(rnd()&63)-32; az[i]=i*36; vz[i]=3+(rnd()&3); } else { kind[i]=1; ax[i]=(i&1?1:-1)*(s32)(76+(rnd()&31)); az[i]=(i-14)*21; vz[i]=0; } vx[i]=0; hit[i]=0; timer[i]=rnd(); } }
static void race(void) { u32 i,k; s32 d; pos+=8; bend=(sn(pos>>1)+(sn(pos)>>1))>>2; for (i=0;i<14;++i) { az[i]=(az[i]+vz[i])&511; for (k=0;k<14;++k) if (k!=i) { d=(az[k]-az[i])&511; if (d<24) { d=ax[k]-ax[i]; if (d>-26&&d<26) { ax[i]+=d>0?-2:2; if (!hit[i]) { hit[i]=30; fx=9; } } } } if (ax[i]>46) ax[i]=46; if (ax[i]<-46) ax[i]=-46; if (hit[i]) --hit[i]; } }
static void race_out(void) { u32 i,n; s32 h=0,o=0; s16 (*t)[3]=lines[flip]; for (i=112;i--;) { h+=bend+(i<60?bend:0); o+=h>>9; off[i]=o>>3; t[i][0]=128-off[i]; t[i][1]=((zl[i]+(pos>>1))&16?128:0)+i-1; t[i][2]=64+ROADTOP+i; } t[112][0]=0; t[112][1]=256; t[112][2]=64+ROADTOP-1; /* as race_show sets them: the next picture may be the same one again */
	/* the chip counts its rows by itself: the row is set anew for each line */
	for (i=0;i<nact;++i) { key[i]=(az[i]-pos)&511; order[i]=i; } sort(nact); spr_go(); thing(1,128+(sn(step*12)>>5),236,0,SPRITES>>6,4,0);
	for (n=0;n<nact;++n) { s32 z,y,x,w; i=order[n]; z=key[i]; if (z<14) continue; y=ytab[z>>1]; if (y<2) continue; w=(y+3)*145/100; x=128+off[y]+ax[i]*w/60; if (kind[i]) x+=ax[i]*w/90; thing(n&1,x,ROADTOP+y,size_of((y+3)*(kind[i]?70:58)/100),(SPRITES>>6)+(kind[i]?64:0),kind[i]?8+(i>>2&1):5+i%3,kind[i]?i>>1&1:0); } hud(1); }
static void race_show(void) { road_tab=lines[flip]; vdc(0,6,64+ROADTOP-1); vdc(0,7,0); vdc(0,8,256); flip^=1; king(0x32,((pos>>4)+(bend>>5))&0x3FF); king(0x34,((pos>>3)+(bend>>3))&0x3FF); SHOW(0x1800,0,4); }

/* CROWD: 112 figures and 16 crystals in front of a film, with mist that lets the film through */
#define GRT 0x20000
#define GRM 0x2E000
#define FGM 0x2E800
#define FGT 0x24000
static void crowd_in(void) { u32 i,c; static const u16 m[16]={NOP,NOP,NOP,NOP,NOP,NOP,NOP,NOP,BAT(1),TCG(1,0),TCG(1,1),BAT(2),TCG(2,0),TCG(2,1),NOP,NOP};
	kram_copy(0,GRT,GROUND_T,GROUND_T_n); kram_fill(0,GRM,0x2000,4096); kram_copy(0,GRM+22*64,GROUND_M,GROUND_M_n); kram_copy(0,FGT,FOG_T,FOG_T_n); kram_fill(0,FGM,0x3000,2048); kram_copy(0,FGM+16*64,FOG_M,FOG_M_n); kram_copy(1,0,FILM,FILM_n);
	king(0x24,GRM>>10); king(0x25,GRT>>10); king(0x28,FGM>>10); king(0x29,FGT>>10); king(0x2D,0x98); king(0x2E,0x98); king(0x16,7); king(0x10,0x0AA0); king(0x12,2<<3|3<<6); king(0x0F,0x1100); micro(m);
	for (c=0;c<2;++c) vram_copy(c,SPRITES,CROWD_S,CROWD_S_n); palette(0,PAL_A,256); palette(256,PAL_S,256); vce(8,3<<4|4|0<<8); vce(9,1<<4|2<<8); vce(16,0x488); vce(17,0x488); vce(14,1<<8);
	OUT(0x200,0); OUT(0x202,0); OUT(0x204,1); OUT(0x206,0); kingw(0x41,0); king(0x42,6); king(0x43,15); king_ctl|=1; king(0x40,1);
	nact=112; for (i=0;i<nact;++i) { ax[i]=((s32)(rnd()%288)-32)<<4; ay[i]=(s32)(rnd()%150)<<4; vx[i]=(s32)(rnd()%60)-30; if (vx[i]>-6&&vx[i]<6) vx[i]=20; vy[i]=0; kind[i]=rnd()&3; timer[i]=rnd()&63; hit[i]=0; } }
static void crowd(void) { u32 i,k; s32 d; for (i=0;i<nact;++i) { ax[i]+=vx[i]; if (ax[i]<-32*16) ax[i]=256*16; if (ax[i]>256*16) ax[i]=-32*16; vy[i]+=6; ay[i]+=vy[i]; d=(176+(s32)kind[i]*8)<<4; if (ay[i]>d) { ay[i]=d; vy[i]=-(s32)(60+(rnd()&63)); } ++timer[i]; if (hit[i]) { --hit[i]; continue; }
		for (k=i+1;k<nact;++k) { d=ax[k]-ax[i]; if (d>280||d<-280) continue; d=ay[k]-ay[i]; if (d>280||d<-280||hit[k]) continue; d=vx[i]; vx[i]=vx[k]; vx[k]=d; vy[i]-=20; hit[i]=hit[k]=24; if (!(rnd()&7)) fx=6; break; } } }
static void crowd_out(void) { u32 i,t; spr_go(); for (i=0;i<16;++i) spr(i&1,(s32)((i*41+step*3)&511)-32,40+(sn(step*12+i*80)>>3)+(i&3)*12,(SPRITES>>6)+16+((step+i*5)>>2&3),14);
	for (t=4;t--;) for (i=t;i<nact;i+=4) spr(i>>2&1,ax[i]>>4,ay[i]>>4,(SPRITES>>6)+(hit[i]>16?1:timer[i]>>2&3)*4,(10+(i>>2&3))|W32|H32|(vx[i]<0?FLIP:0)); hud(2); }
static void crowd_show(void) { kingw(0x41,(step>>1&15)*(FILM_1/2)); king(0x32,step&0x3FF); king(0x33,0); king(0x34,(step*3)&0x3FF); king(0x35,(sn(step*6)>>5)&0x3FF); SHOW(0x5800,0,0); }

/* BATTLE: through a maze, drawn by the processor into a picture of 256 colours */
#define VIEW 176
#define RAYS 128
#define BUF 0x8000
static u8 screen[VIEW][256]; static u32 depth[RAYS];
#define wall(x,y) maze[((y)>>8<<4|(x)>>8)&255]
static s16 rayang[RAYS],fish[RAYS];
static void battle_in(void) { u32 k; static const u16 m[16]={CG(0,0),CG(0,1),CG(0,2),CG(0,3),NOP,NOP,NOP,NOP,NOP,NOP,NOP,NOP,NOP,NOP,NOP,NOP}; kram_fill(0,0,0x8080,0x10000); micro(m); king(0x10,3); king(0x20,0); king(0x21,0); king(0x22,0); king(0x23,0); king(0x2C,0x8888); king(0x12,1); vram_copy(0,SPRITES,ROBO_S,ROBO_S_n); vram_copy(1,SPRITES,ROBO_S,ROBO_S_n); palette(0,PAL_B,256); palette(256,PAL_S,256); vce(8,3<<4|4); vce(9,0);
	for (k=0;k<RAYS;++k) { rayang[k]=((s32)k*2-RAYS+1)*85/128; fish[k]=cs(rayang[k]); }
	px=0x180; pz=0x180; yaw=256; turn=0; nact=48; for (k=0;k<nact;++k) { hit[k]=timer[k]=0; vx[k]=vy[k]=0; kind[k]=0; if (k<20) { s32 x,y; do { x=rnd()&15; y=rnd()&15; } while (maze[y<<4|x]||x+y<5); ax[k]=x<<8|128; az[k]=y<<8|128; timer[k]=(rnd()&3)<<8; } } }
static u32 go(s32* x,s32* y,s32 a,u32 sh) { s32 m=70,dx=cs(a)>>sh,dy=sn(a)>>sh,n; u32 t=0; n=*x+dx+(dx>2?m:dx<-2?-m:0); if (wall(n,*y)) t=1; else *x+=dx; n=*y+dy+(dy>2?m:dy<-2?-m:0); if (wall(*x,n)) t=1; else *y+=dy; return t; }
static void battle(void) { u32 i,k; s32 d; if (turn) { --turn; yaw=(yaw+8)&1023; } else if (go(&px,&pz,yaw,3)) { yaw=(yaw+128)&0x300; turn=wall(px+sn(yaw),pz-cs(yaw))?32:96; if (!wall(px-sn(yaw),pz+cs(yaw))) turn=32; yaw&=0x300; }
	for (i=0;i<nact;++i) { if (i<20) { if (go(&ax[i],&az[i],timer[i],4)) timer[i]=(rnd()&3)<<8; if (hit[i]) { --hit[i]; continue; } d=ax[i]-px; if (d>700||d<-700) continue; d=az[i]-pz; if (d>700||d<-700) continue; hit[i]=50; fx=16; for (k=20;k<nact;++k) if (!timer[k]) { ax[k]=ax[i]; az[k]=az[i]; vx[k]=(s32)(rnd()&63)-32; vy[k]=(s32)(rnd()&63)-32; timer[k]=24+(rnd()&15); kind[k]=rnd()&63; if ((rnd()&255)<30) break; } }
		else if (timer[i]) { --timer[i]; ax[i]+=vx[i]; az[i]+=vy[i]; if (wall(ax[i],az[i])) { vx[i]=-vx[i]; vy[i]=-vy[i]; } } } }
static void column(u8* p,const u8* tex,s32 h,u32 dark) __attribute__((noinline));
static void column(u8* p,const u8* tex,s32 h,u32 dark) { s32 y,top,n; u32 u,st; s32 half=VIEW/2; st=(64u<<16)/(u32)h; if (h>VIEW) { top=0; n=VIEW; u=(h-VIEW)/2*st; } else { top=half-(h>>1); n=h; u=0; }
	for (y=0;y<top;++y) { u32 v=(32+15-(y*15/half))*0x101; *(u16*)p=v; p+=256; } for (y=n;y>0;--y) { u32 v=tex[u>>16]|dark; *(u16*)p=v|v<<8; u+=st; p+=256; } for (y=top+n;y<VIEW;++y) { u32 v=(48+(y-half)*15/half)*0x101; *(u16*)p=v; p+=256; } }
static void rays(void) { u32 r; for (r=0;r<RAYS;++r) { s32 a=yaw+rayang[r],dx=cs(a),dy=sn(a),mx=px>>8,my=pz>>8,sx,sy,side=0,d,u,w; u32 ix,iy,tx,ty; ix=dx?65536/(dx<0?-dx:dx):0x100000; iy=dy?65536/(dy<0?-dy:dy):0x100000; if (dx<0) { sx=-1; tx=(px&255)*ix>>8; } else { sx=1; tx=(256-(px&255))*ix>>8; } if (dy<0) { sy=-1; ty=(pz&255)*iy>>8; } else { sy=1; ty=(256-(pz&255))*iy>>8; }
		for (;;) { if (tx<ty) { d=tx; tx+=ix; mx+=sx; side=0; } else { d=ty; ty+=iy; my+=sy; side=1; } if ((w=maze[(my<<4|mx)&255])) break; }
		u=side?px+(d*dx>>8):pz+(d*dy>>8); u=(u&255)>>2; d=d*fish[r]>>8; if (d<24) d=24; depth[r]=d; column(screen[0]+r*2,(const u8*)WALLS+((w-1)<<12)+(u<<6),(150<<8)/d,side?64:0); } }
static void battle_out(void) { u32 i,j,n=0; s32 S=sn(yaw),C=cs(yaw); rays(); kram_copy(0,flip?BUF:0,screen,sizeof screen); spr_go();
	for (i=0;i<nact;++i) { s32 x,y,z; if (i>=20&&!timer[i]) continue; x=ax[i]-px; y=az[i]-pz; z=(x*C+y*S)>>8; if (z<60) continue; key[i]=z; vz[i]=(y*C-x*S)>>8; order[n++]=i; } sort(n);
	for (j=0;j<n;++j) { s32 z,x,h; i=order[j]; z=key[i]; x=128+vz[i]*116/z; if (x<0||x>255||depth[x>>1]+20<(u32)z) continue; if (i<20) { h=30000/z; thing(j&1,x,VIEW/2+(150<<7)/z,size_of(h),SPRITES>>6,hit[i]>40&&hit[i]&2?14:15,0); } else spr(j&1,x-8,VIEW/2-8+(s32)(32-(s32)kind[i])*180/z,(SPRITES>>6)+ALL,14); } hud(3); }
static void battle_show(void) { king(0x21,flip?BUF>>10:0); king(0x23,flip?BUF>>10:0); flip^=1; SHOW(0x400,0,0); }

/* ---- pages with letters: 64 by 32 signs of the second picture chip */
static void text(u32 x,u32 y,const char* t,u32 col) { vram(1,y*64+x); while (*t) OUT(0x504,(col<<12)|(0x100+*t++-32)); }
static void number(u32 x,u32 y,u32 v,u32 point) { char b[12]; u32 n=11,k=0; b[11]=0; do { b[--n]='0'+v%10; v/=10; if (++k==point) b[--n]='.'; } while (v||k<=point); text(x-(11-n),y,b+n,0); }
static void hex(u32 x,u32 y,u32 v) { char b[9]; u32 i=8; b[8]=0; while (i) { b[--i]="0123456789ABCDEF"[v&15]; v>>=4; } text(x,y,b,0); }
static void big(u32 y,const char* t,u32 col) { u32 r,i,n=0,x; while (t[n]) ++n; x=16-n; for (r=0;r<2;++r) { vram(1,(y+r)*64+x); for (i=0;i<n;++i) { u32 c=(col<<12)|(0x100+131+(t[i]-32)*4+r*2); OUT(0x504,c); OUT(0x504,c+1); } } }
static void page(void) { u32 i; static const u8 C[6]={1,3,4,5,7,8}; const u16* p=PAL_A; blank(); vram_fill(1,0,0x100,2048); vram_copy(1,TILES,LETTERS,LETTERS_n); for (i=0;i<6;++i) { vce(1,i*16); vce(2,p[2]); vce(1,i*16+1); vce(2,p[C[i]]); vce(1,i*16+2); vce(2,p[2]); } }
static void show_page(void) { u32 q=now(); while (now()==q); vce(8,1); vce(4,0); vdc(0,5,8); vdc(1,5,0x80); vce(0,0x101); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"}; static u32 check,fps[4],low[4];
static void scene(u32 n) { u32 start=now(),from,last,worst=SECOND[n],i=0,t,f; blank(); rs=n*7919+1; step=0; flip=0; fx=0; vce(4,128<<8); vce(5,0); vce(6,0); vce(7,0); if (n==0) flight_in(); else if (n==1) race_in(); else if (n==2) crowd_in(); else battle_in(); hud_in(n);
	while (now()-start<SETUP); from=last=now(); start=PART<0?start:last-SETUP; for (;step<STEPS[n];++step) { if (n==0) { flight(); sound(); flight_out(); } else if (n==1) { race(); sound(); race_out(); } else if (n==2) { crowd(); sound(); crowd_out(); } else { battle(); sound(); battle_out(); }
		spr_end(); if (now()-last<TICKS[n]) while (now()-last<TICKS[n]); else { t=now(); while (now()==t); } last=now(); if (n==0) flight_show(); else if (n==1) race_show(); else if (n==2) crowd_show(); else battle_show(); if (++i==SECOND[n]) { t=last-from; f=60*SECOND[n]/(t?t:1); if (step>30&&f<worst) worst=f; from=last; i=0; } }
	t=now()-start-SETUP; fps[n]=(u32)STEPS[n]*600/t; if (fps[n]>SECOND[n]*10u) fps[n]=SECOND[n]*10u; low[n]=worst; for (i=0;i<nact;++i) { check=(check<<5|check>>27)^(u32)ax[i]; check=check*31+(u32)ay[i]+(u32)az[i]; check=(check<<7|check>>25)+(u32)vx[i]+timer[i]; } check+=px; check^=(u32)pz<<8;
	while (now()-start<SLOT); }
static void title(void) { page(); big(3,"PC-FX",1); big(6,"BENCHMARK",1); text(2,11,"FOUR SCENES, 10 SECONDS",0); text(2,13,"EACH. IT PLAYS BY ITSELF,",0); text(2,15,"NOTHING TO PRESS.",0); text(2,18,"TAKE THE TIME WITH A WATCH",2); text(2,20,"FROM THE FIRST SCENE TO THE",2); text(2,22,"RESULTS.",2); text(2,26,"VERSION",3); number(11,26,VERSION,0); show_page(); }
static void result(void) { u32 i; sound_off(); page(); big(2,"RESULTS",1); text(2,6,"SCENE     GAME FPS  LOWEST",3); for (i=0;i<4;++i) { text(2,8+i*2,NAME[i],0); number(20,8+i*2,fps[i],1); number(28,8+i*2,low[i],0); } text(2,16,"SCORE = 42000 / SECONDS FROM",2); text(2,18,"THE FIRST SCENE TO THIS PAGE",2); text(2,21,"SAME RUN CHECK",0); hex(17,21,check); text(2,23,check==EXPECT?"AS IT SHOULD BE":"DIFFERENT FROM VERSION 1!",check==EXPECT?5:4); text(2,26,"VERSION",3); number(11,26,VERSION,0); show_page(); for (;;); }
static void start(void) { u32 c; irq_on(); OUT(0x600,1); OUT(0x604,0x80); OUT(0x604,0); for (c=0;c<2;++c) { vdc(c,5,0); vdc(c,9,0x10); vdc(c,10,0x0202); vdc(c,11,0x031F); vdc(c,12,0x1102); vdc(c,13,239); vdc(c,14,3); vdc(c,15,0x10); vdc(c,0x13,SAT); vdc(c,6,0); vdc(c,7,0); vdc(c,8,0); } vdc(0,5,8); king(0x0F,0x1100); king(0x61,0); }
/* the picture chips' memory holds anything after power-on: signs without a drawing have to be empty */
int main(void) { u32 i; start(); vram_fill(0,0,0,0x10000); vram_fill(1,0,0,0x10000); blank(); sound_on(); title(); i=now(); if (PART>=0) for (;;) scene(PART); while (now()-i<240); for (i=0;i<4;++i) scene(i); result(); return 0; }
