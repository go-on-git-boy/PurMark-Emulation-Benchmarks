/* music.c : the tune, calculated on an ordinary computer. music sound FILE : 56 seconds, 48000 values a second, two channels. The sounds and the tune come from our benchmarks for the bigger consoles */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef short i16; typedef int i32; typedef unsigned char U8; typedef unsigned short U16; typedef unsigned U32;
#define TICKS 630
#define TITLE 240
#define SETUP 28
#include "data.h"
static void* be_alloc(size_t n) { return malloc(n); }
static i32 isin(i32 a) { return sint[a&1023]; } static i32 icos(i32 a) { return sint[(a&1023)+256]; }
#include "mixer.h"
int main(int n,char** a) { mix_open(); static i16 b[MB*2]; FILE* o=fopen(a[2],"wb"); while (mixf<TITLE+4*TICKS+600) { mix_block(b); fwrite(b,4,MB,o); } fclose(o); return 0; }
