/* sound.c : the program of the sound processor (Z80, 3.58 MHz). The music is a recording: the sample chip plays one piece for the title and one for each scene. The FM chip only keeps the time */
typedef unsigned char u8;
#define FM_A (*(volatile u8*)0xF000)
#define FM_D (*(volatile u8*)0xF001)
#define PCM (*(volatile u8*)0xF002)
#define BANK (*(volatile u8*)0xF004)
#define PIN7 (*(volatile u8*)0xF006)
#define LATCH (*(volatile u8*)0xF008)
#ifndef SOFT
#define SOFT 0 /* steps of 3 dB down. The same piece plays on two or three voices of the chip at once, in step: that makes every scene -20 LUFS */
#endif
static void ym(u8 a,u8 d) { while (FM_D&0x80); FM_A=a; while (FM_D&0x80); FM_D=d; }
static u8 was;
void each(void) __critical __interrupt(0) { u8 l=LATCH; ym(0x14,0x2A); if (l==was) return; was=l; PCM=0x78; if (l&0x10) { PCM=0x80|((l&3)+2); PCM=((l&3)==2?0x30:0x70)|SOFT; } else if (l==1) { PCM=0x81; PCM=0x30|SOFT; } }
void main(void) { u8 i; BANK=0; PIN7=1; PCM=0x78; ym(1,2); ym(1,0); ym(0x0F,0); for (i=0;i<8;++i) ym(8,i); was=0; ym(0x12,198); ym(0x14,0x2A); __asm__("im 1\n ei"); for (;;) ; }
