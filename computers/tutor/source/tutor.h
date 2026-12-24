/* tutor.h : numbers and the parts in machine code, Tomy Tutor */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define ZP __attribute__((section(".pad")))
#ifndef T0
/* pictures of 60 a second for each step of FLIGHT, RACE, CROWD, BATTLE */
#define T0 4
#define T1 15
#define T2 3
#define T3 6
#endif
#ifndef EXPECT
#define EXPECT 0x60C8DED0ul
#endif
#define STR_(a) #a
#define STR(a) STR_(a)
#ifndef FULL
#define FULL "FULL SPEED SHOWS 15 4 20 10"
#endif
void setw(u16 a); void setr(u16 a); void vreg(u16 v); void vcopy(const void* p,u16 n); void vfill(u16 v,u16 n); void vget(void* p,u16 n); void out(u16 v); void note(u16 v); u16 vstat(void);
#define DONE poll()
