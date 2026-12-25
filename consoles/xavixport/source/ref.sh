#!/bin/bash
# ref.sh FOLDER : the same game compiled for a PC without any drawing, only its check number. FOLDER is the one build.sh worked in (BUILD=...)
set -e; cd "$1"; mkdir -p ref; cp tile.c plat.h cells.h assets.h ref/; sed 's/#include "hw.h"/#include "none.h"/;/static u16 now/d' sys.h > ref/sys.h; cd ref
cat > none.h <<'C'
#include <stdio.h>
#include <stdlib.h>
static u16 t_; static u16 now(void) { return ++t_; } static u16 shown_; static u8 every,song,bang,first_,sc; static u8 l1[400],*lp=l1,*lq=l1;
#define obj obj
static void obj(u8 a,s16 b,s16 c,u8 d) {} static void obj_begin(void) { lp=lq=l1; } static void fill_(u8 a,u8 b,u8 x) {} 
#define OWN_CELLS
#define TEXU
static u8 tu[NC];
#define draw_walls draw_walls
static void draw_walls(void) {} static void tone(u8 a,u8 b,u8 c) {} static void noise(u8 a) {} static void scene_load(u8 n) {} static void scene_on(void) {} static void status(u8 n) {} static void bar(void) {} static void present(void) { shown_=now(); }
#define OWNTEXT
static void text(u8 x,u8 y,const char* t) {}
#define OWNPAGES static void title(void) {} static void result(void) { printf("%04X%04X, should be %08lX\n",ck1,ck2,(unsigned long)EXPECT); exit(0); }
#include "cells.h"
C
echo 'int main(void) { game(); }' >> tile.c; gcc -w -O1 -fwrapv tile.c -o r; ./r
