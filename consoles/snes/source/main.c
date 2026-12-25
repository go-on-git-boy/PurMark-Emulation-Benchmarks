/* SNES Benchmark: four scenes that always play the same, for the Super Nintendo with the Super FX chip in the cartridge */
#ifndef PART
#define PART -1
#endif
#define VERSION 3
#define EXPECT 0xEF4803C0ul
typedef unsigned char u8; typedef signed char s8; typedef unsigned u16; typedef int s16; typedef unsigned long u32;
#define COLD __attribute__((minsize,noinline))
#define P(a) (*(volatile u8*)(a))
#define W(a) (*(volatile u16*)(a))
#include "assets.h"
static const u16 STEPS[4]={300,300,300,200}; static const u8 TICKS[4]={2,2,2,3}, SECOND[4]={30,30,30,20};
#define SLOT 630
#define SETUP 28
/* start.s */
extern volatile u16 tick,njob; extern u16 jobp; extern volatile u8 gmode; u16 now(void); extern const u8 sound_code[]; extern const u16 sound_size;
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
static void rest(void); static COLD void blank(void) { rest(); P(0x4200)=0x80; frame(); P(0x2100)=0x80; P(0x420C)=0; P(0x2106)=P(0x2130)=P(0x2131)=P(0x2123)=P(0x2124)=P(0x2125)=P(0x212D)=P(0x212E)=P(0x212F)=0; P(0x2133)=0; P(0x2132)=0xE0; P(0x2101)=0x63; }
static void scroll(u8 r,u16 x,u16 y) { r=r*2+0x0D; P(0x2100+r)=x; P(0x2100+r)=x>>8; --y; P(0x2101+r)=y; P(0x2101+r)=y>>8; }
#define twice(r,v) (P(r)=(u8)(v),P(r)=(v)>>8)
static void line(u8 ch,u8 how,u8 to,const void* table) { ch=ch<<4; P(0x4300+ch)=how; P(0x4301+ch)=to; W(0x4302+ch)=(u16)table; P(0x4304+ch)=0; }

/* ---- things in front: the 128 sprites. Two lists, one shown, one written */
extern u8 oam[1024],ohigh[64]; extern u16 oat,oend; void obj(s16 x,s16 y,u16 what,u8 large); void obj_end(void); /* start.s */
static u8 flip; static void obj_start(void) { oat=flip?512:0; oend=oat+512; }
/* what the interrupt does while no picture is sent: change registers and sprites, then copy a part of the Super FX chip's picture. One order for each picture of the television */
static struct job { u16 to,from,n; void* change; } ; extern struct job jobs[4];
static struct change { u16 sprites,high; u8 n,bank; struct { u16 reg; u8 v; } r[20]; } chg[3]; static u8 cn;
static u8 parts; /* of the last order. Its first part takes the change along; before that a slow Super FX chip must not lead to a new one in its place */
static void change(void) { struct change* c; while (njob&&njob==parts); c=&chg[flip]; c->sprites=(u16)oam+(flip?512:0); c->high=(u16)ohigh+(flip?32:0); c->bank=0; cn=0; }
static void set(u16 reg,u8 v) { chg[flip].r[cn].reg=reg; chg[flip].r[cn].v=v; ++cn; }
#define set2(reg,v) (set(reg,(u8)(v)),set(reg,(u16)(v)>>8))
#define setw(reg,v) (set(reg,(u8)(v)),set((reg)+1,(u16)(v)>>8))
static void set_scroll(u8 r,u16 x,u16 y) { r=r*2+0x0D; set2(0x2100+r,x); --y; set2(0x2101+r,y); }
static void changed(void) { set(0x2100,15); chg[flip].n=cn; }
#define A(pal) (0x2000|(u16)(pal)<<9)
#define TURN 0x4000
static u16 step;
static void hud(u8 n,u8 y) { u8 i,x; u16 d=n==3?step+(step>>1):step; x=step?(u8)((d*7)>>5):0; for (i=0;i<4;++i) { obj(8+i*16,y,A(0)|448+i*2,0); obj(184+i*16,y+3,A(0)|480+(x>15?8:x>>2<<1),0); x=x>15?x-16:0; } }

/* ---- a thing in one of seven sizes from its sheet: 64 48 32 24 16 12 8 */
static const u8 BOX[7]={64,48,32,32,16,16,16}; static const u16 SHEET[7]={0,128,256,264,320,324,328}; static const u8 NEXT[7]={8,8,4,4,2,2,2};
static void thing(u8 s,u8 which,s16 x,s16 y,u16 attr) { u16 a=attr|(SHEET[s]+(which?NEXT[s]:0)); u8 k; if (s>3) { obj(x,y,a,0); return; } if (s>1) { obj(x,y,a,1); return; } obj(x,y,a,1); if (!s) { obj(x+32,y,a+4,1); obj(x,y+32,a+64,1); obj(x+32,y+32,a+68,1); return; } obj(x+32,y,a+4,0); obj(x+32,y+16,a+36,0); for (k=0;k<3;++k) obj(x+k*16,y+32,a+64+k*2,0); }

/* ---- sound: the sound processor has its own program */
static u8 fxn; static void noise(u8 k) { fxn=(fxn+8&0xF8)|k; P(0x2141)=fxn; }
static u8 port; static COLD void to_spc(u16 to,u8 bank,u16 from,u16 n,u8 first) { /* its start program takes a byte at a time; from work RAM, 128 bytes at once */ static u8 b[128]; u8 k=0; u16 i; W(0x2142)=to; P(0x2141)=1; port=first?0xCC:(u8)(port+3)|1; P(0x2140)=port; while (P(0x2140)!=port);
	for (i=0;i<n;++i) { if (!(i&127)) { W(0x2181)=(u16)b; P(0x2183)=0; copy(0,0x80,bank,from+i,128); } P(0x2141)=b[i&127]; P(0x2140)=k; while (P(0x2140)!=k); ++k; } port=k; }
static COLD void sound_on(void) { while (W(0x2140)!=0xBBAA); to_spc(0x0200,0,(u16)sound_code,sound_size,1); to_spc(0x0F00,SOUNDS,0); W(0x2142)=0x0200; P(0x2141)=0; port=(u8)(port+3)|1; P(0x2140)=port; while (P(0x2140)!=0x55); P(0x2141)=0; P(0x2140)=0; }

/* ---- the Super FX chip. Its work RAM is seen at 0x6000 while it rests */
#define G(a) W(0x6000+(a))
static u8 mode; /* it works beside the main processor, which runs from its own work RAM */
static void gsu_start(u16 at) { P(0x3034)=1; P(0x3038)=flip?32:4; P(0x3039)=1; P(0x3037)=0x80; gmode=mode; P(0x303A)=mode; P(0x301E)=at; P(0x301F)=at>>8; }
static void gsu_wait(void) { while (P(0x3030)&0x20); (void)P(0x3031); gmode=0; P(0x303A)=0; }
static void rest(void) { while (njob); gsu_wait(); }
#define AT(a,b,c) b
#define ENTRY(w) AT(w)
#define FAST(a) (0x2000+(a)+(flip?0x1000:0)) /* tables for every line, in the work RAM at 7E:2000 and 7E:3000 */
static void table(u16 to,u16 from,u16 n) { W(0x2181)=to; P(0x2183)=0; copy(0,0x80,0x70,from,n); }
/* the picture that is ready goes to the video memory in n parts, with the first one the change that belongs to it */
static void show(u16 to,u16 all,u8 n,void* c) { u8 i; u16 from=flip?0x1000:0x8000; while (njob); for (i=0;i<n;++i) { jobs[i].to=to; jobs[i].from=from; jobs[i].n=all; jobs[i].change=i?0:c; to+=all>>1; from+=all; } jobp=0; parts=n; njob=n; }
/* pictures that it turns and scales, on a sheet of 128 by 160: one of 64, 16 of 32 or 3 of 64, 8 of 32. All get a second one on top */
static u16 par[4*34],*pp;
#define turned(place,size,what,angle,scale) (pp[0]=place,pp[1]=(size)|(u16)(what)<<8,pp[2]=(u8)(angle),pp[3]=scale,pp+=4)
/* place on the sheet, and its first tile */
#define Q(x,y) ((y)>127?(x)+128|((y)-128)<<8:(x)|(y)<<8)
static const u16 PLACE[17]={Q(0,0),Q(64,0),Q(96,0),Q(64,32),Q(96,32),Q(0,64),Q(32,64),Q(64,64),Q(96,64),Q(0,96),Q(32,96),Q(64,96),Q(96,96),Q(0,128),Q(32,128),Q(64,128),Q(96,128)};
#undef Q
#define Q(x,y) ((y)*2+(x)/8)
static const u16 TILE[17]={Q(0,0),Q(64,0),Q(96,0),Q(64,32),Q(96,32),Q(0,64),Q(32,64),Q(64,64),Q(96,64),Q(0,96),Q(32,96),Q(64,96),Q(96,96),Q(0,128),Q(32,128),Q(64,128),Q(96,128)};
static void turned_end(u8 n,u8 top,u8 bank) { G(34)=n+top; G(48)=top; G(6)=bank; G(52)=64+n*8; W(0x2181)=(u16)par; P(0x2183)=0; copy(0x80,0x80,0x70,64,(n+top)*8); }

/* ---- the players */
#define MAX 104
s16 ax[MAX],ay[MAX]; s8 vx[MAX],vy[MAX]; u8 kind[MAX],timer[MAX],hit[MAX],noisy; static u8 nact; static s16 px,pz; static u8 heading;
static u8 h1[32],h2[810]; /* what changes from line to line */
static COLD void sky(void) { vram(0x4000,SKY_T); vram(0x5000,SKY_M); P(0x2108)=0x51; P(0x210B)=0x40; }

/* FLIGHT: over a turning land (mode 7), 17 pictures and what is on them turned and scaled by the Super FX chip */
static COLD void flight_in(void) { u8 i; u8* o; vram(0,LAND); sky(); wipe(0x6000,8192); vram(0x7C00,HUD_FLIGHT); palette(PAL_FLIGHT); P(0x211A)=0; px=pz=512; heading=0; mode=0x3D; /* sky in mode 1 above, land in mode 7 below, haze where they meet */
	o=h1; *o++=97; *o++=1; *o++=1; *o++=7; *o++=0; *o++=97; *o++=0x12; *o++=1; *o++=0x11; *o=0; o=h2; for (i=0;i<224;i+=4) { u8 v=i<48?0:i<97?(i-48)>>2:i<97+56?(153-i)>>2:0; *o++=4; *o++=0xE0|v; } *o=0;
	line(1,0,0x05,h1); line(2,0,0x2C,h1+5); line(3,0,0x32,h2); line(4,3,0x1B,0); line(5,3,0x1D,0); P(0x2130)=0; P(0x2131)=0x23; P(0x4344)=P(0x4354)=0x7E;
	for (i=0;i<4;++i) { u16 a=0x2000+(i&2?0x1000:0)+(i&1?520:0); static const u8 T1[6]={97,0,1,0,0,0xFF}; u8 k; W(0x2181)=a; P(0x2183)=0; for (k=0;k<6;++k) P(0x2180)=T1[k]; W(0x2181)=a+6+508; P(0x2183)=0; P(0x2180)=0; }
	nact=34; for (i=0;i<nact;++i) { ax[i]=(s16)(rnd()&255); ay[i]=40+(rnd()&127); vx[i]=(s8)rnd()>>6; if (!vx[i]) vx[i]=1; vy[i]=(s8)rnd()>>6; kind[i]=rnd(); timer[i]=rnd(); hit[i]=0; } }
static void flight(void) { u8 i,k; s16 d; heading+=step&1; if (sn(step)>64) ++heading; px+=sn(heading)>>4; pz-=cs(heading)>>4;
	for (i=0;i<nact;++i) { timer[i]+=2; ax[i]+=vx[i]+(sn(timer[i])>>6); ay[i]+=vy[i]; if (ax[i]<-10) vx[i]=1+(rnd()&1); if (ax[i]>240) vx[i]=-1-(rnd()&1); if (ay[i]<20) vy[i]=1; if (ay[i]>170) vy[i]=-1; k=i+1; if (k==nact) k=0; d=ax[i]-ax[k]; if (d<20&&d>-20) { d=ay[i]-ay[k]; if (d<20&&d>-20&&!hit[i]) { s8 t=vx[i]; vx[i]=vx[k]; vx[k]=t; hit[i]=16; if (!(rnd()&3)) noise(1); } } if (hit[i]) hit[i]--; } }
#define ON_TOP 13 /* so many get the second picture */
static void flight_out(void) { u8 i,a; u16 t; static u16 size[17]; static u8 at[17];
	change(); obj_start(); hud(0,200); { s16 sx=96+(sn(step*3)>>2),sy=120+(sn(step*2)>>4); u16 w=A(1); obj(sx,sy,w,1); obj(sx+32,sy,w+4,1); obj(sx,sy+32,w+64,1); obj(sx+32,sy+32,w+68,1); }
	for (i=0;i<nact;++i) obj(ax[i],ay[i],A(hit[i]&2?4:1+(i&3))|TILE[(i&15)+1],1); obj_end();
	set_scroll(1,heading*4,0); set2(0x211F,px&1023); set2(0x2120,pz&1023); set2(0x210D,(px&1023)-128); set2(0x210E,(pz&1023)-87); setw(0x4342,FAST(0)); setw(0x4352,FAST(520)); set(0x420C,0x3E); changed();
	pp=par; for (i=0;i<17;++i) { if (i) { a=timer[i-1]+i*20; t=620+sn(step*3+i*16); } else { a=sn(step*2)>>2; t=330+sn(step*2+64)/2; } at[i]=a; size[i]=t; turned(PLACE[i],i?32:64,i&1,a,t); }
	for (i=0;i<ON_TOP;++i) { t=size[i]; if (step&2) t-=t>>3; turned(PLACE[i],i?32:64,2+(i&1),i&1?(u8)(step*7+i*32):at[i],t); }
 gsu_wait(); while (njob); if (step) { u16 o=0x2000+(flip?0:0x1000); table(o+6,512,508); table(o+526,1024,508); }
	G(0)=(s16)cs(heading)*258; G(2)=(s16)sn(heading)*258; turned_end(17,ON_TOP,SHIPS_BANK); gsu_start(ENTRY(GSU_FLIGHT));  if (step) show(0x6000,5120,2,&chg[flip^1]); flip^=1; }

/* the picture unit multiplies: 16 by 8 bits with sign */
static s16 mul(s16 a,s8 b) { twice(0x211B,a); P(0x211C)=b; return W(0x2134); }
static s16 mul8(s16 a,s8 b) { twice(0x211B,a); P(0x211C)=b; return W(0x2135); } /* /256 */

/* RACE: a road that bends, new at every line, the nearest things turned and scaled by the Super FX chip */
static u16 pos; static s16 bend;
#define THINGS 1152 /* in its work RAM: place across, place along, colours and kind, how it shakes; 72 numbers each */
#define RING(i) (0x2000+(u16)(i)*0x1000)
static u8 ring;
static COLD void race_in(void) { u8 i; u16 z; u8* o; vram(0,ROAD_T); vram(0x1000,SKY_T); vram(0x2000,SKY_M); vram(0x2800,ROAD_M); P(0x2107)=0x29; P(0x2108)=0x21; P(0x210B)=0x10; /* the sheet of the things twice: one is shown while the other is sent */ vram(0x4000,RACE_S); vram(0x5C00,HUD_RACE); vram(0x6000,RACE_S); vram(0x7C00,HUD_RACE); ring=0; palette(PAL_RACE); mode=0x3D;
	o=h1; *o++=112; *o++=0x12; *o++=1; *o++=0x13; *o=0; o=h2; for (i=0;i<224;i+=4) { u8 v=i<40?0:i<112?(i-40)>>2:i<168?(168-i)>>2:0; *o++=4; *o++=0xE0|v; } *o=0; line(1,0,0x2C,h1); line(2,3,0x0D,0); P(0x4324)=0x7E; line(3,0,0x32,h2); P(0x2131)=0x23;
	for (i=0;i<3;++i) { W(0x2181)=RING(i); P(0x2183)=0; P(0x2180)=112; for (z=0;z<4;++z) P(0x2180)=0; W(0x2181)=RING(i)+5+560; P(0x2180)=0; }
	pos=0; bend=0; nact=72; for (i=0;i<nact;++i) { if (i<20) { kind[i]=0; ax[i]=(s16)(rnd()&63)-32; ay[i]=i*25; vy[i]=3+(rnd()&3); } else { kind[i]=1; ax[i]=(i&1?1:-1)*(s16)(76+(rnd()&31)); ay[i]=(i-20)*10; vy[i]=0; } vx[i]=0; timer[i]=rnd(); hit[i]=0; G(THINGS+i*2)=ax[i]; G(THINGS+144+i*2)=ay[i]; G(THINGS+288+i*2)=A(kind[i]?5+(i>>2&1):1+(i&3))|kind[i]; G(THINGS+432+i*2)=0; } }
static void race(void) { u8 i,j,k; s16 d; pos+=8; bend=(s16)sn(pos>>5)+(sn(pos>>4)>>1); bend>>=2; for (i=0;i<20;++i) { ay[i]=ay[i]+vy[i]&511; k=i+1+(step&3)*5; for (j=0;j<5;++j,++k) { if (k>=20) k-=20; if (k==i) continue; d=ay[k]-ay[i]&511; if (d<24) { d=ax[k]-ax[i]; if (d>-26&&d<26) { ax[i]+=d>0?-3:3; if (!hit[i]) { hit[i]=30; noise(2); } } } } if (ax[i]>46) ax[i]=46; if (ax[i]<-46) ax[i]=-46; if (hit[i]) hit[i]--; } }
static u16 per(u16 a,u8 b) { W(0x4204)=a; P(0x4206)=b; __asm__ volatile("nop\nnop\nnop\nnop\nnop\nnop\nnop"); return W(0x4214); }
static const u16 LIST[3]={2048,3072,28672}; /* of the sprites, in its work RAM */
static void race_out(void) { u8 i,f=flip; u16 x,a; volatile u16* g; struct change* c; static const u8 AFTER[3]={1,2,0};
	/* the picture of a step is shown when all of it is in the video memory, so three of everything */ flip=ring; change(); c=&chg[ring]; c->bank=0x70; c->sprites=LIST[ring]; c->high=c->sprites+512; set_scroll(1,(pos>>4)+(bend>>1),0); setw(0x4322,RING(ring)); set(0x420C,0x0E); set(0x2101,step&1?0x63:0x62); changed(); flip=f;
	obj_start(); hud(1,12); x=96+(sn(step*3)>>3); a=A(1); obj(x,156,a,1); obj(x+32,156,a+4,1); obj(x,188,a+64,1); obj(x+32,188,a+68,1);
 gsu_wait(); while (njob); if (step) table(RING(AFTER[AFTER[ring]])+5,512,560);
	/* the bar and the own car come first, the rest is up to the chip */ W(0x2181)=(u16)oam+(flip?512:0); P(0x2183)=0; copy(0x80,0x80,0x70,c->sprites,48);
	G(0)=(u8)pos; G(10)=pos; G(12)=bend; G(14)=step; G(16)=c->sprites; G(18)=(u8)(-(bend>>2)+(sn(step*24)>>5)); g=&G(THINGS); for (i=0;i<20;++i,++g) { g[0]=ax[i]; g[72]=ay[i]; g[216]=hit[i]?(u8)(sn(step*32)>>4):0; }
	G(6)=CARS_BANK; gsu_start(ENTRY(GSU_RACE));  ring=AFTER[ring]; if (step) show(step&1?0x4000:0x6000,5120,2,step>1?&chg[ring]:0); flip^=1; }

#define FOLK 100
/* CROWD: figures on four floors, 17 of them turned by the Super FX chip, a beam of light over them */
static COLD void crowd_in(void) { u8 i; vram(0,GROUND_T); vram(0x5800,GROUND_M); sky(); vram(0x2000,LIGHT_T); vram(0x3800,LIGHT_M); P(0x2107)=0x59; P(0x2109)=0x39; P(0x210C)=2; vram(0x6000,CROWD_S); vram(0x7C00,HUD_CROWD); palette(PAL_CROWD); pos=0; mode=0x3D;
	/* the light is added to the picture behind, inside of the beam only */ P(0x212C)=0x13; P(0x212D)=4; P(0x2125)=0x20; P(0x2130)=0x12; P(0x2131)=0x23; line(1,1,0x26,0); P(0x4314)=0x7E; for (i=0;i<2;++i) { W(0x2181)=0x2000+(i?0x1000:0)+336; P(0x2183)=0; P(0x2180)=0; }
	nact=FOLK; for (i=0;i<nact;++i) { ax[i]=(s16)rnd(); ay[i]=(s16)(rnd()&127)<<3; vx[i]=(s8)rnd()>>5; if (!vx[i]) vx[i]=2; vy[i]=0; kind[i]=i&3; timer[i]=rnd(); hit[i]=0; } }
extern void folk(u8); /* start.s */
static void crowd(void) { ++pos; noisy=0; folk(4+((step&7)<<2)); if (noisy) noise(3); }
/* their sprites and how they turn: the Super FX chip. Here only the bar and the crystals */
#define give(what,to,n) (W(0x2181)=(u16)(what),P(0x2183)=0,copy(0x80,0x80,0x70,to,n))
static void crowd_out(void) { u8 i; struct change* c; change(); c=&chg[flip]; c->bank=0x70; c->sprites=flip?3072:2048; c->high=c->sprites+512; obj_start(); hud(2,206); for (i=0;i<12;++i) obj((i*43+(pos>>1)*3&511)-32,24+(sn(step*3+i*20)>>3)+(i&3)*10,A(5)|328+(step+i*5>>2&3)*2,0); obj_end();
	set_scroll(1,pos,0); set_scroll(0,pos<<1,0); set_scroll(2,pos*3,pos); setw(0x4312,FAST(0)); set(0x420C,2); changed();
 gsu_wait(); while (njob); if (step) table(0x2000+(flip?0:0x1000),512,336); G(0)=(128+(sn(step*2)>>1))<<5; G(2)=sn(step*3)>>1; G(4)=8<<5;
	G(6)=FOLK_BANK; G(14)=step; G(16)=c->sprites; give(oam+(flip?512:0),c->sprites,80); give(ohigh+(flip?32:0),c->sprites+512,6); give(ax,1152,FOLK*2); give(ay,1352,FOLK*2); give(timer,1552,FOLK); give(hit,1652,FOLK); give(vx,1752,FOLK);
	gsu_start(ENTRY(GSU_CROWD));  if (step) show(0x6000,5120,2,&chg[flip^1]); flip^=1; }

/* BATTLE: through a maze of 32 by 32, drawn by the Super FX chip, 120 rays, 240 by 160 points */
#define wall(x,y) maze[(u16)((y)&31)<<5|((x)&31)]
static u8 turn; static u16 yaw; static u16 seen[217]; static u8 spark;
static COLD void battle_in(void) { u8 k,x,y,i; u8* o; wipe(0,0xC000); wipe(0x5800,0x800); scroll(0,0,0); P(0x2115)=0x80; for (y=0;y<32;++y) { W(0x2116)=0x5800+(y<<5); for (x=0;x<32;++x) W(0x2118)=x&&x<31&&y>3&&y<24?(u16)(x-1)*20+(y-4):0x400|600; } /* a black frame */ for (k=0;k<2;++k) { W(0x2116)=600*16+(k?0x3000:0); for (i=0;i<8;++i) W(0x2118)=0xFF; } vram(0x6000,BATTLE_S); vram(0x7C00,HUD_BATTLE); palette(PAL_BATTLE); P(0x2107)=0x58; P(0x210B)=0; P(0x212C)=0x11; mode=0x1D;
	/* mist over the picture of the maze, not over its frame */ vram(0x2600,MIST); W(0x2116)=0x5C00; for (y=0;y<32;++y) for (x=0;x<32;++x) W(0x2118)=0x1800|192+((y&7)<<3|x&7); P(0x2109)=0x5C; P(0x210C)=2; P(0x212D)=4; P(0x2125)=0x20; P(0x2126)=8; P(0x2127)=247; P(0x2130)=0x12; P(0x2131)=0; o=h1; *o++=32; *o++=0; *o++=127; *o++=0x21; *o++=33; *o++=0x21; *o++=1; *o++=0; *o=0; line(2,0,0x31,h1);
	/* ceiling and floor: the colour behind everything, new at every line */ o=h2; *o++=32; for (i=0;i<4;++i) *o++=0; for (i=0;i<160;++i) { if (!i) *o++=0xFF; if (i==127) *o++=0x80|33; *o++=0; *o++=0; *o++=shade[i]; *o++=shade[i]>>8; } *o++=1; for (i=0;i<5;++i) *o++=0; line(1,3,0x21,h2);
	px=0x180; pz=0x880; yaw=0; turn=0; spark=32; seen[0]=0xFFFF; nact=72; for (k=0;k<nact;++k) { hit[k]=0; timer[k]=0; vx[k]=vy[k]=0; kind[k]=0; if (k<32) { do { x=rnd()&31; y=k&1?rnd()&15:7+(k>>1&3); } while (wall(x,y)||x<4); ax[k]=(u16)x<<8|128; ay[k]=(u16)y<<8|128; timer[k]=rnd()&0xC0; } } }
static u8 go(s16* x,s16* y,u8 a,u8 sh) { s16 m=sh==1?120:60; s16 dx=cs(a)>>sh,dy=sn(a)>>sh,n; u8 t=0; n=*x+dx+(dx>2?m:dx<-2?-m:0); if (wall(n>>8,*y>>8)) t=1; else *x+=dx; n=*y+dy+(dy>2?m:dy<-2?-m:0); if (wall(*x>>8,n>>8)) t=1; else *y+=dy; return t; }
static void battle(void) { u8 i,k,a=yaw>>2; s16 d; if (turn) { --turn; yaw=yaw+16&1023; } else if (go(&px,&pz,a,1)) { yaw=yaw+32&0x300; a=yaw>>2; turn=wall((px+(s16)sn(a)*3)>>8,(pz-(s16)cs(a)*3)>>8)?16:48; if (wall((px-(s16)sn(a)*3)>>8,(pz+(s16)cs(a)*3)>>8)==0) turn=16; }
	for (i=0;i<nact;++i) { if (i<32) { if (go(&ax[i],&ay[i],timer[i],3)) timer[i]=rnd()&0xC0; if (hit[i]) { hit[i]--; continue; } d=ax[i]-px; if (d>700||d<-700) continue; d=ay[i]-pz; if (d>700||d<-700) continue; hit[i]=30; noise(4); do { k=spark; if (++spark==nact) spark=32; ax[k]=ax[i]; ay[k]=ay[i]; vx[k]=(s8)rnd()>>2; vy[k]=(s8)rnd()>>2; timer[k]=16+(rnd()&15); kind[k]=rnd()&63; } while (rnd()>=40); } else if (timer[i]) { timer[i]--; ax[i]+=vx[i]; ay[i]+=vy[i]; } } }
static u8 over(u16 a,u8 b) { u16 r=per(a,b); return r>255?255:r; }
#ifdef TIME
static void lap(u8);
#else
#define lap(k)
#endif
static void battle_out(void) { u8 i,s,f; s16 x,y,o; u16 z,*p;
	lap(1); gsu_wait(); lap(2); W(0x2181)=(u16)seen; P(0x2183)=0; copy(0,0x80,0x70,3264,434); if (step) show(flip?0:0x3000,6400,3,step>1?&chg[flip]:0);
	G(0)=px; G(2)=pz; G(4)=yaw; G(8)=flip?0x8000:0x1000; give(ax,2048,144); give(ay,2240,144); give(timer+32,2464,40); gsu_start(ENTRY(GSU_BATTLE)); lap(3);
	/* the things of the picture before: the Super FX chip has sorted out which can be seen */ flip^=1; change(); obj_start(); hud(3,200);
	for (p=seen;(i=*p)!=0xFF;p+=3) { o=p[1]+8; z=p[2]; f=high[z]; if (i<32) { s=z<18?0:z<24?1:z<34?2:z<46?3:z<68?4:z<90?5:6; x=BOX[s]; f=f>64?64:f; y=112+f-x; thing(s,0,o-(x>>1),y,A(hit[i]>22&&hit[i]&2?2:1)); } else { f=over((u16)(kind[i])*16,z); s=z<30?3:z<60?4:5; x=BOX[s]; thing(s,1,o-(x>>1),130-f-x,A(3)); } }
	obj_end(); set(0x210B,flip?3:0); set_scroll(2,step,step>>1); set(0x420C,6); changed(); lap(4); }

/* ---- pages with letters */
static u16 colour;
static COLD void text(u8 x,u8 y,const char* t) { W(0x2116)=0x5800+((u16)y<<5)+x; while (*t) W(0x2118)=(*t++-32)|colour; }
static COLD void number(u8 x,u8 y,u16 v,u8 point) { /* ends at x */ char b[8]; u8 n=7,k=0; b[7]=0; do { b[--n]='0'+(u8)(v%10); v/=10; if (++k==point) b[--n]='.'; } while (v||k<=point); text(x-(7-n),y,b+n); }
static COLD void hex(u8 x,u8 y,u32 v) { char b[9]; u8 i=8,d; b[8]=0; while (i) { d=(u8)v&15; b[--i]=d<10?'0'+d:'A'+d-10; v>>=4; } text(x,y,b); }
static COLD void big(u8 x,u8 y,u8 from,u8 n) { for (;n;--n,++from,x+=2) { u16 t=(64+from*4)|colour,a=0x5800+((u16)y<<5)+x; W(0x2116)=a; W(0x2118)=t; W(0x2118)=t+1; W(0x2116)=a+32; W(0x2118)=t+2; W(0x2118)=t+3; } }
static COLD void page(void) { blank(); wipe(0x5800,0x1000); vram(0,LETTERS); vram(0x400,LARGE); palette(PAL_PAGE); P(0x2115)=0x80; P(0x2105)=1; P(0x2107)=0x58; P(0x210B)=0; P(0x212C)=1; scroll(0,0,0); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static u32 check; static u16 whole; static u16 fps[4]; static u8 low[4];
#ifdef TIME
static u16 lap_from; static void lap(u8 k) { u16 q=now()-lap_from,l; (void)P(0x2137); l=P(0x213D); l|=(P(0x213D)&1)<<8; (void)P(0x213F); l+=q*262; W(0x2181)=0x7000+k*0x400+step*2; P(0x2183)=0; P(0x2180)=l; P(0x2180)=l>>8; }
#else
#define lap(k)
#endif
static COLD void scene(u8 n) { u16 start=now(),from,last; u8 worst=30,i=0; u16 t,f; blank(); P(0x2105)=1; rs=n*7919+1; step=0; flip=0; if (n==0) flight_in(); else if (n==1) race_in(); else if (n==2) crowd_in(); else battle_in();
	while (now()-start<SETUP); from=last=now(); start=PART<0?start:last-SETUP; for (;step<STEPS[n];++step) {  if (n==0) { flight();  flight_out(); } else if (n==1) { race();  race_out(); } else if (n==2) { crowd();  crowd_out(); } else {
#ifdef TIME
lap_from=last;
#endif
battle(); lap(0); battle_out(); }
#ifdef TIME
		{ u16 q=now()-last,l; (void)P(0x2137); l=P(0x213D); l|=(P(0x213D)&1)<<8; (void)P(0x213F); l+=q*262; W(0x2181)=0x6000+n*0x400+step*2; P(0x2183)=0; P(0x2180)=l; P(0x2180)=l>>8; }
#endif
		while (now()-last<TICKS[n]); last=now(); if (++i==SECOND[n]) { t=last-from; f=60*SECOND[n]/(t?t:1); if (step>30&&f<worst) worst=f; from=last; i=0; } }
	t=now()-start-SETUP; fps[n]=(u32)STEPS[n]*600/t; if (fps[n]>SECOND[n]*10) fps[n]=SECOND[n]*10; low[n]=worst<SECOND[n]?worst:SECOND[n]; for (i=0;i<nact;++i) { check=(check<<5|check>>27)^(u16)ax[i]; check=check*31+(u16)ay[i]; check=(check<<7|check>>25)+(u8)vx[i]+timer[i]; } check+=(u16)px; check^=(u32)(u16)pz<<8;
	rest(); while (now()-start<SLOT); }
static COLD void title(void) { page(); colour=0x400; big(12,5,0,4); big(7,8,5,9); colour=0; text(2,13,"FOUR SCENES, 10 SECONDS EACH."); text(2,15,"IT PLAYS BY ITSELF, NOTHING"); text(2,17,"TO PRESS."); colour=0x800; text(2,20,"TAKE THE TIME WITH A WATCH"); text(2,22,"FROM THE FIRST SCENE TO THE"); text(2,24,"RESULTS."); colour=0xC00; text(2,26,"VERSION"); number(11,26,VERSION,0); P(0x2100)=15; }
static COLD void result(void) { u8 i; P(0x2140)=2; page(); colour=0x400; big(9,2,14,7); colour=0xC00; text(2,6,"SCENE     GAME FPS   LOWEST"); colour=0; for (i=0;i<4;++i) { text(2,8+i*2,NAME[i]); number(20,8+i*2,fps[i],1); number(29,8+i*2,low[i],0); } colour=0x800; text(2,17,"AT FULL SPEED:      SECONDS"); number(21,17,(u32)whole*100/601,1); text(2,19,"SCORE = THAT X 1000 / YOURS"); colour=0; text(2,22,"SAME RUN CHECK"); hex(17,22,check); colour=check==EXPECT?0x1000:0x1400; text(2,24,check==EXPECT?"AS IT SHOULD BE":"DIFFERENT FROM VERSION 3!"); colour=0xC00; text(2,26,"VERSION"); number(11,26,VERSION,0); P(0x2100)=15; for (;;); }
int main(void) { u16 i; u8 k; blank(); sound_on(); title(); P(0x2140)=1; i=now(); if (PART>=0) for (;;) scene(PART); while (now()-i<240); i=now(); for (k=0;k<4;++k) scene(k); whole=now()-i; result(); }
