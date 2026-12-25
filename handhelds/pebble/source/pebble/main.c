/* main.c : "Pebble Benchmark" for the first Pebble watch (STM32F205, Cortex-M3, screen of 144 x 168 points in black and white). It runs without any other system.
   The watch has no loudspeaker, so there is no sound. No library but the compiler's own. */
#include <string.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef signed short s16; typedef signed int s32;
#define W_ 144
#define H_ 168
#define HOT __attribute__((optimize("O3")))
#include "../game.h"
#include "../mono.h"
#define REG(a) (*(volatile u32*)(a))
#define RCC(o) REG(0x40023800+(o))
#define FLASH_ACR REG(0x40023c00)
#define TIM2(o) REG(0x40000000+(o))
#define SPI2(o) REG(0x40003800+(o))
#define GPIOB(o) REG(0x40020400+(o))
static void tone_(u8 v) { (void)v; }

/* ---- the clock: timer 2 calls beat() 32 times a second ---- */
static volatile u8 beats;
static void beat(void) { TIM2(0x10)=0; beats++; (void)TIM2(0x10); }
static void halt_(void) { static u8 seen; if (seen!=beats) { seen++; tick++; } }

/* ---- the screen: a memory display on the second serial bus; it is built in upside down. A line is sent as its number, 18 bytes and a zero; lowest bit first ---- */
static u8 turned[256];
static void send(u8 v) { while (!(SPI2(8)&2)) { } SPI2(12)=v; }
HOT static void flip_(void) { GPIOB(0x18)=1u<<12; send(0x80); for (int y=0;y<H_;y++) { const u8 *a=ink+(H_-1-y)*18+17,*b=a+PLANE; send(turned[y+1]); for (int x=0;x<18;x++,a--,b--) send(turned[(u8)~mono(*a,*b,H_-1-y)]); send(0); } send(0); while (SPI2(8)&0x80) { } GPIOB(0x18)=1u<<28; halt_(); }

int main(void) { for (int i=0;i<256;i++) for (int k=0;k<8;k++) if (i>>k&1) turned[i]|=(u8)(128>>k);
	RCC(0x40)|=1u<<28; FLASH_ACR=0x703; RCC(4)=16|240<<6|5<<24; RCC(0)|=1u<<24; for (int i=0;i<100000&&!(RCC(0)&1u<<25);i++) { } RCC(8)=5<<10|4<<13; RCC(8)|=2; for (int i=0;i<100000&&(RCC(8)&12)!=8;i++) { } /* 120 MHz from the clock inside */
	RCC(0x30)|=2; RCC(0x40)|=1|1<<14; GPIOB(0)=(GPIOB(0)&~(3u<<24|3u<<26|3u<<30))|1u<<24|2u<<26|2u<<30; GPIOB(0x24)=(GPIOB(0x24)&~0xf0f00000u)|0x50500000u;
	SPI2(0)=0x0344|2<<3; TIM2(0x28)=1874; TIM2(0x2c)=999; TIM2(0x14)=1; TIM2(0x10)=0; TIM2(0xc)=1; TIM2(0)=1; REG(0xe000e100)=1u<<28;
	main_(); for (;;) halt_(); }

/* ---- the table the processor starts from ---- */
extern u32 stack_top[],data_from[],data_start[],data_end[],bss_start[],bss_end[];
static void begin_(void) { u32 *s=data_from,*d=data_start; while (d<data_end) *d++=*s++; for (d=bss_start;d<bss_end;) *d++=0; main(); for (;;) { } }
static void stuck(void) { for (;;) { } }
__attribute__((section(".vectors"),used)) static void* const vectors[16+29]={stack_top,(void*)begin_,(void*)stuck,(void*)stuck,(void*)stuck,(void*)stuck,(void*)stuck,0,0,0,0,(void*)stuck,(void*)stuck,0,(void*)stuck,(void*)stuck,[16+28]=(void*)beat};
