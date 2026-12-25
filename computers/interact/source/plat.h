/* plat.h : Interact Family Computer and Hector 1. The picture is made of 64 by 36 blocks of 2 by 2 points, the outer four on each side are not seen. Under it a line of letters */
#ifndef PLAT
#define PLAT
#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 36
#define SB 8
#define PAGES 16
#define HZ 50
#define MACHINE "INTERACT"
#define OWNDRAW
void poll(void);
#define ASK poll()
#ifndef T_FLIGHT
#define T_FLIGHT 26
#define T_RACE 22
#define T_CROWD 20
#define T_BATTLE 19
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0x1DE6838DUL
#endif
