/* plat.h : Apple I. The computer can only send letters to its screen, sixty a second, always at the end of the last line.
   So a picture goes out as eleven lines of sixteen letters, light and dark after the number of blocks (four by four for a letter), and that takes three seconds.
   The game goes on in the meantime. When a picture is out, the next one is what the game has just drawn */
#ifndef PLAT
#define PLAT
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define W 64
#define H 44
#define SB 8
#define PAGES 16
#define HZ 60
#define MACHINE "APPLE I"
#define OWNDRAW
void poll(void);
#define ASK poll()
#ifndef T_FLIGHT
#define T_FLIGHT 19
#define T_RACE 19
#define T_CROWD 17
#define T_BATTLE 15
#endif
u16 now(void); void show(void); void type(u8 x,u8 y,const char* t); void look(u8 k); void gauge(u8 n);
#define song(a)
#define hush()
#endif
#ifndef EXPECT
#define EXPECT 0x8832B9C6UL
#endif
