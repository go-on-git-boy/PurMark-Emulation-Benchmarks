/* console_vb.c : Nintendo Virtual Boy. 384 x 224, both eyes the same flat picture, one layer of 8 x 8 tiles from the 2048 in picture memory, two maps that take turns, the sparks as objects.
   The console has no channel for recorded sound: five of its wave channels hold one fixed value each, and their volumes, set 12500 times a second by the timer, add up to the recording.
   The timer's rate is measured against the screen's pictures at the start, so the game's 60 steps a second and the music don't depend on it */
#define R16(a) (*(volatile u16*)(a))
#define R8(a) (*(volatile u8*)(a))
#define VIP(n) R16(0x0005F800+(n))
#define VSU(n) R8(0x01000000+(n))
#define HW(n) R8(0x02000000+(n))
#define CHR 0x00078000
#define MAP(n) (0x00020000+(n)*0x2000)
#define WORLD(n) (0x0003D800+(n)*32)
#define OAM 0x0003E000
#define SPARK_TILE 2047
#define MAP_ROWS 28
extern const u8 filmdata[],musicdata[],voltable[];
volatile u16 ticks;
static volatile u32_ counted,pos; static volatile u8 playing; static u32_ step_s,tick_s,tick_part; static u32_ ramp; /* pos: place in the recording, 20 bits and 12 behind the point */
static u16 shadow[MAP_ROWS*64]; static u8 front;
/* ---- the timer: one value of the recording, and the 60 steps a second */
void timer_c(void) { u32_ s; const u8* v;
	HW(0x20)=0x11; HW(0x20)=0x19; /* interrupt off and on again: that clears it, the count goes on */
	counted++; if (ramp<(128u<<5)) { ramp++; s=ramp>>5; goto out; } /* at the start the channels come up to the middle slowly, without a click */
	if (!step_s) return;
	tick_part+=tick_s; if (tick_part>=0x10000) { tick_part-=0x10000; ticks++; }
	if (playing) { u32_ i=pos>>12; if (i<MUSIC_BYTES) { s=musicdata[i]; pos+=step_s; } else s=128; }
	else s=128;
out:	v=voltable+(s<<3); VSU(0x404)=v[0]; VSU(0x444)=v[1]; VSU(0x484)=v[2]; VSU(0x4C4)=v[3]; VSU(0x504)=v[4]; }
static void wait_frame(void) { VIP(0x04)=0x0010; while (!(VIP(0x00)&0x0010)) ; }
static void sound_start(void) { static const u8 weight[5]={63,63,62,59,53}; u8 i,k; u16 n; u32_ c;
	VSU(0x580)=1; for (k=0;k<5;k++) for (i=0;i<32;i++) VSU(k*0x80+i*4)=weight[k];
	for (k=0;k<6;k++) { u32_ a=0x400+k*0x40; VSU(a)=0; VSU(a+4)=0; VSU(a+8)=0; VSU(a+12)=4; VSU(a+0x10)=0xF0; VSU(a+0x14)=0; VSU(a+0x18)=k; }
	for (k=0;k<5;k++) VSU(0x400+k*0x40)=0x80;
	HW(0x20)=0; HW(0x18)=4; HW(0x1C)=0; HW(0x20)=0x19; __asm__ volatile("ldsr r0,psw"); __asm__ volatile("cli");
	wait_frame(); c=counted; for (n=0;n<25;n++) wait_frame(); c=counted-c; /* 25 pictures of 397824 cycles: 0.49728 s */
	while (ramp<(128u<<5)) ; tick_s=1955389ul/c; step_s=(6216ul<<12)/c; }
void con_start(void) { u32_ i; HW(0x24)=1; VIP(0x42)=1; VIP(0x02)=0; VIP(0x04)=0xFFFF; VIP(0x24)=0; VIP(0x26)=0; VIP(0x28)=0; VIP(0x2A)=0; VIP(0x2E)=0; VIP(0x70)=0; VIP(0x60)=0; VIP(0x68)=0;
	for (i=0;i<256;i++) R16(0x3DC00+i*2)=R16(0x3DE00+i*2)=i<20?0xFE:0xFE - (i-20)/2; /* how long each column shines */
	for (i=0;i<0x8000;i+=2) R16(CHR+i)=0; for (i=0;i<0x4000;i+=2) R16(MAP(0)+i)=0; for (i=0;i<128*8;i+=2) R16(OAM+i)=0;
	{ static const u16 dot[8]={0,0,0,0x03C0,0x03C0,0,0,0}; for (i=0;i<8;i++) R16(CHR+SPARK_TILE*16+i*2)=dot[i]; }
	for (i=0;i<32*32;i+=2) R16(WORLD(0)+i)=0;
	{ volatile u16* w=(volatile u16*)WORLD(31); w[0]=0xC000; w[1]=0; w[2]=0; w[3]=0; w[4]=0; w[5]=0; w[6]=0; w[7]=383; w[8]=223; w[9]=0; w[10]=0; }
	{ volatile u16* w=(volatile u16*)WORLD(30); w[0]=0xF000; }
	R16(WORLD(29))=0x0040;
	VIP(0x48)=0; VIP(0x4A)=0; VIP(0x4C)=0; VIP(0x4E)=NB;
	VIP(0x22)=0x0302; VIP(0x42)=2; sound_start(); }
/* dark: the screen's lights go out at once. Else the tiles of the next scene would be seen while they are sent, the picture chip still draws the old map with them */
static void drawn(void) { VIP(0x04)=0x4000; while (!(VIP(0x00)&0x4000)) ; }
static void lights(u8 on) { VIP(0x24)=on?40:0; VIP(0x26)=on?80:0; VIP(0x28)=on?8:0; }
void con_screen(u8 on) { if (!on) lights(0); VIP(0x60)=on?0xE4:0; VIP(0x68)=on?0xE4:0; if (on) { drawn(); wait_frame(); lights(1); } }
void con_colors(const u8* p) { (void)p; }
void con_wait(void) { static u16 seen; while (ticks==seen) ; seen++; if ((u16)(ticks-seen)>1) seen=ticks; }
void con_music(void) { playing=0; pos=0; playing=1; }
const u8* con_film(unsigned long at) { return filmdata+at; }
const u8* con_next_bank(void) { return filmdata; } /* no banks: the whole cartridge is in the address space */
void con_tiles(u16 slot,const u8* d,u8 n) { volatile u16* o=(volatile u16*)(CHR+((u32_)slot<<4)); const u16* s=(const u16*)d; u16 k=(u16)n<<3; while (k) { o[0]=s[0]; o[1]=s[1]; o[2]=s[2]; o[3]=s[3]; o+=4; s+=4; k-=4; } }
void con_map(u16 cell,const u8* d,u8 n) { const u16* s=(const u16*)d; while (n--) { shadow[cell]=*s; R16(MAP(front)+((u32_)cell<<1))=*s; cell++; s++; } }
#define FAST_TILES
#define FAST_MAP
extern u8 turn_;
const u8* con_film_tiles(const u8* p) { for (;;) { u8 op=p[0]; if (op==1) { u8 n=p[1]; con_tiles(p[2]|(u16)p[3]<<8,p+4,n); p+=4+(u16)n*16; } else { turn_=1; return p+2; } } }
/* the changes go into the map in the console's memory, that one whole into the map that isn't shown, and then the two swap: between two drawings of the picture chip */
const u8* con_film_map(const u8* p) { for (;;) { u8 op=p[0]; if (op==2) { u8 n=p[1],k; u16 at=p[2]|(u16)p[3]<<8; const u16* s=(const u16*)(p+4); for (k=0;k<n;k++) shadow[at+k]=s[k]; p+=4+(u16)n*2; } else break; }
	{ u8 back=front^1; volatile u16* o=(volatile u16*)MAP(back); u16 i; for (i=0;i<MAP_ROWS*64;i+=4) { o[i]=shadow[i]; o[i+1]=shadow[i+1]; o[i+2]=shadow[i+2]; o[i+3]=shadow[i+3]; }
		while (VIP(0x40)&0x000C) ; front=back; R16(WORLD(31))=0xC000|back; }
	return p+2; }
void con_sparks(void) { u8 i; volatile u16* o=(volatile u16*)(OAM+8); for (i=0;i<NB;i++,o+=4) { u16 x=xh[i],y=yh[i]; if (!life[i]) { o[1]=0; continue; } o[0]=(u16)((x<<1)+(x>>2)+(x>>3)+(x>>5)-4); o[2]=(u16)(y+(y>>5)-4); o[3]=SPARK_TILE; o[1]=0xC000; } }
