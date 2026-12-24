/* sound.c : the program of the sound processor (68000). It plays the tune by the sound chip's own clock and obeys the signs that come over the MIDI line: 80 quiet, 81 tune, 90 small bang, 91 big bang */
typedef unsigned char u8; typedef unsigned short u16; typedef short s16; typedef signed char s8; typedef volatile u16 vu16; typedef unsigned u32;
static u16 BOX[4]; /* 0 song, 1 count of the bangs, 2 how high, 3 how loud */
#define SLOT(v,r) (*(vu16*)(0x100000+((u32)(v)<<5)+(r)))
#define SCSP(r) (*(vu16*)(0x100400+(r)))
static const u16 FNS[12]={0,61,125,194,266,343,424,510,602,698,801,909};
static const u16 AT[6]={0x2000,0x2070,0x20E0,0x2150,0x31B8,0x4220}, LEN[6]={112,112,112,4200,4200,11200};
static u8 gate[32]; static void listen(void); static u16 beat,song,bangs,seed;
static const u8 CHORD[8][4]={{45,48,52,57},{41,45,48,53},{36,43,48,52},{43,47,50,55},{45,48,52,57},{41,45,50,53},{40,44,47,52},{45,48,52,57}};
static const s8 TUNE[64]={12,0,15,0,16,0,19,16, 17,0,12,0,9,0,12,0, 16,0,19,0,24,0,19,16, 14,0,19,0,23,0,14,0, 12,12,15,0,16,0,24,16, 17,0,21,0,26,0,21,0, 23,0,20,0,16,0,14,11, 12,0,16,0,21,0,24,0};
static u16 note(int n) { int o=-5; while (n>11) n-=12,o++; return (o&15)<<11|FNS[n]; } /* 60: as recorded */
static void off(int v) { SLOT(v,0)=0x1000|(SLOT(v,0)&0x07FF); gate[v]=0; }
static void key(int v,int s,u16 pitch,int loud,int pan,u16 e1,u16 e2,int len) { off(v); u16 lp=s<3?0x30:0x10; SLOT(v,2)=AT[s]; SLOT(v,4)=0; SLOT(v,6)=LEN[s]-1; SLOT(v,8)=e1; SLOT(v,10)=e2; SLOT(v,12)=255-loud; SLOT(v,14)=0; SLOT(v,16)=pitch; SLOT(v,18)=0; SLOT(v,20)=0; SLOT(v,22)=7<<13|pan<<8; SLOT(v,0)=0x1800|lp; gate[v]=len; }
#define E1(a,d1,d2) ((d2)<<11|(d1)<<6|(a))
#define E2(dl,r) ((dl)<<5|(r))
static void tick(void) { for (int v=0;v<32;v++) if (gate[v]&&!--gate[v]) off(v); if (BOX[0]!=song) { song=BOX[0]; beat=0; for (int v=0;v<24;v++) off(v); }
	if (BOX[1]!=bangs) { bangs=BOX[1]; key(18+(bangs&3),5,BOX[2],BOX[3],bangs&1?0x06:0x16,E1(31,4,4),E2(20,14),40); }
	if (!song) return; int s=beat++; if (s&3) return; s>>=2; int bar=s>>3&7,q=s&63; if (TUNE[q]) { int v=q&3; key(v,2,note(48+TUNE[q]),214,0x04,E1(31,10,9),E2(8,17),14); key(4+v,0,note(60+TUNE[q])+2,206,0x14,E1(31,10,9),E2(8,17),14); }
	q=s-3&63; if (s>3&&TUNE[q]) { int v=24+(q&3); key(v,2,note(48+TUNE[q]),190,0x0A,E1(28,10,9),E2(8,16),14); key(v+4,1,note(60+TUNE[q]),190,0x1A,E1(28,10,9),E2(8,16),14); } /* the echo */
	if (!(s&7)) for (int i=0;i<4;i++) key(8+i,1,note(CHORD[bar][i]+12),196,i&1?0x18:0x08,E1(14,3,2),E2(4,12),30); if (!(s&1)) key(12+(s>>1&1),0,note(CHORD[bar][0]-12+(s&2?12:0)),222,0,E1(31,8,7),E2(6,16),7);
	if (!(s&3)) key(14,3,0,250,0,E1(31,0,0),E2(0,31),30); if ((s&3)==2) key(15,4,0,226,0x02,E1(31,0,0),E2(0,31),30); key(16+(s&1),4,1<<11|256,196,0x12,E1(31,12,12),E2(10,20),20); (void)seed; }
static void listen(void) { u16 c; while (SCSP(0x20)&8) { SCSP(0x22)=8; c=SCSP(4); if (c&0x100) return; c&=255; if (c==0x80) BOX[0]=0; if (c==0x81) BOX[0]=1; if (c==0x90||c==0x91) { BOX[2]=c&1?0:1<<11; BOX[3]=c&1?240:200; ++BOX[1]; } } }
void sound(void) { for (int i=0;i<4;i++) BOX[i]=0; SCSP(0)=0x020E; for (int v=0;v<32;v++) { gate[v]=0; for (int r=0;r<24;r+=2) SLOT(v,r)=0; SLOT(v,0)=0x1000; } beat=song=bangs=0; SCSP(0x1E)=0; SCSP(0x18)=3<<8|72; SCSP(0x22)=0x7FF; for (;;) { while (!(SCSP(0x20)&0x40)); SCSP(0x18)=3<<8|72; SCSP(0x22)=0x40; listen(); tick(); } } /* 44100 / 8 / 184: 30 times a second */
