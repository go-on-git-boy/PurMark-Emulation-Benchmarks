/* SNES Benchmark: four scenes that always play the same, for the Super Nintendo with the Super FX chip in the cartridge */
#ifndef PART
#define PART -1
#endif
#define VERSION 1
#define EXPECT 0x1EFDD3D4ul
typedef unsigned char u8; typedef signed char s8; typedef unsigned u16; typedef int s16; typedef unsigned long u32;
#define P(a) (*(volatile u8*)(a))
#define W(a) (*(volatile u16*)(a))
#include "assets.h"
static const u16 STEPS[4]={300,300,300,117}; static const u8 TICKS[4]={2,2,2,5}, SECOND[4]={30,30,30,12};
#define SLOT 630
#define SETUP 28
/* start.s */
extern volatile u16 tick; extern volatile u8 cut; void gsu_run(void); u16 now(void); extern const u8 sound_code[]; extern const u16 sound_size;
#define sn(a) (sine[(u8)(a)])
#define cs(a) (sine[(u8)((a)+64)])
static u16 rs; static u8 rnd(void) { rs=rs*13+0x3DB5; rs^=rs>>9; return (u8)rs^(rs>>8); }

/* ---- copying. Video addresses count words */
static void copy(u8 how,u8 to,u8 bank,u16 from,u16 n) { P(0x4300)=how; P(0x4301)=to; W(0x4302)=from; P(0x4304)=bank; W(0x4305)=n; P(0x420B)=1; }
#define vram(to,what) vram_(to,what)
static void vram_(u16 to,u8 bank,u16 from,u16 n) { P(0x2115)=0x80; W(0x2116)=to; copy(1,0x18,bank,from,n); }
static const u16 nil=0;
static void wipe(u16 to,u16 n) { P(0x2115)=0x80; W(0x2116)=to; copy(9,0x18,0,(u16)&nil,n); }
#define palette(what) palette_(what)
static void palette_(u8 bank,u16 from,u16 n) { P(0x2121)=0; copy(0,0x22,bank,from,n); }
static void frame(void) { u16 q=now(); while (now()==q); }
static void blank(void) { P(0x4200)=0x80; frame(); P(0x2100)=0x80; P(0x420C)=0; cut=0; P(0x4200)=0x80; P(0x2106)=P(0x2130)=P(0x2131)=P(0x2123)=P(0x2124)=P(0x2125)=P(0x212D)=P(0x212E)=P(0x212F)=0; P(0x2133)=0; P(0x2132)=0xE0; P(0x2101)=0x63; }
static void scroll(u8 r,u16 x,u16 y) { r=r*2+0x0D; P(0x2100+r)=x; P(0x2100+r)=x>>8; --y; P(0x2101+r)=y; P(0x2101+r)=y>>8; }
#define twice(r,v) (P(r)=(u8)(v),P(r)=(v)>>8)
static void line(u8 ch,u8 how,u8 to,const void* table) { ch=ch<<4; P(0x4300+ch)=how; P(0x4301+ch)=to; W(0x4302+ch)=(u16)table; P(0x4304+ch)=0; }

#ifdef TIME
static volatile u32 tm[4]; static u16 tp; static void probe(u8 k) { u8 a; u16 t; (void)P(0x2137); a=P(0x213D); t=a+((P(0x213D)&1)<<8); t=t>=225?t-225:t+37; t+=now()*262; if (k<4) tm[k]+=t-tp; tp=t; }
#else
#define probe(k)
#endif
/* ---- things in front: the 128 sprites */
extern u8 oam[544]; extern u16 oat; void obj(s16 x,s16 y,u16 what,u8 large); void obj_end(void); /* start.s */
static void obj_send(void) { W(0x2102)=0; copy(0,0x04,0,(u16)oam,544); }
#define A(pal) (0x2000|(u16)(pal)<<9)
#define TURN 0x4000
static u16 step;
static void hud(u8 n,u8 y) { u8 i,x; u16 d=n==3?step*5>>1:step; x=step?(u8)((d*7)>>5):0; for (i=0;i<4;++i) { obj(8+i*16,y,A(0)|448+i*2,0); obj(184+i*16,y+3,A(0)|480+(x>15?8:x>>2<<1),0); x=x>15?x-16:0; } }

/* ---- a thing in one of seven sizes from its sheet: 64 48 32 24 16 12 8 */
static const u8 BOX[7]={64,48,32,32,16,16,16}; static const u16 SHEET[7]={0,128,256,264,320,324,328}; static const u8 NEXT[7]={8,8,4,4,2,2,2};
static void thing(u8 s,u8 which,s16 x,s16 y,u16 attr) { u16 a=attr|(SHEET[s]+(which?NEXT[s]:0)); u8 k; if (s>3) { obj(x,y,a,0); return; } if (s>1) { obj(x,y,a,1); return; } obj(x,y,a,1); if (!s) { obj(x+32,y,a+4,1); obj(x,y+32,a+64,1); obj(x+32,y+32,a+68,1); return; } obj(x+32,y,a+4,0); obj(x+32,y+16,a+36,0); for (k=0;k<3;++k) obj(x+k*16,y+32,a+64+k*2,0); }

/* ---- sound: the sound processor has its own program */
static u8 fxn; static void noise(u8 k) { fxn=(fxn+8&0xF8)|k; P(0x2141)=fxn; }
static u8 port; static void to_spc(u16 to,u8 bank,u16 from,u16 n,u8 first) { /* its start program takes a byte at a time; from work RAM, 128 bytes at once */ static u8 b[128]; u8 k=0; u16 i; W(0x2142)=to; P(0x2141)=1; port=first?0xCC:(u8)(port+3)|1; P(0x2140)=port; while (P(0x2140)!=port);
	for (i=0;i<n;++i) { if (!(i&127)) { W(0x2181)=(u16)b; P(0x2183)=0; copy(0,0x80,bank,from+i,128); } P(0x2141)=b[i&127]; P(0x2140)=k; while (P(0x2140)!=k); ++k; } port=k; }
static void sound_on(void) { while (W(0x2140)!=0xBBAA); to_spc(0x0200,0,(u16)sound_code,sound_size,1); to_spc(0x0F00,SOUNDS,0); W(0x2142)=0x0200; P(0x2141)=0; port=(u8)(port+3)|1; P(0x2140)=port; while (P(0x2140)!=0x55); P(0x2141)=0; P(0x2140)=0; }

/* ---- the Super FX chip. Its work RAM is seen at 0x6000 while it rests */
#define G(a) W(0x6000+(a))
u16 gsu_at;
static void gsu(u8 bank,u16 at,u8 mode) { P(0x3034)=bank; P(0x3038)=4; P(0x3039)=1; P(0x3037)=0x80; P(0x303A)=mode; gsu_at=at; gsu_run(); }
#define GSU(what,mode) GSU_(what,mode)
#define GSU_(b,a,n,mode) gsu(b,a,mode)

/* ---- the players */
#define MAX 104
static s16 ax[MAX],ay[MAX]; static s8 vx[MAX],vy[MAX]; static u8 kind[MAX],timer[MAX],hit[MAX]; static u8 nact; static s16 px,pz; static u8 heading,flip,half;
static u8 ht[2][600]; /* what changes from line to line, once shown and once written */
static u8 h1[32],h2[600];
static void sky(void) { vram(0x4000,SKY_T); vram(0x5000,SKY_M); P(0x2108)=0x51; P(0x210B)=0x40; }

/* FLIGHT: over a turning land (mode 7), 13 pictures turned and scaled by the Super FX chip */
static void flight_in(void) { u8 i; u8* o; vram(0,LAND); sky(); wipe(0x6000,8192); vram(0x7C00,HUD_FLIGHT); palette(PAL_FLIGHT); P(0x211A)=0; px=pz=512; heading=0; flip=0; half=0; /* sky in mode 1 above, land in mode 7 below, haze where they meet */
	o=h1; *o++=97; *o++=1; *o++=1; *o++=7; *o++=0; *o++=97; *o++=0x12; *o++=1; *o++=0x11; *o=0; o=h2; for (i=0;i<224;i+=4) { u8 v=i<48?0:i<97?(i-48)>>2:i<97+56?(153-i)>>2:0; *o++=4; *o++=0xE0|v; } *o=0;
	line(1,0,0x05,h1); line(2,0,0x2C,h1+5); line(3,0,0x32,h2); line(4,3,0x1B,0); line(5,3,0x1D,0); P(0x2130)=0; P(0x2131)=0x23; P(0x4344)=P(0x4354)=0x7E;
	for (i=0;i<4;++i) { u16 a=0x2000+(i&2?0x800:0)+(i&1?520:0); static const u8 T1[6]={97,0,1,0,0,0xFF}; u8 k; W(0x2181)=a; P(0x2183)=0; for (k=0;k<6;++k) P(0x2180)=T1[k]; W(0x2181)=a+6+508; P(0x2183)=0; P(0x2180)=0; }
	nact=24; for (i=0;i<nact;++i) { ax[i]=(s16)(rnd()&255); ay[i]=40+(rnd()&127); vx[i]=(s8)rnd()>>6; if (!vx[i]) vx[i]=1; vy[i]=(s8)rnd()>>6; kind[i]=rnd(); timer[i]=rnd(); hit[i]=0; } }
static void second_half(u16 to) { if (half) { frame(); vram_(to,0x70,0x1000+half*256,half*256); half=0; } }
static void flight_list(void) { u8 i,x,y; oat=0; hud(0,200);
	x=96+(sn(step*3)>>2); y=120+(sn(step*2)>>4); { u16 a=A(1); obj(x,y,a,1); obj(x+32,y,a+4,1); obj(x,y+32,a+64,1); obj(x+32,y+32,a+68,1); }
	for (i=0;i<nact;++i) { u8 k=i%12+1; x=k<3?8+((k-1)<<2):k<5?8+((k-3)<<2):(k-5&3)<<2; y=k<3?0:k<5?4:k<9?8:12; obj(ax[i],ay[i],A(hit[i]&2?4:1+(i&3))|(u16)y<<4|x,1); }
	obj_end(); }
static void flight(void) { u8 i,k; s16 d; heading+=step&1; if (sn(step)>64) ++heading; px+=sn(heading)>>4; pz-=cs(heading)>>4;
	for (i=0;i<nact;++i) { timer[i]+=2; ax[i]+=vx[i]+(sn(timer[i])>>6); ay[i]+=vy[i]; if (ax[i]<-10) vx[i]=1+(rnd()&1); if (ax[i]>240) vx[i]=-1-(rnd()&1); if (ay[i]<20) vy[i]=1; if (ay[i]>170) vy[i]=-1; k=i+1; if (k==nact) k=0; d=ax[i]-ax[k]; if (d<20&&d>-20) { d=ay[i]-ay[k]; if (d<20&&d>-20&&!hit[i]) { s8 t=vx[i]; vx[i]=vx[k]; vx[k]=t; hit[i]=16; if (!(rnd()&3)) noise(1); } } if (hit[i]) hit[i]--; }
	flight_list(); second_half(0x6800); }
static void flight_out(void) { u8 i,x,y; u16 b=0x2000+(flip?0x800:0); s16 t;
	G(0)=(s16)cs(heading)*258; G(2)=(s16)sn(heading)*258; { volatile u16* g=&G(64); for (i=0;i<13;++i) { x=i<1?0:i<3?64+((i-1)<<5):i<5?64+((i-3)<<5):(i-5&3)<<5; y=i<3?0:i<5?32:i<9?64:96; *g++=x|y<<8; *g++=(i?32:64)|(i&1)<<8; *g++=(u8)(i?timer[i]+i*20:sn(step*2)>>2); t=i?560+(sn(step*3+i*16)*2):300+sn(step*2+64)/2; *g++=t; } }
	probe(1); GSU(GSU_FLIGHT,0x3D); probe(2); W(0x2181)=b+6; P(0x2183)=0; copy(0,0x80,0x70,512,508); W(0x2181)=b+520+6; P(0x2183)=0; copy(0,0x80,0x70,1024,508);
	probe(3); frame(); scroll(1,heading*4,0); twice(0x211F,px&1023); twice(0x2120,pz&1023); twice(0x210D,(px&1023)-128); twice(0x210E,(pz&1023)-87); W(0x4342)=b; W(0x4352)=b+520; P(0x420C)=0x3E; obj_send(); vram_(0x6000,0x70,0x1000,4096); P(0x2100)=15; flip^=1; half=16; }

/* the picture unit multiplies: 16 by 8 bits with sign */
static s16 mul(s16 a,s8 b) { twice(0x211B,a); P(0x211C)=b; return W(0x2134); }
static s16 mul8(s16 a,s8 b) { twice(0x211B,a); P(0x211C)=b; return W(0x2135); } /* /256 */

/* RACE: a road that bends, new at every second line */
static u16 pos; static s16 bend; static s16 off[56]; static u8 ytab[250]; static u8 zl[56];
static void race_in(void) { u8 i; u16 z; u8* o; vram(0,ROAD_T); vram(0x5800,ROAD_M); sky(); P(0x2107)=0x59; vram(0x6000,RACE_S); vram(0x7C00,HUD_RACE); palette(PAL_RACE);
	for (i=0;i<250;++i) { z=i<8?111:1792/(i*2); if (i>=8) z=z>114?111:z<4?0:z-3; ytab[i]=z; } for (i=0;i<56;++i) { z=1792/(i*2+3); zl[i]=z>255?255:z; }
	o=h1; *o++=112; *o++=0x12; *o++=1; *o++=0x13; *o=0; o=h2; for (i=0;i<224;i+=4) { u8 v=i<40?0:i<112?(i-40)>>2:i<168?(168-i)>>2:0; *o++=4; *o++=0xE0|v; } *o=0; line(1,0,0x2C,h1); line(2,3,0x0D,0); line(3,0,0x32,h2); P(0x2131)=0x23;
	pos=0; bend=0; flip=0; nact=36; for (i=0;i<nact;++i) { if (i<10) { kind[i]=0; ax[i]=(s16)(rnd()&63)-32; ay[i]=i*50; vy[i]=3+(rnd()&3); } else { kind[i]=1; ax[i]=(i&1?1:-1)*(s16)(76+(rnd()&31)); ay[i]=(i-10)*20; vy[i]=0; } vx[i]=0; timer[i]=rnd(); hit[i]=0; } }
static void race(void) { u8 i,k; s16 d; pos+=8; bend=(s16)sn(pos>>5)+(sn(pos>>4)>>1); bend>>=2; for (i=0;i<10;++i) { ay[i]=ay[i]+vy[i]&511; for (k=0;k<10;++k) if (k!=i) { d=ay[k]-ay[i]&511; if (d<24) { d=ax[k]-ax[i]; if (d>-26&&d<26) { ax[i]+=d>0?-2:2; if (!hit[i]) { hit[i]=30; noise(2); } } } } if (ax[i]>46) ax[i]=46; if (ax[i]<-46) ax[i]=-46; if (hit[i]) hit[i]--; } }
static void race_out(void) { u8 i,k,y,s; s16 h=0,x; u16 z; u8* o=ht[flip]; *o++=112; *o++=0; *o++=0; *o++=0; *o++=0; o+=55*5;
	/* from near to far the bend adds up twice */ for (i=55;i<56;--i) { h+=bend; if (i<30) h+=bend; off[i]=i<55?off[i+1]+(s8)(h>>8):0; x=128-off[i]; o[0]=2; o[1]=x; o[2]=x>>8; z=(u8)(zl[i]+(u8)pos)&32?-1:-113; o[3]=z; o[4]=z>>8; o-=5; } ht[flip][5+56*5]=0;
	oat=0; hud(1,200); thing(0,0,96+(sn(step*3)>>3),156,A(1));
	{ static u8 list[8][MAX]; static u8 cnt[8]; for (k=0;k<8;++k) cnt[k]=0; for (i=0;i<nact;++i) { z=ay[i]-pos&511; if (z<12) continue; k=z>>6; list[k][cnt[k]++]=i; }
	for (k=0;k<8;++k) for (s=0;s<cnt[k];++s) { u8 q; i=list[k][s]; z=ay[i]-pos&511; z>>=1; y=z>249?0:ytab[z]; if (y<1) continue; q=y>84?0:y>58?1:y>38?2:y>27?3:y>18?4:y>11?5:6; x=mul(ax[i]>>1,y>>1)>>4; x+=x<<1; if (kind[i]) x+=x>>1; h=BOX[q]; x=128+off[y>>1]+(x>>1)-(h>>1); if (x<-64||x>255) continue; thing(q,kind[i],x,112+y-h,A(kind[i]?5+(i>>2&1):1+(i&3))|(kind[i]&&(i&2)?TURN:0)); } }
	obj_end(); probe(3); frame(); scroll(1,(pos>>4)+(bend>>1),0); W(0x4322)=(u16)ht[flip]; P(0x420C)=0x0E; obj_send(); P(0x2100)=15; flip^=1; }

/* CROWD: figures on four floors, a beam of light over them */
static void crowd_in(void) { u8 i; vram(0,GROUND_T); vram(0x5800,GROUND_M); sky(); vram(0x2000,LIGHT_T); vram(0x3800,LIGHT_M); P(0x2107)=0x59; P(0x2109)=0x39; P(0x210C)=2; vram(0x6000,CROWD_S); vram(0x7C00,HUD_CROWD); palette(PAL_CROWD); pos=0; flip=0;
	/* the light is added to the picture behind, inside of the beam only */ P(0x212C)=0x13; P(0x212D)=4; P(0x2125)=0x20; P(0x2130)=0x12; P(0x2131)=0x23; line(1,1,0x26,0);
	nact=80; for (i=0;i<nact;++i) { ax[i]=(s16)rnd(); ay[i]=(s16)(rnd()&127)<<3; vx[i]=(s8)rnd()>>5; if (!vx[i]) vx[i]=2; vy[i]=0; kind[i]=i&3; timer[i]=rnd(); hit[i]=0; } }
static const s16 FLOOR[4]={82*8,122*8,162*8,202*8};
static void crowd(void) { u8 i,k; s16 d; ++pos; for (i=0;i<nact;++i) { d=ax[i]+vx[i]; if (d<-32) d=256; if (d>256) d=-32; ax[i]=d; if (vy[i]<110) vy[i]+=4; d=ay[i]+vy[i]; if (d>FLOOR[kind[i]]) { d=FLOOR[kind[i]]; vy[i]=-(s8)(28+(rnd()&31)); } ay[i]=d; ++timer[i]; if (hit[i]) { hit[i]--; continue; } k=i+4+((step&7)<<2); if (k>=nact) k-=nact; if (hit[k]) continue; d=ax[k]-ax[i]; if (d>12||d<-12) continue; d=ay[k]-ay[i]; if (d>100||d<-100) continue; { s8 t=vx[i]; vx[i]=vx[k]; vx[k]=t; } hit[i]=hit[k]=15; if (!(k&7)) noise(3); } }
#define line8(i) ((u8)(((u8)(ay[i]>>8)<<5)|((u8)ay[i]>>3)))
static void crowd_out(void) { u8 i,l; u8* o=ht[flip]; oat=0; hud(2,206); for (i=0;i<12;++i) obj((i*43+(pos>>1)*3&511)-32,24+(sn(step*3+i*20)>>3)+(i&3)*10,A(5)|72+(step+i*5>>2&3)*2,0);
	for (i=0;i<nact;++i) { u8 h=0x22+(i>>1&6); if (vx[i]<0) h|=0x40; l=hit[i]>8?2:timer[i]>>1&6; if (i<76) obj(ax[i],line8(i)-16,(u16)h<<8|l|64,0); else obj(ax[i],line8(i)-32,(u16)h<<8|l<<1,1); }
	probe(1); G(0)=(128+(sn(step*2)>>1))<<5; G(2)=sn(step*3)>>1; G(4)=8<<5; GSU(GSU_BEAM,0x18); W(0x2181)=(u16)o; P(0x2183)=0; copy(0,0x80,0x70,512,336); o[336]=0; probe(2);
	obj_end(); probe(3); frame(); scroll(1,pos,0); scroll(0,pos<<1,0); scroll(2,pos*3,pos); W(0x4312)=(u16)ht[flip]; P(0x420C)=2; obj_send(); P(0x2100)=15; flip^=1; }

/* BATTLE: through a maze, drawn by the Super FX chip, 112 rays */
#define wall(x,y) maze[(u8)((y)<<4|(x))]
static u8 turn; static u16 yaw;
static void battle_in(void) { u8 k,x,y,i; u8* o; wipe(0,0x9000); wipe(0x5000,0x1000); scroll(0,0,0); P(0x2115)=0x80; for (i=0;i<2;++i) for (y=0;y<32;++y) { W(0x2116)=0x5000+(i?0x400:0)+(y<<5); for (x=0;x<32;++x) W(0x2118)=x>1&&x<30&&y>5&&y<22?((u16)(x-2)<<4)+(y-6)+(i?512:0):y>5&&y<22?0x400|451:450; } /* a black frame at both sides */ W(0x2116)=451*16; for (i=0;i<8;++i) W(0x2118)=0xFF; vram(0x6000,BATTLE_S); vram(0x7C00,HUD_BATTLE); palette(PAL_BATTLE); P(0x2107)=0x50; P(0x210B)=0; P(0x212C)=0x11;
	/* ceiling and floor: the colour behind everything, new at every line */ o=h2; *o++=48; for (i=0;i<4;++i) *o++=0; *o++=0xFF; for (i=0;i<128;++i) { if (i==127) *o++=0x81; *o++=0; *o++=0; *o++=shade[i]; *o++=shade[i]>>8; } *o++=1; for (i=0;i<5;++i) *o++=0; line(1,3,0x21,h2); half=0;
	px=0x180; pz=0x180; yaw=0; turn=0; flip=0; nact=40; for (k=0;k<nact;++k) { hit[k]=0; timer[k]=0; vx[k]=vy[k]=0; kind[k]=0; if (k<16) { do { x=rnd()&15; y=rnd()&15; } while (wall(x,y)||x+y<5); ax[k]=x<<8|128; ay[k]=y<<8|128; timer[k]=rnd()&0xC0; } } }
static u8 go(s16* x,s16* y,u8 a,u8 sh) { s16 m=sh==1?120:60; s16 dx=cs(a)>>sh,dy=sn(a)>>sh,n; u8 t=0; n=*x+dx+(dx>2?m:dx<-2?-m:0); if (wall(n>>8,*y>>8)) t=1; else *x+=dx; n=*y+dy+(dy>2?m:dy<-2?-m:0); if (wall(*x>>8,n>>8)) t=1; else *y+=dy; return t; }
static void battle(void) { u8 i,k,a=yaw>>2; s16 d; if (turn) { --turn; yaw=yaw+16&1023; } else if (go(&px,&pz,a,1)) { yaw=yaw+32&0x300; a=yaw>>2; turn=wall((px+(s16)sn(a)*3)>>8,(pz-(s16)cs(a)*3)>>8)?16:48; if (wall((px-(s16)sn(a)*3)>>8,(pz+(s16)cs(a)*3)>>8)==0) turn=16; }
	for (i=0;i<nact;++i) { if (i<16) { if (go(&ax[i],&ay[i],timer[i],3)) timer[i]=rnd()&0xC0; if (hit[i]) { hit[i]--; continue; } d=ax[i]-px; if (d>700||d<-700) continue; d=ay[i]-pz; if (d>700||d<-700) continue; hit[i]=30; noise(4); for (k=16;k<nact;++k) if (!timer[k]) { ax[k]=ax[i]; ay[k]=ay[i]; vx[k]=(s8)rnd()>>2; vy[k]=(s8)rnd()>>2; timer[k]=16+(rnd()&15); kind[k]=rnd()&63; if (rnd()<30) break; } } else if (timer[i]) { timer[i]--; ax[i]+=vx[i]; ay[i]+=vy[i]; } }
	if (half) { frame(); P(0x420C)=2; vram_(0xE00+(flip?0x2000:0),0x70,0x1000+7168,7168); P(0x2107)=flip?0x54:0x50; obj_send(); if (!cut) { cut=1; W(0x4209)=20; P(0x4200)=0xA0; } flip^=1; half=0; } }
static u8 over(u16 a,u8 b) { W(0x4204)=a; P(0x4206)=b; __asm__ volatile("nop\nnop\nnop\nnop\nnop\nnop\nnop"); return P(0x4215)?255:P(0x4214); }
static void battle_out(void) { u8 i,s,j,n,f; s16 x,y,z,l,o; static u8 ord[44]; static s16 dz[44],dl[44]; s8 c=cs(yaw>>2),e=sn(yaw>>2); oat=0; hud(3,184); n=0;
	for (i=0;i<nact;++i) { if (i>=16&&!timer[i]) continue; x=ax[i]-px>>4; y=ay[i]-pz>>4; if (x>120||x<-120||y>120||y<-120) continue; z=(mul(x,c)+mul(y,e))>>7; if (z<5) continue; l=mul(y,c)-mul(x,e); l>>=4; dz[i]=z; dl[i]=l; for (j=n;j&&dz[ord[j-1]]>z;--j) ord[j]=ord[j-1]; ord[j]=i; ++n; }
	G(0)=px; G(2)=pz; G(4)=yaw; GSU(GSU_BATTLE,0x19);
	for (j=0;j<n;++j) { i=ord[j]; z=dz[i]; l=dl[i]; { u16 q=l<0?-l:l; f=over(q*22,z); } if (f>125) continue; o=l<0?128-f:128+f; l=(o-16)>>1; if (l<0||l>111) continue; if (G(256+l*2)+16<(u16)z*8) continue; f=over(960,z); if (i<16) { s=z<18?0:z<24?1:z<34?2:z<46?3:z<68?4:z<90?5:6; x=BOX[s]; f=f>64?64:f; y=112+f-x; thing(s,0,o-(x>>1),y,A(hit[i]>22&&hit[i]&2?2:1)); } else { f=over((u16)(kind[i])*16,z); s=z<30?3:z<60?4:5; x=BOX[s]; thing(s,1,o-(x>>1),130-f-x,A(3)); } }
	obj_end(); probe(3); frame(); vram_(flip?0x2000:0,0x70,0x1000,7168); half=1; if (!cut) P(0x2100)=15; }

/* ---- pages with letters */
static u16 colour;
static void text(u8 x,u8 y,const char* t) { W(0x2116)=0x5800+((u16)y<<5)+x; while (*t) W(0x2118)=(*t++-32)|colour; }
static void number(u8 x,u8 y,u16 v,u8 point) { /* ends at x */ char b[8]; u8 n=7,k=0; b[7]=0; do { b[--n]='0'+(u8)(v%10); v/=10; if (++k==point) b[--n]='.'; } while (v||k<=point); text(x-(7-n),y,b+n); }
static void hex(u8 x,u8 y,u32 v) { char b[9]; u8 i=8,d; b[8]=0; while (i) { d=(u8)v&15; b[--i]=d<10?'0'+d:'A'+d-10; v>>=4; } text(x,y,b); }
static void big(u8 x,u8 y,u8 from,u8 n) { for (;n;--n,++from,x+=2) { u16 t=(64+from*4)|colour,a=0x5800+((u16)y<<5)+x; W(0x2116)=a; W(0x2118)=t; W(0x2118)=t+1; W(0x2116)=a+32; W(0x2118)=t+2; W(0x2118)=t+3; } }
static void page(void) { blank(); wipe(0x5800,0x1000); vram(0,LETTERS); vram(0x400,LARGE); palette(PAL_PAGE); P(0x2115)=0x80; P(0x2105)=1; P(0x2107)=0x58; P(0x210B)=0; P(0x212C)=1; scroll(0,0,0); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static u32 check; static u16 fps[4]; static u8 low[4];
static void scene(u8 n) { u16 start=now(),from,last; u8 worst=30,i=0; u16 t,f; blank(); P(0x2105)=1; rs=n*7919+1; step=0; if (n==0) flight_in(); else if (n==1) race_in(); else if (n==2) crowd_in(); else battle_in();
	while (now()-start<SETUP); from=last=now(); start=PART<0?start:last-SETUP; for (;step<STEPS[n];++step) { probe(9); if (n==0) { flight(); probe(0); flight_out(); } else if (n==1) { race(); probe(0); race_out(); } else if (n==2) { crowd(); probe(0); crowd_out(); } else { battle(); battle_out(); }
		while (now()-last<TICKS[n]); last=now(); if (++i==SECOND[n]) { t=last-from; f=60*SECOND[n]/(t?t:1); if (step>30&&f<worst) worst=f; from=last; i=0; } }
	t=now()-start-SETUP; fps[n]=(u32)STEPS[n]*600/t; if (fps[n]>SECOND[n]*10) fps[n]=SECOND[n]*10; low[n]=worst<SECOND[n]?worst:SECOND[n]; for (i=0;i<nact;++i) { check=(check<<5|check>>27)^(u16)ax[i]; check=check*31+(u16)ay[i]; check=(check<<7|check>>25)+(u8)vx[i]+timer[i]; } check+=(u16)px; check^=(u32)(u16)pz<<8;
	while (now()-start<SLOT); }
static void title(void) { page(); colour=0x400; big(12,5,0,4); big(7,8,5,9); colour=0; text(2,13,"FOUR SCENES, 10 SECONDS EACH."); text(2,15,"IT PLAYS BY ITSELF, NOTHING"); text(2,17,"TO PRESS."); colour=0x800; text(2,20,"TAKE THE TIME WITH A WATCH"); text(2,22,"FROM THE FIRST SCENE TO THE"); text(2,24,"RESULTS."); colour=0xC00; text(2,26,"VERSION"); number(11,26,VERSION,0); P(0x2100)=15; }
static void result(void) { u8 i; P(0x2140)=2; page(); colour=0x400; big(9,2,14,7); colour=0xC00; text(2,6,"SCENE     GAME FPS   LOWEST"); colour=0; for (i=0;i<4;++i) { text(2,8+i*2,NAME[i]); number(20,8+i*2,fps[i],1); number(29,8+i*2,low[i],0); } colour=0x800; text(2,17,"SCORE = 42000 / SECONDS FROM"); text(2,19,"THE FIRST SCENE TO THIS PAGE"); colour=0; text(2,22,"SAME RUN CHECK"); hex(17,22,check); colour=check==EXPECT?0x1000:0x1400; text(2,24,check==EXPECT?"AS IT SHOULD BE":"DIFFERENT FROM VERSION 1!"); colour=0xC00; text(2,26,"VERSION"); number(11,26,VERSION,0); P(0x2100)=15; for (;;); }
int main(void) { u16 i; u8 k; blank(); sound_on(); title(); P(0x2140)=1; i=now(); if (PART>=0) for (;;) scene(PART); while (now()-i<240); for (k=0;k<4;++k) scene(k); result(); }
