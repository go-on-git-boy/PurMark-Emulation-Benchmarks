/* FM Towns Benchmark: four scenes that always play the same, for the Fujitsu FM Towns with 2 MB. It uses the hardware only, never the system's ROM */
#ifndef PART
#define PART -1
#endif
#define VERSION 1
#define EXPECT 0x458D03FBu
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned int u32; typedef int s32;
#include "assets.h"
#include "disc.h"
static const u16 STEPS[4]={75,200,300,100}; static const u8 TICKS[4]={8,3,2,6},GROUP[4]={15,20,30,10}; /* the slowest second, for the first scene two seconds, is on the last page too */
#define SLOT 660
#define SETUP 58
static inline void out(u32 p,u32 v) { asm volatile("outb %b0,%w1"::"a"(v),"d"(p)); }
static inline void outw(u32 p,u32 v) { asm volatile("outw %w0,%w1"::"a"(v),"d"(p)); }
static inline u32 in(u32 p) { u8 v; asm volatile("inb %w1,%0":"=a"(v):"d"(p)); return v; }
static inline void copy(void* d,const void* s,u32 n) { asm volatile("rep movsl":"+D"(d),"+S"(s),"+c"(n)::"memory"); }
static inline void fill(void* d,u32 v,u32 n) { asm volatile("rep stosl":"+D"(d),"+c"(n):"a"(v):"memory"); }
/* the machines with a 386SX (UX, UG, Marty) have the same parts below 16 MB */
static u8 *VRAM=(u8*)0x80000000,*SPRITES=(u8*)0x81000000; static volatile u8* WAVERAM=(u8*)0xC2200000;
static void find_parts(void) { if ((in(0x30)&7)==3) { VRAM=(u8*)0xA00000; SPRITES=(u8*)0xC00000; WAVERAM=(u8*)0xF80000; } }
#define sn(a) ((s32)SINE[(a)&1023])
#define cs(a) ((s32)SINE[((a)+256)&1023])
static u32 rs; static u32 rnd(void) { rs=rs*1664525+1013904223; return rs>>16&0x7FFF; }
static volatile u32 tick; static u32 now(void) { return tick; }

/* ---- picture: two layers of 256 by 240 with 32768 colours; the sprite chip draws into the front one */
static const u16 CRTC[32]={0x74,0x530,0,0,0x617,6,12,0x12,0x20B,0xE7,0x5E7,0xE7,0x5E7,0x2A,0x20A,0x2A,0x20A,0,0xE7,0,0x80,0,0xE7,0,0x80,0,0,0x0404,0x8035,1,0,0x192};
static void crtc(u32 r,u32 v) { out(0x440,r); outw(0x442,v); }
static volatile u32 flip_wanted; static u32 flip_to; static u32 back; /* the half of the rear layer that isn't shown */
static void layers(u32 on) { out(0xFDA0,on); }
static void video_on(void) { u32 i; layers(0); for (i=0;i<32;++i) if (i!=30&&i!=28) crtc(i,CRTC[i]); crtc(28,CRTC[28]); out(0x448,0); out(0x44A,0x1F); out(0x448,1); out(0x44A,1); for (i=0;i<2;++i) { out(0x458,i); outw(0x45A,0xFFFF); } out(0xFF81,0x0F); out(0xFF82,0x27); out(0xFF83,0); }
static void wide(u32 on) { crtc(20,on?0x100:0x80); crtc(28,on?0x8025:0x8035); crtc(17,0); }

/* ---- sprites: the list is made here and copied while the chip rests. The chip starts at the list's lowest place and later ones lie on top */
static u32 list[1024][2],list_at; static u32 drawn;
#define MOST 590
static void spr_reg(u32 r,u32 v) { out(0x450,r); out(0x452,v); }
static void spr(s32 x,s32 y,u32 pattern,u32 flags,u32 pal) { if (list_at<1024-MOST||x<=-16||x>=256||y<=-16||y>=240) return; u32* p=list[--list_at]; p[0]=(x&511)|(y&511)<<16; p[1]=pattern|flags|(0x8000u|256|pal)<<16; }
#define FLIP 0x2000
static const u8 LARGE[8]={64,48,36,27,20,15,11,8};
static u32 size_of(u32 h) { u32 s=0; while (s<7&&LARGE[s]*8>h*9) ++s; return s; }
/* a thing in one of its 8 sizes, standing on y in the middle of x */
static void thing(s32 x,s32 y,u32 s,u32 base,u32 set,u32 pal,u32 flip) { u32 m=MASK[set*8+s],n=(LARGE[s]+15)>>4,i,j; base+=PLACE[s]; x-=n*8; y-=n*16; for (j=0;j<n;++j) for (i=0;i<n;++i,++base,m>>=1) if (m&1) spr(x+(flip?n-1-i:i)*16,y+j*16,base,flip?FLIP:0,pal); }
static void figure(s32 x,s32 y,u32 p,u32 pal,u32 flip) { u32 f=flip?FLIP:0; spr(x+(flip?16:0),y,p,f,pal); spr(x+(flip?0:16),y,p+1,f,pal); spr(x+(flip?16:0),y+16,p+2,f,pal); spr(x+(flip?0:16),y+16,p+3,f,pal); }
/* the chip reads the list far slower than it's written here: should it start in the middle, it still sees new places only */
static void sprites_send(void) { u32 n; while (in(0x44C)&2); if (list_at==1024) list[--list_at][0]=300<<16; n=1024-list_at; drawn+=n; copy(SPRITES+list_at*8,list[list_at],n*2); spr_reg(0,list_at); spr_reg(1,0x80|list_at>>8); }
static void sprites_off(void) { spr_reg(1,3); while (in(0x44C)&2); }

/* ---- sound: a tune on the FM chip, pads and drums on the sample chip, for the race a tune from the disc */
static volatile u32 fx,music; static u32 beat,echo;
static void fm(u32 r,u32 v) { u32 n=500; while (in(0x4D8)&0x80&&--n); out(0x4D8,r); n=500; while (in(0x4D8)&0x80&&--n); out(0x4DA,v); }
static void fm2(u32 r,u32 v) { u32 n=500; while (in(0x4D8)&0x80&&--n); out(0x4DC,r); n=500; while (in(0x4D8)&0x80&&--n); out(0x4DE,v); }
static void fmc(u32 c,u32 r,u32 v) { if (c<3) fm(r+c,v); else fm2(r+c-3,v); }
static const u8 VOICE[4][26]={ /* algorithm and feedback, sides, then for each operator: multiple, loudness, attack, decay, second decay, level and release */
 {0x2C,0xC0, 0x31,0x24,0x1F,0x0E,0x06,0x27, 0x01,0x14,0x1F,0x0C,0x05,0x27, 0x32,0x28,0x1F,0x0E,0x06,0x27, 0x71,0x16,0x1F,0x0C,0x05,0x27},
 {0x3A,0x80, 0x02,0x26,0x1F,0x10,0x08,0x36, 0x04,0x30,0x1F,0x12,0x08,0x36, 0x01,0x2A,0x1F,0x10,0x08,0x36, 0x02,0x1C,0x1F,0x0E,0x07,0x37},
 {0x30,0xC0, 0x01,0x1A,0x1F,0x0C,0x02,0x16, 0x00,0x20,0x1F,0x0A,0x02,0x16, 0x03,0x2C,0x1F,0x0C,0x02,0x16, 0x01,0x0E,0x1F,0x08,0x03,0x17},
 {0x04,0x40, 0x0E,0x28,0x1F,0x14,0x0A,0x48, 0x02,0x1C,0x1F,0x12,0x0A,0x48, 0x07,0x30,0x1F,0x14,0x0A,0x48, 0x04,0x20,0x1F,0x12,0x0A,0x48}};
static const u8 USES[6]={0,1,2,3,1,2};
static void key(u32 c,u32 on) { fm(0x28,(on?0xF0:0)|(c<3?c:c+1)); }
static void play(u32 c,u32 f) { key(c,0); fmc(c,0xA4,f>>8); fmc(c,0xA0,f&255); key(c,1); }
static u32 pcm_off=0xFF;
static void pcm(u32 c) { out(0x4F7,0xC0|c); }
static void pcm_voice(u32 c,u32 start,u32 loop,u32 step,u32 loud,u32 sides) { pcm(c); out(0x4F0,loud); out(0x4F1,sides); out(0x4F2,step&255); out(0x4F3,step>>8); out(0x4F4,loop&255); out(0x4F5,loop>>8); out(0x4F6,start); }
static void hit_drum(u32 c,u32 start,u32 loop,u32 step,u32 loud,u32 sides) { out(0x4F8,pcm_off|=1<<c); pcm_voice(c,start,loop,step,loud,sides); out(0x4F8,pcm_off&=~(1<<c)); }
static void sound_on(void) { u32 i,c,o; static const u8 OP[4]={0,8,4,12}; const u8* v; out(0x4D5,3); out(0x4EC,0x40); out(0x4E2,0x3F); out(0x4E3,0x0C); out(0x4E3,0x0D); out(0x4EA,0);
	out(0x4F8,0xFF); for (i=0;i<65536;++i) { if (!(i&4095)) out(0x4F7,i>>12); WAVERAM[i&4095]=i<WAVE_n?WAVE[i]:0x80; } for (i=0;i<8;++i) { pcm(i); out(0x4F0,0); }
	fm(0x22,0x0A); fm(0x27,0); fm(0x2B,0); for (c=0;c<6;++c) { key(c,0); v=VOICE[USES[c]]; fmc(c,0xB0,v[0]); fmc(c,0xB4,(c==4?0x40:v[1])|(c<2?2:0)); for (o=0;o<4;++o) for (i=0;i<6;++i) fmc(c,0x30+i*16+OP[o],v[2+o*6+i]); for (o=0;o<4;++o) fmc(c,0x90+OP[o],0); }
	for (i=0;i<4;++i) hit_drum(4+i,W_PAD,W_PAD_L,2048,0,i&1?0x3F:0xF3); beat=0; music=1; }
static void sound(void) { u32 s=beat>>3&31,t=beat&7,i,f; static const u8 V[4]={2,1,3,0};
	if (fx) { if (fx>1) hit_drum(3,W_BOOM,W_BOOM_L,1500+(fx&3)*300,fx>8?230:150,fx&1?0xF8:0x8F); fx=0; }
	if (music) { if (!t) { f=TUNE[s]; if (music==1) { play(0,f); play(3,f+0x800); play(4,echo); echo=f; if (!(s&1)) { play(2,BASS[s>>2]+0x800); play(5,BASS[s>>2]); } }
			if (!(s&7)) for (i=0;i<4;++i) { pcm(4+i); f=i<3?PADS[(s>>3)*3+i]:PADS[(s>>3)*3]/2; out(0x4F2,f&255); out(0x4F3,f>>8); }
			if (!(s&3)) hit_drum(0,W_KICK,W_KICK_L,2048,220,0xFF); if ((s&3)==2) hit_drum(1,W_SNARE,W_SNARE_L,2048,170,0xFF); hit_drum(2,W_HAT,W_HAT_L,s&1?2600:2048,s&1?70:110,s&1?0x5C:0xC5); }
		if (t==4&&music==1) { play(1,TUNE[(s+3)&31]); }
		i=beat&63; pcm(4+(beat&3)); out(0x4F0,music==1?(i<8?20+i*5:60-(i>>1)-V[beat&3]):0); }
	++beat; }
static void sound_off(void) { u32 i; music=0; for (i=0;i<6;++i) key(i,0); out(0x4F8,pcm_off=0xFF); }
/* the tune on the disc: track 2 */
static void cd_command(u32 op,u32 a,u32 b) { u32 i,n=200000; while (!(in(0x4C0)&1)&&--n); for (i=0;i<8;++i) out(0x4C4,i<3?a>>(16-i*8):i<6?b>>(40-i*8):0); out(0x4C2,op); }

void picture_begins(void) { out(0x5CA,0); if (flip_wanted) { crtc(17,flip_to); flip_wanted=0; } ++tick; sound(); out(0x10,0x20); out(0,0x20); }
extern void irq_picture(void),irq_other(void); static u32 idt[256][2];
static void irq_on(void) { u32 i; static struct { u16 n; u32 at; } __attribute__((packed)) r; for (i=0;i<256;++i) { u32 a=(u32)(i==0x4B?irq_picture:irq_other); idt[i][0]=8<<16|(a&0xFFFF); idt[i][1]=(a&0xFFFF0000)|0x8E00; } r.n=2047; r.at=(u32)idt; asm volatile("lidt %0"::"m"(r));
	out(0,0x19); out(2,0x40); out(2,0x80); out(2,0x0D); out(0x10,0x19); out(0x12,0x48); out(0x12,0x87); out(0x12,0x09); out(2,0x7F); out(0x12,0xF7); out(0x60,0); out(0x604,0); out(0x5CA,0); asm volatile("sti"); }

/* ---- the players */
#define MAX 160
static s32 ax[MAX],ay[MAX],az[MAX],vx[MAX],vy[MAX],vz[MAX]; static u32 kind[MAX],timer[MAX],hit[MAX],nact; static s32 px,pz,yaw; static u32 step,turn;
static s32 depth_of[MAX]; static u32 order[MAX];
static void sort(u32 n) { static const u8 GAP[4]={23,10,4,1}; u32 g,i,j; for (g=0;g<4;++g) { u32 h=GAP[g]; for (i=h;i<n;++i) { u32 o=order[i]; s32 k=depth_of[o]; for (j=i;j>=h&&depth_of[order[j-h]]>k;j-=h) order[j]=order[j-h]; order[j]=o; } } }
static void hud(u32 n) { u32 i; for (i=0;i<4;++i) spr(8+i*16,216,NAMES+n*4+i,0,13); for (i=0;i<10;++i) spr(160+i*8,216,BAR+(step*TICKS[n]>=i*60),0,13); }
/* memory that each scene uses in its own way */
union { struct { u16 map[65536],sky[112][768]; } a; struct { u16 sky[128][768]; u16 road[2][112][512]; } b; struct { u32 wall[8][64]; u32 room[176]; } c; } M;

/* FLIGHT: over mountains and lakes, drawn by the processor from a map of heights */
#define HORIZON 84
#define VIEW 208
#define FAR 54
u32 inv[FAR],land_light[8*64],land_from,land_step,land_to,land_top; s32 land_height; extern void land_column(void); static s32 cam;
static s32 ground(s32 x,s32 y) { return M.a.map[(y>>8&255)<<8|(x>>8&255)]>>8; }
static void flight_in(void) { u32 i,x,y,z=16; for (y=0;y<112;++y) for (x=0;x<768;++x) { u32 c=SKY_P[y*512+(x&511)]; M.a.sky[y][x]=SKY_C[c<10?c:9]; } copy(M.a.map,LAND,32768); for (i=0;i<512;++i) land_light[i]=LAND_C[i]*0x10001u;
	for (i=0;i<FAR;++i) { inv[i]=(128u<<16)/z; z+=i<10?8:i<26?16:i<42?32:64; } px=40<<8; pz=200<<8; yaw=0; cam=150; back=0x20000;
	nact=48; for (i=0;i<nact;++i) { ax[i]=(s32)(rnd()%2400)-1200; ay[i]=(s32)(rnd()%500)-300; az[i]=120+rnd()%1400; vx[i]=(s32)(rnd()%9)-4; vy[i]=(s32)(rnd()%5)-2; vz[i]=(s32)(rnd()%13)-6; timer[i]=rnd(); hit[i]=0; } }
static void flight(void) { u32 i,k; s32 d,r; for (r=0;r<4;++r) { yaw+=sn((step*4+r)*4)>>6; px+=sn(yaw)*3/2; pz-=cs(yaw)*3/2; } d=ground(px,pz); for (k=1;k<5;++k) { r=ground(px+sn(yaw)*8*k,pz-cs(yaw)*8*k); if (r>d) d=r; } d+=60; cam+=(d-cam)/4;
	for (i=0;i<nact;++i) { timer[i]+=14; ax[i]+=vx[i]*4+(sn(timer[i])>>5); ay[i]+=vy[i]*2; az[i]+=vz[i]*2; d=az[i]+100; if (ax[i]>d) vx[i]=-1-(rnd()&3); if (ax[i]<-d) vx[i]=1+(rnd()&3); if (ay[i]>d>>3) vy[i]=-1-(rnd()&1); if (ay[i]<-(d>>1)) vy[i]=1+(rnd()&1); if (az[i]<130) vz[i]=2+(rnd()&3); if (az[i]>1500) vz[i]=-3-(rnd()&3);
		for (k=i+1;k<nact;++k) { d=az[i]-az[k]; if (d>60||d<-60) continue; d=ax[i]-ax[k]; if (d>70||d<-70) continue; d=ay[i]-ay[k]; if (d>50||d<-50||hit[i]||hit[k]) continue; d=vx[i]; vx[i]=vx[k]; vx[k]=d; d=vy[i]; vy[i]=vy[k]; vy[k]=d; hit[i]=hit[k]=10; fx=12; } if (hit[i]) --hit[i]; } }
static void landscape(void) { static u32 tops[128]; s32 c,S=sn(yaw),C=cs(yaw); u32 low=VIEW,high=0,y,x0=(yaw>>1&255)*2; u8* p=VRAM+back; land_height=cam;
	for (c=0;c<128;++c) { s32 q=c*2-127,dx=S+(C*q>>7),dy=-C+(S*q>>7); land_from=(u32)(pz+dy*2)<<16|((px+dx*2)&0xFFFF); land_step=((u32)dy<<16)+(u32)dx; land_to=(u32)p+c*4+VIEW*512; land_column(); tops[c]=land_top; if (land_top<low) low=land_top; if (land_top>high) high=land_top; }
	if (low>112) low=112; for (y=0;y<low;++y,p+=512) copy(p,M.a.sky[y]+x0,128); for (;y<high;++y,p+=512) { const u32* k=(const u32*)(M.a.sky[y>111?111:y]+x0); u32* d=(u32*)p; const u32* t=tops; for (c=128;c;--c,++d,++k) if (*t++>y) *d=*k; } }
static void flight_out(void) { u32 i,n; landscape(); for (i=0;i<nact;++i) { depth_of[i]=az[i]; order[i]=i; } sort(nact); hud(0);
	for (n=0;n<nact;++n) { s32 z,x,y,h; i=order[n]; z=az[i]; h=(s32)8200/z; x=128+ax[i]*110/z; y=HORIZON+ay[i]*110/z; { u32 b=vx[i]>1?2:vx[i]<-1?0:1; thing(x,y+(h>>1),size_of(h),SHIP+b*SHIP_ALL,SHIP_SET+b,hit[i]&2?3:i&3,0); } } }

/* RACE: a road that bends, line after line copied by the processor */
#define ROADTOP 128
#define CARS 18
static s32 pos,bend; static s16 off[112]; static u8 zl[112],ytab[256];
static void race_in(void) { u32 i,x,y; back=0x20000; for (y=0;y<128;++y) for (x=0;x<768;++x) M.b.sky[y][x]=SKY_C[SKY_P[y*512+(x&511)]]; for (i=0;i<2;++i) for (y=0;y<112;++y) for (x=0;x<512;++x) M.b.road[i][y][x]=ROAD_C[i*16+ROAD_P[y*512+x]];
	for (i=0;i<112;++i) zl[i]=3584/(i+4)>255?255:3584/(i+4); for (i=0;i<256;++i) { s32 y=i<4?111:1792/(s32)i-3; ytab[i]=y>111?111:y<0?0:y; }
	pos=0; bend=0; nact=CARS+64; for (i=0;i<nact;++i) { if (i<CARS) { kind[i]=0; ax[i]=(s32)(rnd()&63)-32; az[i]=i*28; vz[i]=5+(rnd()&3); } else { kind[i]=1; ax[i]=(i&1?1:-1)*(s32)(76+(rnd()&63)); az[i]=(i-CARS)*8; vz[i]=0; } vx[i]=0; hit[i]=0; timer[i]=rnd(); } }
static void race(void) { u32 i,k; s32 d; pos+=12; bend=(sn(pos>>1)+(sn(pos)>>1))>>2; for (i=0;i<CARS;++i) { az[i]=(az[i]+vz[i])&511; for (k=0;k<CARS;++k) if (k!=i) { d=(az[k]-az[i])&511; if (d<24) { d=ax[k]-ax[i]; if (d>-26&&d<26) { ax[i]+=d>0?-3:3; if (!hit[i]) { hit[i]=20; fx=7; } } } } if (ax[i]>46) ax[i]=46; if (ax[i]<-46) ax[i]=-46; if (hit[i]) --hit[i]; } }
static void race_out(void) { u32 i,n; s32 h=0,o=0; u8* p=VRAM+back; u32 far_x=((pos>>4)+(bend>>5))&510,near_x=((pos>>3)+(bend>>3))&510;
	for (i=112;i--;) { h+=bend+(i<60?bend:0); o+=h>>9; off[i]=o>>3; } for (i=0;i<128;++i,p+=512) copy(p,M.b.sky[i]+(i<80?far_x:near_x),128); for (i=0;i<112;++i,p+=512) { s32 x=128-off[i]; if (x<0) x=0; if (x>256) x=256; copy(p,M.b.road[(zl[i]+(pos>>1))>>4&1][i]+(x&~1),128); }
	for (i=0;i<nact;++i) { depth_of[i]=(az[i]-pos)&511; order[i]=i; } sort(nact); hud(1); thing(128+(sn(step*18)>>5),236,0,CAR,CAR_SET,4,0);
	for (n=0;n<nact;++n) { s32 z,y,x,w; i=order[n]; z=depth_of[i]; if (z<14) continue; y=ytab[z>>1]; if (y<2) continue; w=(y+3)*145/100; x=128+off[y]+ax[i]*w/60; if (kind[i]) x+=ax[i]*w/90; thing(x,ROADTOP+y,size_of((y+3)*(kind[i]?70:58)/100),kind[i]?TREE:CAR,kind[i]?TREE_SET:CAR_SET,kind[i]?8+(i>>2&1):5+i%3,kind[i]?i>>1&1:0); } }

/* CROWD: as many sprites as the chip can draw in the time, in front of a garden of 512 by 256 points that glides both ways */
#define FIGURES 98
static void crowd_in(void) { u32 i; u16* p=(u16*)VRAM; for (i=0;i<65536;++i) { u32 v=GARDEN_P[i]; *(u32*)p=GARDEN_C[v&15]|(u32)GARDEN_C[v>>4]<<16; p+=2; } wide(1);
	nact=FIGURES; for (i=0;i<nact;++i) { ax[i]=((s32)(rnd()%288)-32)<<4; ay[i]=(s32)(rnd()%150)<<4; vx[i]=(s32)(rnd()%60)-30; if (vx[i]>-6&&vx[i]<6) vx[i]=20; vy[i]=0; kind[i]=rnd()&3; timer[i]=rnd()&63; hit[i]=0; } }
static void crowd(void) { u32 i,k; s32 d; for (i=0;i<nact;++i) { ax[i]+=vx[i]; if (ax[i]<-32*16) ax[i]=256*16; if (ax[i]>256*16) ax[i]=-32*16; vy[i]+=6; ay[i]+=vy[i]; d=(176+(s32)kind[i]*8)<<4; if (ay[i]>d) { ay[i]=d; vy[i]=-(s32)(60+(rnd()&63)); } ++timer[i]; if (hit[i]) { --hit[i]; continue; }
		for (k=i+1;k<nact;++k) { d=ax[k]-ax[i]; if (d>280||d<-280) continue; d=ay[k]-ay[i]; if (d>280||d<-280||hit[k]) continue; d=vx[i]; vx[i]=vx[k]; vx[k]=d; vy[i]-=20; hit[i]=hit[k]=24; if (!(rnd()&7)) fx=6; break; } } }
static void crowd_out(void) { u32 i; s32 t; hud(2); for (i=0;i<16;++i) spr((s32)((i*41+step*3)&511)-32,40+(sn(step*12+i*80)>>3)+(i&3)*12,CRYSTAL+((step+i*5)>>2&3),0,14);
	for (t=3;t>=0;--t) for (i=0;i<nact;++i) if (kind[i]==(u32)t) figure(ax[i]>>4,ay[i]>>4,FIGURE+(hit[i]>16?1:timer[i]>>2&3)*4,10+(i>>2&3),vx[i]<0); }

/* BATTLE: through a maze, drawn by the processor */
#define ROOM 192
#define RAYS 128
#define ROBOTS 34
static u32 depth[RAYS]; static s16 rayang[RAYS],fish[RAYS];
#define wall(x,y) MAZE[((y)>>8<<4|(x)>>8)&255]
static void battle_in(void) { u32 k; back=0x20000; for (k=0;k<512;++k) M.c.wall[k>>6][k&63]=WALL_C[k]*0x10001u; for (k=0;k<ROOM;++k) M.c.room[k]=ROOM_C[k]*0x10001u;
	for (k=0;k<RAYS;++k) { rayang[k]=((s32)k*2-RAYS+1)*85/128; fish[k]=cs(rayang[k]); }
	px=0x180; pz=0x180; yaw=256; turn=0; nact=ROBOTS+30; for (k=0;k<nact;++k) { hit[k]=timer[k]=0; vx[k]=vy[k]=0; kind[k]=0; if (k<ROBOTS) { s32 x,y; do { x=rnd()&15; y=rnd()&15; } while (MAZE[y<<4|x]||x+y<5); ax[k]=x<<8|128; az[k]=y<<8|128; timer[k]=(rnd()&3)<<8; } } }
static u32 go(s32* x,s32* y,s32 a,u32 sh) { s32 m=70,dx=cs(a)>>sh,dy=sn(a)>>sh,n; u32 t=0; n=*x+dx+(dx>2?m:dx<-2?-m:0); if (wall(n,*y)) t=1; else *x+=dx; n=*y+dy+(dy>2?m:dy<-2?-m:0); if (wall(*x,n)) t=1; else *y+=dy; return t; }
static void battle(void) { u32 i,k; s32 d; if (turn) { --turn; yaw=(yaw+24)&1023; if (!turn) yaw=(yaw+32)&0x300; } else if (go(&px,&pz,yaw,2)) { yaw=(yaw+128)&0x300; turn=wall(px+sn(yaw),pz-cs(yaw))?11:32; if (!wall(px-sn(yaw),pz+cs(yaw))) turn=11; yaw&=0x300; }
	for (i=0;i<nact;++i) { if (i<ROBOTS) { if (go(&ax[i],&az[i],timer[i],3)) timer[i]=(rnd()&3)<<8; if (hit[i]) { --hit[i]; continue; } d=ax[i]-px; if (d>700||d<-700) continue; d=az[i]-pz; if (d>700||d<-700) continue; hit[i]=25; fx=16; for (k=ROBOTS;k<nact;++k) if (!timer[k]) { ax[k]=ax[i]; az[k]=az[i]; vx[k]=(s32)(rnd()&127)-64; vy[k]=(s32)(rnd()&127)-64; timer[k]=12+(rnd()&7); kind[k]=rnd()&63; if ((rnd()&255)<30) break; } }
		else if (timer[i]) { --timer[i]; ax[i]+=vx[i]; az[i]+=vy[i]; if (wall(ax[i],az[i])) { vx[i]=-vx[i]; vy[i]=-vy[i]; } } } }
extern void wall_column(u8* to,const u8* tex,const u32* light,s32 n,u32 from,u32 st);
static void battle_out(void) { static struct { const u8* tex; s32 h; const u32* light; } cols[RAYS]; s32 small=ROOM; u8* to=VRAM+back+8*512; u32 i,j,n=0,r; s32 S=sn(yaw),C=cs(yaw); for (r=0;r<RAYS;++r) { s32 a=yaw+rayang[r],dx=cs(a),dy=sn(a),mx=px>>8,my=pz>>8,sx,sy,side=0,d,u,w; u32 ix,iy,tx,ty; ix=dx?65536/(dx<0?-dx:dx):0x100000; iy=dy?65536/(dy<0?-dy:dy):0x100000; if (dx<0) { sx=-1; tx=(px&255)*ix>>8; } else { sx=1; tx=(256-(px&255))*ix>>8; } if (dy<0) { sy=-1; ty=(pz&255)*iy>>8; } else { sy=1; ty=(256-(pz&255))*iy>>8; }
		for (;;) { if (tx<ty) { d=tx; tx+=ix; mx+=sx; side=0; } else { d=ty; ty+=iy; my+=sy; side=1; } if ((w=MAZE[(my<<4|mx)&255])) break; }
		u=side?px+(d*dx>>8):pz+(d*dy>>8); u=(u&255)>>2; d=d*fish[r]>>8; if (d<24) d=24; depth[r]=d; a=(d>>9)+side*2; cols[r].tex=WALLS+((w-1)<<12)+(u<<6); cols[r].h=(150<<8)/d; cols[r].light=M.c.wall[a>7?7:a]; if (cols[r].h<small) small=cols[r].h; }
	/* ceiling and floor first, as far as a wall may leave them free, then the walls */ for (i=0;i<ROOM;++i) if ((s32)i<=(ROOM-small)>>1||(s32)i>=(ROOM+small)>>1) fill(to+i*512,M.c.room[i],128);
	for (r=0;r<RAYS;++r) { s32 h=cols[r].h; u32 st=(64u<<16)/(u32)h; if (h>ROOM) wall_column(to+r*4,cols[r].tex,cols[r].light,ROOM,(u32)(h-ROOM)/2*st,st); else wall_column(to+r*4+((ROOM-h)>>1)*512,cols[r].tex,cols[r].light,h,0,st); }
	for (i=0;i<nact;++i) { s32 x,y,z; if (i>=ROBOTS&&!timer[i]) continue; x=ax[i]-px; y=az[i]-pz; z=(x*C+y*S)>>8; if (z<60) continue; depth_of[i]=z; vz[i]=(y*C-x*S)>>8; order[n++]=i; } sort(n); hud(3);
	for (j=0;j<n;++j) { s32 z,x,h; i=order[j]; z=depth_of[i]; x=128+vz[i]*116/z; if (x<0||x>255||depth[x>>1]+20<(u32)z) continue; if (i<ROBOTS) { h=30000/z; r=hit[i]>20&&hit[i]&2; thing(x,8+ROOM/2+(150<<7)/z,size_of(h),ROBOT+(r?ROBOT_ALL:0),ROBOT_SET+(r?1:0),15,0); } else spr(x-8,8+ROOM/2-8+(s32)(32-(s32)kind[i])*180/z,SPARK,0,14); } }

/* ---- pages with letters */
static void sign(s32 x,s32 y,u32 c,u32 col,u32 size) { u32 i,j,a,b; for (j=0;j<8;++j) for (i=0;i<8;++i) if (LETTERS[c*8+j]>>i&1) for (a=0;a<size;++a) for (b=0;b<size;++b) *(u16*)(VRAM+(y+j*size+a)*512+(x+i*size+b)*2)=SIGNS_C[col]; }
static void text(u32 x,u32 y,const char* t,u32 col) { for (;*t;++t,++x) sign(x*8,y*8,*t-32,col,1); }
static void number(u32 x,u32 y,u32 v,u32 point) { char b[12]; u32 n=11,k=0; b[11]=0; do { b[--n]='0'+v%10; v/=10; if (++k==point) b[--n]='.'; } while (v||k<=point); text(x-(11-n),y,b+n,1); }
static void hex(u32 x,u32 y,u32 v) { char b[9]; u32 i=8; b[8]=0; while (i) { b[--i]="0123456789ABCDEF"[v&15]; v>>=4; } text(x,y,b,1); }
static void big(u32 y,const char* t) { u32 n=0,i; while (t[n]) ++n; for (i=0;i<n;++i) sign(128-n*8+i*16,y*8,t[i]-32,3,2); }
static void blank(void) { u32 q=now(); while (now()==q); layers(0); sprites_off(); wide(0); fill(VRAM,0,0x10000); }
static void page(void) { blank(); fill(VRAM,SIGNS_C[2]*0x10001u,0x10000); }
static void show_page(void) { u32 q=now(); while (now()==q); layers(12); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"}; static u32 check,fps[4],low[4];
#ifdef TIME
static u32 spent; static u16 before; static u32 clock_at(void) { u32 v; out(0x46,0); v=in(0x40); return 0x10000-(v|in(0x40)<<8)&0xFFFF; }
#endif
static void scene(u32 n) { u32 start=now(),from,last,worst=600/TICKS[n],i=0,t,f,shown=0; blank(); rs=n*7919+1; step=0; if (n==0) flight_in(); else if (n==1) race_in(); else if (n==2) crowd_in(); else battle_in(); if (n==1) { music=2; cd_command(4,TUNE_FROM,TUNE_TO); for (i=0;i<6;++i) { asm volatile("cli"); key(i,0); asm volatile("sti"); } i=0; }
	while (now()-start<SETUP); from=last=now(); start=PART<0?start:last-SETUP;
	for (;step<STEPS[n];++step) { list_at=1024;
#ifdef TIME
		before=clock_at();
#endif
		if (n==0) { flight(); flight_out(); } else if (n==1) { race(); race_out(); } else if (n==2) { crowd(); crowd_out(); } else { battle(); battle_out(); }
#ifdef TIME
		spent+=(u16)(clock_at()-before); if (step==STEPS[n]-1) { page(); number(20,6,spent/51/STEPS[n],2); number(28,6,drawn/STEPS[n],0); show_page(); for (;;); }
#endif
		while (now()-last<TICKS[n]-1u); sprites_send(); if (n==2) flip_to=((step&255)<<8|(step*2&510)>>1); else { flip_to=back>>2; back^=0x20000; } flip_wanted=1; while (flip_wanted); last=now(); if (!shown) { shown=1; } else layers(15); if (++i==GROUP[n]) { t=last-from; f=600*GROUP[n]/(t?t:1); if (step>=GROUP[n]*2&&f<worst) worst=f; from=last; i=0; } }
	t=now()-start-SETUP; fps[n]=(u32)STEPS[n]*600/t; if (fps[n]>600u/TICKS[n]) fps[n]=600/TICKS[n]; low[n]=worst; for (i=0;i<nact;++i) { check=(check<<5|check>>27)^(u32)ax[i]; check=check*31+(u32)ay[i]+(u32)az[i]; check=(check<<7|check>>25)+(u32)vx[i]+timer[i]; } check+=px; check^=(u32)pz<<8;
	while (now()-start<SLOT); if (n==1) { cd_command(0x84,0,0); music=1; } }
static void title(void) { page(); big(3,"FM TOWNS"); big(6,"BENCHMARK"); text(2,11,"FOUR SCENES, 11 SECONDS",1); text(2,13,"EACH. IT PLAYS BY ITSELF,",1); text(2,15,"NOTHING TO PRESS.",1); text(2,18,"TAKE THE TIME WITH A WATCH",4); text(2,20,"FROM THE FIRST SCENE TO THE",4); text(2,22,"RESULTS.",4); text(2,26,"VERSION",5); number(11,26,VERSION,0); show_page(); }
static void result(void) { u32 i; asm volatile("cli"); sound_off(); asm volatile("sti"); page(); big(2,"RESULTS"); text(2,6,"SCENE     GAME FPS  LOWEST",5); for (i=0;i<4;++i) { text(2,8+i*2,NAME[i],1); number(20,8+i*2,fps[i],1); number(28,8+i*2,low[i],1); } text(2,16,"SCORE = 44000 / SECONDS FROM",4); text(2,18,"THE FIRST SCENE TO THIS PAGE",4); text(2,21,"SAME RUN CHECK",1); hex(17,21,check); text(2,23,check==EXPECT?"AS IT SHOULD BE":"DIFFERENT FROM VERSION 1!",check==EXPECT?8:7); text(2,26,"VERSION",5); number(11,26,VERSION,0); show_page(); for (;;); }
int main(void) { u32 i; out(0x46,0x34); out(0x40,0); out(0x40,0); find_parts(); video_on(); fill(VRAM,0,0x20000); fill(SPRITES,0,0x8000); for (i=2;i<6;++i) spr_reg(i,0); spr_reg(1,3); copy(SPRITES+0x2000,COLOURS,COLOURS_n/4); copy(SPRITES+128*128,PATTERNS,PATTERNS_n/4); /* the chip clears its half with a copy of the first two lines: see-through */ fill(VRAM+0x40000,0x80008000u,0x10000);
	sound_on(); irq_on(); title(); i=now(); if (PART>=0) for (;;) scene(PART); while (now()-i<240); for (i=0;i<4;++i) scene(i); result(); return 0; }
