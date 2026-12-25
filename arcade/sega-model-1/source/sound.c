/* sound.c : the program of the sound processor (68000 at 10 MHz, two sample chips; the FM chip only gives the time). It plays the tune and obeys the signs that come over the serial line: 80 quiet, 81 tune, 90 small bang, 91 big bang */
typedef unsigned char u8; typedef unsigned short u16; typedef signed char s8; typedef volatile u8 vu8; typedef unsigned u32;
static u16 BOX[4]; /* 0 song, 1 count of the bangs, 2 which, 3 how loud */
#define PCM(r) (*(vu8*)(0xC40001+(r)*2))
#define YM(r) (*(vu8*)(0xD00001+(r)*2))
#define LINE(r) (*(vu8*)(0xC20001+(r)*2))
static const u16 FNS[12]={0,61,125,194,266,343,424,510,602,698,801,909};
/* what sounds: the numbers of pack.py's table of samples */
enum { BASS,CHORDS,LEAD,LEADHIGH,ECHO,ECHOHIGH,DRUM,SNARE,HAT,BANG };
static u8 gate[28]; static u16 beat,song,bangs;
static const u8 CHORD[8][4]={{45,48,52,57},{41,45,48,53},{36,43,48,52},{43,47,50,55},{45,48,52,57},{41,45,50,53},{40,44,47,52},{45,48,52,57}};
static const s8 TUNE[64]={12,0,15,0,16,0,19,16, 17,0,12,0,9,0,12,0, 16,0,19,0,24,0,19,16, 14,0,19,0,23,0,14,0, 12,12,15,0,16,0,24,16, 17,0,21,0,26,0,21,0, 23,0,20,0,16,0,14,11, 12,0,16,0,21,0,24,0};
static void set(int v,int r,int d) { PCM(1)=v+((u16)v*(u16)37>>8); PCM(2)=r; PCM(0)=d; }
static u16 note(int n) { int o=-4; while (n>11) n-=12,o++; return (o&15)<<12|FNS[n]<<2; } /* 60: as recorded */
static void off(int v) { set(v,4,0); gate[v]=0; }
static void key(int v,int s,u16 pitch,int loud,int pan,int len) { set(v,4,0); set(v,1,s); set(v,0,pan<<4); set(v,3,pitch>>8); set(v,2,pitch&0xFC); set(v,5,(127-loud)<<1|1); set(v,4,0x80); gate[v]=len; }
static void tick(void) { int v,s,bar,q,i; for (v=0;v<28;v++) if (gate[v]&&!--gate[v]) off(v); if (BOX[0]!=song) { song=BOX[0]; beat=0; for (v=0;v<28;v++) if (v<16||v>19) off(v); }
	if (BOX[1]!=bangs) { bangs=BOX[1]; key(16+(bangs&3),BANG,BOX[2]?0x2000:0x1000,BOX[3],bangs&1?3:13,40); }
	if (!song) return; s=beat++; if (s&3) return; s>>=2; bar=s>>3&7; q=s&63; if (TUNE[q]) { v=q&3; key(v,LEAD,note(48+TUNE[q]),88,2,14); key(4+v,LEADHIGH,note(60+TUNE[q])+8,80,14,14); }
	q=(s-3)&63; if (s>3&&TUNE[q]) { v=20+(q&3); key(v,ECHO,note(48+TUNE[q]),64,4,14); key(v+4,ECHOHIGH,note(60+TUNE[q]),64,12,14); } /* the echo */
	if (!(s&7)) for (i=0;i<4;i++) key(8+i,CHORDS,note(CHORD[bar][i]+12),70,i&1?12:4,30); if (!(s&1)) key(12+(s>>1&1),BASS,note(CHORD[bar][0]-12+(s&2?12:0)),96,0,7);
	if (!(s&3)) key(14,DRUM,0x1000,122,0,30); if ((s&3)==2) key(15,SNARE,0x1000,100,1,30); if (s&1) key(15,HAT,0x2400,70,15,3); }
static void listen(void) { while (LINE(1)&2) { u8 c=LINE(0); if (c==0x80) BOX[0]=0; if (c==0x81) BOX[0]=1; if (c==0x90||c==0x91) { BOX[2]=c&1?0:1; BOX[3]=c&1?120:104; ++BOX[1]; } } }
static void ym(int r,int d) { while (YM(0)&0x80); YM(0)=r; while (YM(0)&0x80); YM(1)=d; }
void sound(void) { int v; for (v=0;v<4;v++) BOX[v]=0; beat=song=bangs=0; LINE(1)=0; LINE(1)=0; LINE(1)=0; LINE(1)=0x40; LINE(1)=0x4E; LINE(1)=0x37; for (v=0;v<28;v++) { off(v); set(v,5,0xFF); } ym(0x26,256-116); ym(0x27,0x2A);
	for (;;) { while (!(YM(0)&2)) listen(); ym(0x27,0x2A); listen(); tick(); } } /* 2304 / 8 MHz * 116: 30 times a second */
