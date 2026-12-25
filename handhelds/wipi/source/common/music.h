/* music.h : sounds made by formula and the tune, for every system. The system's file gives s_play(voice, wave, tone, loudness, side):
   tone in 1/16 half steps from A 440, loudness 0 to 127 (0 = stop), side 0 to 127. Waves W_PAD to W_LEAD repeat, the others run once. */
enum { W_PAD,W_BASS,W_LEAD,W_KICK,W_SNARE,W_HAT,W_BOOM,W_COUNT };
#define LOOPLEN 64
static s8 loopw[3][LOOPLEN]; static s8 hits[4096+2048*3+6144]; static const s8* wave[W_COUNT]; static int wlen[W_COUNT]; /* one-shot waves run at 16384 points a second, the others hold one cycle */
static void waves(void) { for (int i=0;i<LOOPLEN;i++) { if (!(i&63)) BREATH(60); s32 a=i*1024; loopw[0][i]=(s8)((fsin(a)*5+fsin(a*2)*3+fsin(a*3)*2+fsin(a*5))*10>>12); loopw[1][i]=(s8)((fsin(a)*6+fsin(a*2)*4-fsin(a*4)*2)*9>>12); loopw[2][i]=(s8)((fsin(a)*8+fsin(a*3)*3+fsin(a*5)*2+fsin(a*7))*8>>12); }
	for (int i=0;i<3;i++) { wave[i]=loopw[i]; wlen[i]=LOOPLEN; } static const int len[4]={4096,2048,2048,6144}; s8* p=hits; u32 r=5; for (int k=0;k<4;k++) { wave[3+k]=p; wlen[3+k]=len[k]; s32 ph=0,lp=0; for (int i=0;i<len[k];i++) { if (!(i&511)) BREATH(100); s32 e=(len[k]-i)*4096/len[k]; e=e*e>>12; r=r*1103515245u+12345u; s32 n=(s32)((r>>16)&8191)-4096,v; if (k==0) { ph+=220+(e*e>>12)/3; v=fsin(ph); } else if (k==1) { ph+=1000; v=n*3/4+fsin(ph)/3; } else if (k==2) { v=n-lp; lp=n; v/=2; } else { lp+=(n-lp)/6; ph+=90+e/40; v=lp*2+fsin(ph)/3; } v=(v*e>>12)*110>>12; *p++=(s8)(v>127?127:v<-127?-127:v); } } }
static void s_play(int voice,int wave,int tone,int loud,int side);
#ifndef VOICES
#define VOICES 14
#endif
static const s8 chords[4][4]={{0,3,7,10},{-4,0,3,8},{-2,2,5,10},{-5,-1,2,7}}; static const s8 lead[4][16]={{12,-1,15,-1,19,-1,15,12,10,-1,12,-1,7,-1,-1,-1},{12,-1,15,-1,20,-1,19,15,12,-1,8,-1,10,-1,12,-1},{14,-1,17,-1,22,-1,17,14,12,-1,14,-1,10,-1,-1,-1},{11,-1,14,-1,19,-1,17,14,11,-1,14,-1,7,-1,11,-1}};
/* called once for every step; 9 steps are one sixteenth */
static void tune(s32 t) { if (t%9) { if (scene==1&&t%3==0) s_play(12,W_BASS,-24*16-80+(int)(car[0].v)*4,26,64); return; } s32 n=t/9,bar=(n>>4)&3,q=n&15; const s8* c=chords[bar]; int k=scene*2; /* every scene a little higher */
	if (q==0) for (int i=0;i<4;i++) s_play(i,W_PAD,(c[i]-12+k)*16+(i&1)*2,24,30+i*22); s_play(4,W_BASS,(c[0]-36+((q&3)==3?12:0)+k)*16,q&1?30:44,60); s_play(5+(n&1),W_LEAD,(c[n&3]+(q&4?12:0)+k)*16,16,n&1?100:28);
	if (lead[bar][q]>=0) s_play(7+((n>>1)&1),W_LEAD,(lead[bar][q]+k)*16,30,64); if (!(q&3)) s_play(9,W_KICK,0,80,64); if ((q&7)==4) s_play(10,W_SNARE,0,56,70); s_play(11,W_HAT,0,q&1?14:24,84);
	if (scene==0&&!(q&7)) s_play(12,W_PAD,(-20+(int)(cam.roll>>9))*16,22,64); if ((scene==2&&(n%5)==0)) s_play(13,W_SNARE,16*((n*7)%9-14),40,(n*37)&127); if (scene==3&&!(n&7)) s_play(13,W_BOOM,-64,90,(n*21)&127); }
static void quiet(void) { for (int i=0;i<VOICES;i++) s_play(i,W_PAD,0,0,64); }
