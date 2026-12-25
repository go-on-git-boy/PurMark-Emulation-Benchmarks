/* term.h : the picture and the pages go over a serial line to a terminal of 80 by 24 letters. Part of plat.c.
   The terminal has to know: 1E = to the upper left corner, 0A = one line down, 0D = to the left edge, 09 = to the next place of eight, 0C = clear, 07 = bell.
   copy_out() is in term68.s or term80.asm: it sends only the letters of the picture that have changed. out_() puts ob into the queue; the interrupt of the serial line empties it and is the clock */
#define COLS 40
#define NAMEROW 19
extern u16 tick; extern u8 ob;
#pragma zpsym("tick")
#pragma zpsym("ob")
extern u8 old_[SB*H];
void copy_out(void); void out_(void);
#define OUT(a) { ob=(a); out_(); }
static u8 text[20][COLS],scene,i,full; static u16 n; static u8* p;
u16 now(void) { do n=tick; while (n!=tick); return n; }	/* the clock may beat in between */
static void send(u8 y) { u8 e; p=text[y]; for (e=COLS;e&&p[e-1]==32;--e); OUT(HOME_); for (i=y;i;--i) OUT(10); OUT(9); for (i=0;i<e;++i) OUT(p[i]); }
void look(u8 k) { scene=k; full=0; p=text[0]; for (n=0;n<sizeof text;++n) *p++=32; p=old_; for (n=0;n<SB*H;++n) *p++=0; OUT(12); }
void show(void) { copy_out(); }
void type(u8 x,u8 y,const char* t) { y=scene<4?NAMEROW:y+3; p=text[y]+x; while (*t) *p++=*t++; send(y); }
void gauge(u8 a) { if (a<16&&a>=full) { while (full<=a) text[NAMEROW][16+full++]='='; send(NAMEROW); } }
void song(u8 on) { if (on) OUT(7); }	/* a terminal has only its bell */
void hush(void) { }
