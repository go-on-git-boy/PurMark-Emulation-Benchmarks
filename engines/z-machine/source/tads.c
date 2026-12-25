/* The part for TADS 3: a window of letters (banner), the clock, the result page. io_, gen_ : functions of the TADS machine itself */
int bh; int oy; int ox; int t0; int tl; int FP[4]; int SL[4]; int OC[1320]; int OA[1320];
int open()
{
 int i;
 bh=io_banner_create(nil(),1,nil(),2,0,100,1,0);
 io_banner_set_screen_color(bh,0); io_banner_set_text_color(bh,0xffffff,0); io_banner_clear(bh);
 i=gen_get(io_banner_get_info(bh),2); oy=(i-22)/2; if (oy<0) { oy=0; }
 i=gen_get(io_banner_get_info(bh),3); ox=(i-60)/2; if (ox<0) { ox=0; }
 for (i=0; i<1320; i=i+1) { OC[i]=32; OA[i]=0; }
 return 0;
}
/* every sign that has changed goes to the window, signs of the same colour side by side as one word */
int show(int p)
{
 int i; int x; int y; int c; int a; int s; int last; int from;
 i=0; last=-1;
 for (y=0; y<22; y=y+1) {
  from=-1;
  for (x=0; x<60; x=x+1) {
   c=CC[i]; a=CA[i];
   if (c!=OC[i] || a!=OA[i]) {
    OC[i]=c; OA[i]=a;
    if (from>=0 && a==last) { s=s+ch(c); }
    else {
     if (from>=0) { io_banner_say(bh,s); }
     if (from<0) { io_banner_goto(bh,y+oy+1,x+ox+1); }
     if (a!=last) { io_banner_set_text_color(bh,RGB[a%8],RGB[a/8]); last=a; }
     s=ch(c); from=x;
    }
   } else { if (from>=0) { io_banner_say(bh,s); from=-1; } }
   i=i+1;
  }
  if (from>=0) { io_banner_say(bh,s); }
 }
 io_banner_flush(bh);
 return 0;
}
int pause(int n) { io_timedelay(n*100); return 0; }
int begin() { return 0; }
int sound(int n)
{
 io_say(lit("<sound layer=background cancel>"));
 if (n==1) { io_say(lit("<sound src='m1.ogg' layer=background repeat=loop>")); }
 if (n==2) { io_say(lit("<sound src='m2.ogg' layer=background repeat=loop>")); }
 if (n==3) { io_say(lit("<sound src='m3.ogg' layer=background repeat=loop>")); }
 if (n==4) { io_say(lit("<sound src='m4.ogg' layer=background repeat=loop>")); }
 io_flush(); t0=gen_gettime(2); tl=t0;
 return 0;
}
int noise(int n) { return 0; }
int beat()
{
 int t;
 t=gen_gettime(2);
 while (t-t0<fr*100/PER) { io_timedelay(fr*100/PER-t+t0); t=gen_gettime(2); }
 if (t-tl>SL[scene]) { SL[scene]=t-tl; }
 tl=t;
 return 0;
}
int ends(int n)
{
 int t;
 t=gen_gettime(2)-t0; if (t<1) { t=1; }
 FP[n]=(STEPS/PER*20000/t+1)/2;
 return 0;
}
int results_own()
{
 int i;
 words(6,4,"SCENE         FPS        SLOWEST PICTURE, MS",7);
 for (i=0; i<4; i=i+1) {
  words(6,6+i,TXS[i],7); number(20,6+i,FP[i]/10,2); CC[(6+i)*60+22]=46; number(23,6+i,FP[i]%10,1); number(33,6+i,SL[i],4);
  for (tl=0; tl<20; tl=tl+1) { CA[(6+i)*60+20+tl]=7; }
 }
 words(6,11,"FULL SPEED SHOWS 9.9 OR 10.0 IN EVERY SCENE.",7); words(6,12,"THE TIMES ARE REAL TIME.",7);
 return 0;
}
int start()
{
 open(); game();
 while (1==1) { io_inputkey(); }
 return 0;
}
