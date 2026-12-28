/* ps4sound.h : the Dreamcast's sound processor program (sound7.c) as a part of the game: unpacks the same music (4 bits a sample, stereo, 32000 Hz), adds the echo of a small room.
   The PlayStation 4 plays 48000 samples a second only, so three are made of every two. */
__asm__(".section .rodata\n.balign 32\n.globl track\ntrack: .incbin \"music.adp\"\n.balign 32\n.globl track_end\ntrack_end:\n.text\n");
extern const u8 track[],track_end[];
static volatile u32 go_,from_;
static const int grow[8]={230,230,230,230,307,409,512,614}; static int value[2],width[2],room[2][2048],q_[2]; static u32 at_,seen_;
static void one_sample(s16* out) { u32 end=(track_end-track)&~127u; if (seen_!=go_) { seen_=go_; at_=from_; for (int c=0;c<2;c++) { value[c]=0; width[c]=127; } }
	for (int c=0;c<2;c++) { int x=value[c],s=width[c],q=q_[c]; int* r=room[c]; if (seen_&&at_<end) { int n=track[at_]>>(c*4),k=n&7,e=(1+2*k)*s>>3; if (n&8) { x-=e; if (x<-32768) x=-32768; } else { x+=e; if (x>32767) x=32767; } s=s*grow[k]>>8; if (s<127) s=127; if (s>24576) s=24576; } else x-=x>>6;
		int back=r[q],y=x+(back>>3); r[q]=(x>>1)+(back>>2); q_[c]=(q+1)&2047; if (y>32767) y=32767; if (y<-32768) y=-32768; out[c]=y; value[c]=x; width[c]=s; }
	if (seen_&&at_<end) at_++; }
static void fill(s16* out,int samples) { static s16 a[2],b[2]; static int phase; for (int i=0;i<samples;i++) { while (phase>=3) { a[0]=b[0]; a[1]=b[1]; one_sample(b); phase-=3; } for (int c=0;c<2;c++) out[i*2+c]=(a[c]*(3-phase)+b[c]*phase)/3; phase+=2; } }
static void sound_start(void) {
#ifndef DUMP
	p_sound(fill);
#endif
}
static void play(float second) { from_=(u32)(int)(second*250)*128; go_++; }
