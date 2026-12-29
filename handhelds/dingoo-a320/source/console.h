/* console.h : what the Dingoo's own system gives: the picture, the clock, the sound and files. And the letters that are written over a picture */
typedef struct { u32 rate; u16 bits; u8 channels,volume; } Sound;
u16* lcd_get_frame(void); void lcd_set_frame(void); u32 GetTickCount(void); void udelay(u32); void* waveout_open(const Sound*); int waveout_can_write(void*); int waveout_write(void*,const void*,u32);
void* fsys_fopen(const char*,const char*); int fsys_fread(void*,u32,u32,void*); int fsys_fwrite(const void*,u32,u32,void*); int fsys_fclose(void*);

/* ---- the clock, 60 ticks a second, and the music: one piece of sound for each tick, made a little ahead ---- */
static u32 clock0; static u32 now_tick(void) { return (GetTickCount()-clock0)*3/50000; }
#define RATE 24000
#define PIECE (RATE/60)
static void* wave; static u32 made; static s32 song_at,song_end; static u32 song_tick; static s16 piece[PIECE];
static void sound(void) { s32 at=song_at+(s32)(made-song_tick-1)*PIECE; for (int k=0;k<PIECE;k++,at++) piece[k]=at>=song_at&&at<song_end&&at<MUSIC_LEN?music[at]:0; waveout_write(wave,piece,sizeof piece); }
static void listen(void) { u32 n=now_tick(); if ((s32)(made-n)<0) made=n; while ((s32)(made-now_tick())<4&&waveout_can_write(wave)) { made++; sound(); } }
/* from now on: the music between these two seconds, in tenths */
static void song(int from,int to) { song_tick=now_tick(); made=song_tick; song_at=from*(RATE/10); song_end=to*(RATE/10); }
static void until(u32 t) { listen(); while ((s32)(t-now_tick())>0) { u32 us=t*50000/3-(GetTickCount()-clock0); if (us>16000) us=16000; udelay(us<20?20:us); listen(); } }

/* ---- letters: 8 by 12 dots, 7 from letter to letter ---- */
#define RGB(r,g,b) (u16)(((r)>>3)<<11|((g)>>2)<<5|((b)>>3))
static int length(const char* t) { int n=0; while (t[n]) n++; return n; }
static void letters_(int x,int y,const char* t,int c,int big,int dim) { for (;*t;t++,x+=7*big) { int g=*t-32; if (g<=0||g>95) continue; for (int r=0;r<12;r++) for (int b=font[g][r],i=0;b;b>>=1,i++) if (b&1) for (int j=0;j<big*big;j++) { int X=x+i*big+j%big,Y=y+r*big+j/big; if ((u32)X<320&&(u32)Y<240) frame_[Y*320+X]=dim?(frame_[Y*320+X]>>1)&0x7BEF:c; } } }
static void put(int x,int y,const char* t,int c) { letters_(x+1,y+1,t,0,1,1); letters_(x,y,t,c,1,0); }
static void put_big(int x,int y,const char* t,int c) { letters_(x+2,y+2,t,0,2,1); letters_(x,y,t,c,2,0); }
static void middle(int y,const char* t,int c) { put((320-length(t)*7)/2+1,y,t,c); }
#define C_GREY RGB(0xb8,0xa8,0xb0)
#define C_BONE RGB(0xf0,0xe4,0xc8)
#define C_GOLD RGB(0xff,0xd0,0x40)
#define C_ROSE RGB(0xe0,0x70,0x8c)

/* ---- the last and the best score, in a file beside the game ---- */
static s32 kept[2]; /* last, best; 0: none */
static void load_kept(void) { void* f=fsys_fopen("purmark.sav","rb"); if (!f) return; u32 b[3]; if (fsys_fread(b,4,3,f)==3&&b[2]==(b[0]^b[1]^0x4B524D50)&&b[0]<=1000&&b[1]<=1000) { kept[0]=b[0]; kept[1]=b[1]; } fsys_fclose(f); }
static void save_kept(void) { void* f=fsys_fopen("purmark.sav","wb"); if (!f) return; u32 b[3]={kept[0],kept[1],kept[0]^kept[1]^0x4B524D50}; fsys_fwrite(b,4,3,f); fsys_fclose(f); }
