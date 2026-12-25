/* plat.h : Transam Triton. The picture is made of 64 by 30 blocks, two in every letter. Under it a line of letters. The computer has no clock that a program could read, so now() waits, and every step adds the time that it takes on the real speed of the processor */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 32
#define SB 8
#define PAGES 16
#define HZ 250
#define MACHINE "TRITON"
#define OWNDRAW
#ifndef T_FLIGHT
#define T_FLIGHT 96
#define T_RACE 89
#define T_CROWD 86
#define T_BATTLE 75
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0xB79EE29BUL
#endif
