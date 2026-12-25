/* ref.c : the same game on a PC. Prints the check number, or with a number as argument draws picture n to the terminal file out.ppm */
#include <stdio.h>
#include <stdlib.h>
static int over; static inline int ck16(int v) { if (v>32767||v<-32768) { over++; if (over<9) fprintf(stderr,"too large: %d\n",v); } return v; }
static inline int in(int i,const char* n,int m) { if (i<0||i>=m) { fprintf(stderr,"%s[%d] of %d\n",n,i,m); abort(); } return i; }
int f_show(int p); int f_pause(int n),f_begin(),f_sound(int n),f_beat(),f_ends(int n),f_noise(int n),f_results_own();
#include "game.h"
static int want,pic; static long ops;
int f_pause(int n) { return 0; } int f_begin() { return 0; } int f_sound(int n) { return 0; } int f_beat() { return 0; } int f_ends(int n) { return 0; } int f_noise(int n) { return 0; } int f_results_own() { return 0; }
int f_show(int p) { pic++; if (want==pic) { FILE* f=fopen("cells.txt","w"); for (int i=0;i<1320;i++) fprintf(f,"%d %d\n",a_CC[i],a_CA[i]); fclose(f); exit(0); } return 0; }
int main(int c,char** v) { if (c>1) want=atoi(v[1]); f_game(); printf("%04X%04X %d too large\n",g_c1,g_c2,over); }
