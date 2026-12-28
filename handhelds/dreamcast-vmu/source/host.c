/* host.c : a small libretro frontend for checking the game in VeMUlator. It only measures and records.
   gcc -O2 -o host host.c -ldl -I<libretro headers> ; host CORE GAME FRAMES pictures.bin sound.s16
   pictures.bin: 192 bytes a frame (48 by 32, one bit, 1 = dark). sound.s16: mono, 32768 Hz, 546 samples a frame (silence is filled up,
   the core gives a single sample for a silent frame). On stderr: the frames in which the core gave no full picture of sound. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <dlfcn.h>
#include <libretro.h>
static uint8_t pic[192]; static int16_t snd[2048]; static int ns;
static bool env(unsigned c, void *d){
  if(c==RETRO_ENVIRONMENT_SET_PIXEL_FORMAT) return true;
  if(c==RETRO_ENVIRONMENT_GET_VARIABLE){ ((struct retro_variable*)d)->value="disabled"; return true; }
  return false; }
static void video(const void *d, unsigned w, unsigned h, size_t p){
  if(w!=48||h!=32){ fprintf(stderr,"size %ux%u\n",w,h); exit(1); }
  memset(pic,0,192);
  for(unsigned y=0;y<32;y++){ const uint16_t *r=(const uint16_t*)((const char*)d+y*p);
    for(unsigned x=0;x<48;x++) if(!r[x]) pic[y*6+x/8]|=128>>(x&7); } }
static void one(int16_t l,int16_t r){ if(ns<2048) snd[ns++]=l; }
static size_t many(const int16_t *d,size_t n){ for(size_t i=0;i<n;i++) one(d[2*i],d[2*i+1]); return n; }
static void poll_(void){}
static int16_t state(unsigned a,unsigned b,unsigned c,unsigned d){ return 0; }
int main(int argc,char **argv){
  if(argc<6){ fprintf(stderr,"host CORE GAME FRAMES pictures sound\n"); return 2; }
  void *h=dlopen(argv[1],RTLD_NOW); if(!h){ fprintf(stderr,"%s\n",dlerror()); return 1; }
  #define F(n) __typeof__(n) *p_##n=(__typeof__(n)*)dlsym(h,#n)
  F(retro_set_environment); F(retro_set_video_refresh); F(retro_set_audio_sample); F(retro_set_audio_sample_batch);
  F(retro_set_input_poll); F(retro_set_input_state); F(retro_init); F(retro_load_game); F(retro_run);
  p_retro_set_environment(env); p_retro_init(); p_retro_set_video_refresh(video); p_retro_set_audio_sample(one);
  p_retro_set_audio_sample_batch(many); p_retro_set_input_poll(poll_); p_retro_set_input_state(state);
  struct retro_game_info g={argv[2],NULL,0,NULL};
  if(!p_retro_load_game(&g)){ fprintf(stderr,"not loaded\n"); return 1; }
  FILE *v=fopen(argv[4],"wb"),*a=fopen(argv[5],"wb");
  for(int f=0;f<atoi(argv[3]);f++){
    ns=0; p_retro_run(); fwrite(pic,1,192,v);
    int16_t out[546]={0}; if(ns>1) memcpy(out,snd,(ns<546?ns:546)*2);
    fwrite(out,2,546,a); }
  fclose(v); fclose(a); return 0; }
