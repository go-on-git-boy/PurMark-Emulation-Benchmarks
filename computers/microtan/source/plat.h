/* plat.h : Microtan 65. The picture is made of 64 by 60 blocks, eight in each sign of the 32 by 16, under it a line of letters */
#ifndef PLAT
#define PLAT
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 60
#define SB 8
#define PAGES 16
#define HZ 50
#define MACHINE "MICROTAN 65"
#define OWNDRAW
void poll(void);
#define ASK poll()
#ifndef T_FLIGHT
#define T_FLIGHT 22
#define T_RACE 24
#define T_CROWD 19
#define T_BATTLE 20
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n); void song(u8 on); void hush(void);
#endif
#ifndef EXPECT
#define EXPECT 0x9FE0F5D5UL
#endif
