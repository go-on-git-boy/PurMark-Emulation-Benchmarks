/* sound.c : the music and the noises, played by the second processor on the voices of the sound chip. It goes by the picture changes, as the scenes do.
   Core 0 has the music (24 voices), core 1 the noises. */
#include "irx.h"
#include "loadcore.h"
#include "thbase.h"
#include "vblank.h"
#include "samples.h"
IRX_ID("bench_sound",1,1);
typedef volatile unsigned short vu; typedef unsigned short u16_; 
#define S(c,o) (*(vu*)(0xBF900000+(c)*0x400+(o)))
#define V(c,v,o) S(c,(v)*16+(o))
#define A(c,v,o) S(c,0x1C0+(v)*12+(o))
#define G(o) (*(vu*)(0xBF900000+(o)))
/* pitch of the half tones: 4096 plays 428.6 a second in a loop. Note 0 is A at 55 */
static const unsigned short tone[12]={526,557,590,625,662,702,743,788,834,884,937,992};
static int pitch(int n) { return tone[n%12]<<(n/12); }
static unsigned kon[2];
static void play(int c,int v,int s,int p,int l,int r,int a1,int a2) { S(c,0x1A4+(v>15?2:0))=1<<(v&15); V(c,v,0)=l*9/16; V(c,v,2)=r*9/16; V(c,v,4)=p>0x3FFF?0x3FFF:p; V(c,v,6)=a1; V(c,v,8)=a2; unsigned w=where[s]>>1; A(c,v,0)=w>>16; A(c,v,2)=w; A(c,v,4)=w>>16; A(c,v,6)=w; kon[c]|=1u<<v; }
static void off(int c,int v) { S(c,0x1A4+(v>15?2:0))=1<<(v&15); }
static void go(void) { for (int c=0;c<2;c++) { if (kon[c]&0xFFFF) S(c,0x1A0)=kon[c]; if (kon[c]>>16) S(c,0x1A2)=kon[c]>>16; kon[c]=0; } }
static void quiet(void) { for (int c=0;c<2;c++) { S(c,0x1A4)=0xFFFF; S(c,0x1A6)=0xFF; } }
/* four tunes: the basses of eight bars, major or minor, speed in pictures for a sixteenth */
static const unsigned char bass[4][8]={{12,12,19,19,17,17,12,19},{15,15,18,18,20,20,18,13},{12,12,12,12,15,15,17,10},{8,8,8,9,8,8,13,11}}, minor[4][8]={{0,0,0,0,0,0,0,0},{1,1,0,0,0,0,0,0},{1,1,1,1,0,0,0,0},{1,1,1,0,1,1,1,0}}, speed[4]={8,7,7,6};
static const unsigned char lead[4][16]={{0,99,7,99,12,99,11,7,99,4,99,7,2,99,4,99},{12,12,99,10,99,7,99,10,12,99,15,99,14,12,10,7},{0,99,99,3,99,99,7,99,10,99,7,99,3,99,5,99},{12,99,11,99,12,99,8,99,7,99,3,2,99,0,99,99}};
static void music(int k,int f,int len) { int sp=speed[k]; if (f%sp) return; int n=f/sp,st=n&15,b=(n>>4)&7,root=bass[k][b],mi=minor[k][b]; int full=n>=16||k>1;
	if (f>len-40) return;
	if (st==0) { static const unsigned char ma[4]={0,4,7,12}; for (int i=0;i<4;i++) { int q=24+root+ma[i]-(i==1&&mi); play(0,i*2+((n>>4)&1)*8,STR,pitch(q),0x0700,0x0480,0x8A8F,0x5FCF); play(0,i*2+1+((n>>4)&1)*8,STR,pitch(q)+pitch(q)/180,0x0480,0x0700,0x8A8F,0x5FCF); off(0,i*2+((n>>4)&1^1)*8); off(0,i*2+1+((n>>4)&1^1)*8); } }
	if ((k==2?(st&3)==2||st==0:(st&1)==0||k==3)) play(0,16,BASS,pitch(root+(k!=2&&(st&2)?12:0)),0x1500,0x1500,0x80CF,0x5FC9);
	if (full&&(st&3)==0&&(k!=0||(st&4)==0)) play(0,17,KICK,4096,0x2400,0x2400,0x80FF,0x1FC0);
	if (full&&(st&7)==4) play(0,18,SNARE,4096,0x1500,0x1800,0x80FF,0x1FC0);
	if (full&&((st&3)==2||(k&1))) play(0,19,HAT,4096+(st&1)*500,0x0A00,0x0600,0x80FF,0x1FC0);
	int l=lead[k][st]; if (l!=99&&(n>=8)) { play(0,20+(n&1),k==0||k==2?BELL:LEAD,pitch(36+root+l-(l==4&&mi)),0x0A00,0x0800,0x80AF,0xCF0A); play(0,22+(n&1),k==0||k==2?BELL:LEAD,pitch(36+root+l-(l==4&&mi)),0x0280,0x0480,0x99AF,0xCF0A); } }
static void noises(int k,int f) { if (k==0) { if (f==0) { play(1,0,WIND,2600,0x0C00,0x0C00,0x9FFF,0x5FCD); play(1,1,WIND,3900,0x0600,0x0900,0x9FFF,0x5FCD); } if (f%97==40) play(1,2+(f&1),WIND,5200,0x1400,0x0400,0xCAAF,0x5FCA); V(1,0,4)=2600+(f&255)*3; }
	if (k==1) { if (f==0) { play(1,4,ENG,800,0x0D00,0x0D00,0x80FF,0x5FCB); play(1,5,ENG,806,0x0A00,0x0A00,0x80FF,0x5FCB); play(1,6,WIND,1900,0x0900,0x0900,0x80FF,0x5FCB); } { int g=f%150,p=640+g*4+(f>>1); V(1,4,4)=p; V(1,5,4)=p+p/70; } if (f%110==70) play(1,7,ENG,1300,0x0200,0x0E00,0xB0AF,0x5FCA); }
	if (k==2&&f%224==0) play(1,8,WIND,7000,0x0500,0x0500,0xBFFF,0x5FCC);
	if (k==3) { if (f%50==25) play(1,10+((f/50)&3),BOOM,3400+(f%7)*200,0x2600,0x2000,0x80FF,0x1FC0); for (int i=0;i<6;i++) if (f%80==i*13+12) play(1,14+(i&1),BOOM,5200,0x1200,0x1800,0x80FF,0x1FC0); for (int i=0;i<6;i++) if (f%80==i*13) play(1,16+i,ZAP,4096+i*300,i&1?0x1000:0x0600,i&1?0x0600:0x1000,0x80FF,0x1FC0); } }
static void run(void* a) { 
	for (int c=0;c<2;c++) { S(c,0x19A)=0; } DelayThread(1000); for (int c=0;c<2;c++) S(c,0x19A)=0x8000; DelayThread(1000);
	G(0x7C0)=0xC032; G(0x7C6)=0x0900; G(0x7CA)=8; /* the digital output */
	for (int c=0;c<2;c++) { G(0x760+c*0x28)=0; G(0x762+c*0x28)=0; for (int v=0;v<24;v++) { V(c,v,0)=V(c,v,2)=0; V(c,v,4)=0; } S(c,0x180)=S(c,0x182)=S(c,0x184)=S(c,0x186)=0; S(c,0x188)=S(c,0x190)=0xFFFF; S(c,0x18A)=S(c,0x192)=0xFF; S(c,0x18C)=S(c,0x18E)=S(c,0x194)=S(c,0x196)=0; }
	S(0,0x198)=0xFF0; S(1,0x198)=0xFFC; G(0x764)=G(0x766)=G(0x768)=G(0x76A)=G(0x76C)=G(0x76E)=0; G(0x78C)=G(0x78E)=0; G(0x790)=G(0x792)=0x7FFF; G(0x794)=G(0x796)=0; quiet();
	/* the sounds go into the memory of the chip by hand */
	{ unsigned w=where[0]>>1; S(0,0x1A8)=w>>16; S(0,0x1AA)=w; for (int i=0;i<SOUNDBYTES/2;) { for (int k=0;k<32;k++) S(0,0x1AC)=smp[i++]; S(0,0x19A)=0x8010; for (int t=0;t<200&&(S(0,0x344)&0x400);t++) for (vu d=0;d<20;d++); S(0,0x19A)=0x8000; } }
	S(0,0x19A)=0xC000; S(1,0x19A)=0xC000; for (int c=0;c<2;c++) G(0x760+c*0x28)=G(0x762+c*0x28)=0x2A00;
	for (int f=0;;f++) { WaitVblankStart(); if (f<228) { if (f%8==0&&f>8) { static const unsigned char up[8]={0,7,12,16,19,16,12,7}; int n=f/8; if (f<200) play(0,20+(n&3),BELL,pitch(24+(n>>3&1?17:12)+up[n&7]),0x0800,0x0800,0x80AF,0xCE0B); } go(); continue; }
		int g=f-240-28; if (g<0) continue; int k=g/630,q=g%630; if (k<4) { if (q==600) quiet(); if (q<600) { music(k,q,600); noises(k,q); } go(); }
		else if (g>=2520+24&&g<2520+400&&g%10==4) { static const unsigned char en[12]={0,4,7,12,16,19,24,19,24,28,31,36}; int n=(g-2544)/10; if (n<12) play(0,n*2,BELL,pitch(24+en[n]),0x0A00,0x0A00,0x80AF,0xCF0E); go(); } else if (g==2520+420) quiet(); } }
int _start(int argc,char** argv) { iop_thread_t t; t.attr=TH_C; t.option=0; t.thread=run; t.stacksize=0x1000; t.priority=30; int id=CreateThread(&t); if (id>0) StartThread(id,0); return MODULE_RESIDENT_END; }
