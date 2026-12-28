/* ps2sound.h : the music, played by the second processor (iop.c). The Dreamcast's own recording, packed anew for this console's sound chip when the game is built (track.py),
   with the same echo of a small room that the Dreamcast's sound program adds. The sound chip has room for all of it; a small program there only starts it at the wanted place. */
__asm__(".section .data\n.balign 64\n.globl track\ntrack: .incbin \"track.bin\"\n.balign 64\n.globl track_end\ntrack_end:\n.text\n");
extern const u8 track[],track_end[];
extern unsigned char sound_irx[]; extern unsigned int size_sound_irx;
#define SPUAT 0x10000u
#define PIECE 0x8000
static SifRpcClientData_t cd_; static u32 msg_[(PIECE+64)/4] __attribute__((aligned(64))); static u32 half_;
static void sound_start(void) { SifExecModuleBuffer(sound_irx,size_sound_irx,0,0,0);
	do { if (SifBindRpc(&cd_,0x50555231,0)<0) for (;;); { volatile int i; for (i=0;i<10000;i++); } } while (!cd_.server);
	u32 all=track_end-track; half_=all/2;
	for (u32 at=0;at<all;at+=PIECE) { u32 n=all-at<PIECE?all-at:PIECE; msg_[0]=SPUAT+at; msg_[1]=n; memcpy(msg_+16,track+at,n); SifCallRpc(&cd_,1,0,msg_,(64+n+63)&~63,msg_,64,0,0); } }
static void play(float second) { static u32 m[16] __attribute__((aligned(64))); u32 at=((u32)(int)(second*32000)/28)*16; if (at>=half_) return; m[0]=SPUAT+at; m[1]=SPUAT+half_+at; SifCallRpc(&cd_,2,SIF_RPC_M_NOWAIT,m,64,0,0,0,0); }
