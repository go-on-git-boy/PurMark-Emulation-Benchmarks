/* plat.h : what plat.c (libnx) gives the game */
#include <stdint.h>
void p_init(void);            /* the picture: OpenGL 4.3 on the whole 1280 by 720 screen */
void p_show(void);            /* puts the picture on the screen at a picture change */
int p_depth(void);            /* depth from 0 to 1 as given, so that far things keep their order */
uint32_t p_vblanks(void);     /* real time in 60ths of a second */
uint32_t p_seconds(void);     /* real time in seconds */
void p_text(const char* s);   /* a line for whoever watches the console's debug output */
void p_sound(void (*fill)(int16_t* out,int samples)); /* starts the sound, 48000 Hz stereo, filled as it is needed */
int p_read(const char* file,void* to,int n); void p_write(const char* file,const void* from,int n);
#ifdef DUMP
void p_dump(const uint8_t* rgba,int w,int h); void p_dump_sound(const int16_t* s,int samples); void p_end(void);
#endif
