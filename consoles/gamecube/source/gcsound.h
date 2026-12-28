/* gcsound.h : the Dreamcast's sound processor program (sound7.c) as a part of the game: unpacks the same music (4 bits a sample, stereo, 32000 Hz), adds the echo of a small room, plays it */
__asm__(".section .rodata\n.balign 32\n.globl track\ntrack: .incbin \"music.adp\"\n.balign 32\n.globl track_end\ntrack_end:\n.text\n");
extern const u8 track[],track_end[];
#define SAMPLES 1024
static s16 ring[2][SAMPLES*2] __attribute__((aligned(32))); static int side; static volatile u32 run_,from_;
static const int grow[8]={230,230,230,230,307,409,512,614}; static int value[2],width[2],room[2][2048],q_; static u32 at_,seen_;
static void fill(s16* out) { u32 end=(track_end-track)&~127u; if (seen_!=run_) { seen_=run_; at_=from_; for (int c=0;c<2;c++) { value[c]=0; width[c]=127; } }
	for (int c=0;c<2;c++) { const u8* p=track+at_; int x=value[c],s=width[c],shift=c*4,q=q_; int* r=room[c]; u32 at=at_;
		for (int i=0;i<SAMPLES;i++) { if (seen_&&at<end) { int n=*p++>>shift,k=n&7,e=(1+2*k)*s>>3; at++; if (n&8) { x-=e; if (x<-32768) x=-32768; } else { x+=e; if (x>32767) x=32767; } s=s*grow[k]>>8; if (s<127) s=127; if (s>24576) s=24576; } else x-=x>>6;
				int back=r[q],y=x+(back>>3); r[q]=(x>>1)+(back>>2); q=(q+1)&2047; if (y>32767) y=32767; if (y<-32768) y=-32768; out[i*2+(c^1)]=y; }
		value[c]=x; width[c]=s; if (c) { q_=q; at_=at; } } }
static void next(void) { AUDIO_InitDMA((u32)ring[side],sizeof ring[0]); side^=1; fill(ring[side]); DCFlushRange(ring[side],sizeof ring[0]); }
static void sound_start(void) { AUDIO_SetDSPSampleRate(AI_SAMPLERATE_32KHZ); AUDIO_RegisterDMACallback(next); AUDIO_InitDMA((u32)ring[0],sizeof ring[0]); AUDIO_StartDMA(); }
static void play(float second) { from_=(u32)(int)(second*250)*128; run_++; }
