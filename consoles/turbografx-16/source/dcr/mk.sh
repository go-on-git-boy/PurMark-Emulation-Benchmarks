#!/bin/bash
# mk.sh SRC.c OUT
gcc -m32 -O2 -ffast-math -w -fno-builtin -fcommon -msse2 -mfpmath=sse -o $2 $1 -lm -lpthread
