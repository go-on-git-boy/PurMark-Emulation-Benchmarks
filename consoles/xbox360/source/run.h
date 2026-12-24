/* run.h : pages, the clock of the scenes, the numbers at the end */
typedef struct { void (*init)(void); void (*sim)(int); void (*draw)(int); int every,limit,glow; } Scene;
static void hud(int s);
static const Scene SC[4]={{f_init,f_sim,f_draw,1,190,16},{r_init,r_sim,r_draw,1,185,18},{c_init,c_sim,c_draw,P_SLOW,110,26},{b_init,b_sim,b_draw,P_SLOW,120,26}};
static char* num(char* e,int v,int point) { *--e=0; int k=0; do { *--e='0'+v%10; v/=10; if (++k==point) *--e='.'; } while (v||k<=point); return e; }
typedef struct { int pics,ticks,low; } Result; static Result res[4];
static U32 t0,lastflip,pics; static int ticksper=1;
#define GREY 0x80605850
#define WHITE 0x80808080
#define GOLD 0x80206880
static void flip(void) { /* the finished picture goes on the screen at the next picture change */ be_end(); if (vb-lastflip>=(U32)ticksper) { U32 v=vb; while (vb==v) be_rest(); } else while (vb-lastflip<(U32)ticksper) be_rest(); lastflip=vb; pics++; }
static void backdrop(void) { rectopen(); for (int i=0;i<32;i++) rect(0,i*14,W,14,0x80000000|(24+i/2)<<16|(12+i/3)<<8|(10+i/4)); qflush(); flatopen(T_FONT); text(28,28,20,26,WHITE,P_NAME); text(28,60,12,17,GREY,"VERSION " P_VERSION); }
#ifdef P_WARM
/* Emulators translate a chip program in the background when it is first used and leave its drawing out until then. So every scene is drawn once behind the title page, and those four pictures don't go on the screen. */
static void warm(int p) { U32 k=check; const Scene* c=&SC[p]; part=p; step=0; c->init(); be_view(0,0,W,H); mirrored=0; while (step<P_WARM) c->sim(step++); be_begin(1); c->draw(step); if (c->glow) be_glow(c->limit,c->glow); hud(step); check=k; }
#endif
static void page(int which) { static char s[16]; ticksper=1; be_view(0,0,W,H); while (which||vb-t0<TITLE-2) {
#ifdef P_WARM
		static int n; hidden=!which&&n>=20&&n<24; if (hidden) warm(n-20); else
#endif
		be_begin(0);
#ifdef P_WARM
		n++; be_view(0,0,W,H);
#endif
		backdrop(); if (!which) { text(28,130,12,17,WHITE,"FOUR SCENES, ABOUT 46 SECONDS."); text(28,160,12,17,WHITE,"IT PLAYS BY ITSELF AND SHOWS ITS"); text(28,184,12,17,WHITE,"NUMBERS AT THE END. PRESS NOTHING."); for (int i=0;i<4;i++) text(28,240+i*26,12,17,GOLD,NAME[i]); text(140,240,12,17,GREY,"LAND, SEA AND SHIPS"); text(140,266,12,17,GREY,"CARS, ROAD AND A MIRROR"); text(140,292,12,17,GREY,"DANCERS ON A SHINING FLOOR"); text(140,318,12,17,GREY,"MACHINES, FIRE AND SMOKE"); }
	else { text(28,104,12,17,GREY,"SCENE"); text(150,104,12,17,GREY,P_REAL?"REAL FPS":"GAME FPS"); text(290,104,12,17,GREY,"LOWEST"); for (int i=0;i<4;i++) { int y=132+i*26; text(28,y,12,17,WHITE,NAME[i]); text(170,y,12,17,GOLD,num(s+15,res[i].ticks?(res[i].pics*600+res[i].ticks/2)/res[i].ticks:0,1)); text(310,y,12,17,WHITE,num(s+15,res[i].low,-1)); }
		text(28,254,12,17,GREY,P_SLOW==1?"FULL SPEED SHOWS 60 60 60 60":"FULL SPEED SHOWS 60 60 30 30"); text(28,286,12,17,GREY,"SAME RUN CHECK"); for (int i=0;i<8;i++) s[i]="0123456789ABCDEF"[check>>(28-i*4)&15]; s[8]=0; text(200,286,12,17,WHITE,s); text(310,286,12,17,check==EXPECT?GOLD:WHITE,check==EXPECT?"RIGHT":"DIFFERENT");
		if (P_REAL==2) { text(28,326,12,17,GREY,"TITLE AND SCENES LAST 46 SECONDS."); text(28,350,12,17,GREY,"IF THEY TOOK LONGER BY A WATCH,"); text(28,374,12,17,GREY,"THESE NUMBERS ARE TOO HIGH."); }
		else if (P_REAL) { text(28,326,12,17,GREY,"A SLOW EMULATOR LEAVES PICTURES"); text(28,350,12,17,GREY,"OUT. THEN THE NUMBERS ARE LOWER,"); text(28,374,12,17,GREY,"THE RUN LASTS JUST AS LONG."); }
		else { text(28,326,12,17,GREY,"THE GAME CAN'T SEE REAL TIME: TAKE"); text(28,350,12,17,GREY,"THE TIME OF A RUN WITH A WATCH."); text(28,374,12,17,GREY,"THE FOUR SCENES LAST 42 SECONDS."); } text(28,406,12,17,WHITE,"FINISHED. THIS PAGE STAYS."); } qflush(); flip(); if (which) be_idle(); } }
static void hud(int s) { flatopen(T_FONT); char q[8]; for (int k=0;k<2;k++) { U32 c=k?WHITE:0x60000000; int d=k?0:2; text(18+d,H-38+d,16,22,c,NAME[part]); text(W-54+d,H-38+d,16,22,c,num(q+8,(STEPS-s)/60,-1)); } 
#ifdef TIME
	{ char z[16]; text(18,20,10,14,WHITE,num(z+16,tris,-1)); text(180,20,10,14,GOLD,num(z+16,pics,-1)); }
#endif
	qflush(); }
static void scene(int p,U32 start) { const Scene* c=&SC[p]; part=p; step=0; c->init(); be_view(0,0,W,H); mirrored=0; ticksper=c->every; while ((i32)(vb-start)<SETUP) be_rest(); start+=SETUP; lastflip=vb; int first=1,want=0,sec=0,secp=0; Result* q=&res[p]; q->pics=0; q->low=999; pics=0; U32 last=start,firstflip=start;
	while (step<STEPS) { while (step<=want&&step<STEPS) c->sim(step++);
		tris=0; be_begin(1); c->draw(step); if (c->glow) be_glow(c->limit,c->glow); hud(step>STEPS-1?STEPS:step); flip(); if (!first) { q->pics++; secp++; } else firstflip=lastflip; first=0; int now=vb-start; if (now/60!=sec) { if (secp<q->low&&sec>0) q->low=secp; secp=0; sec=now/60; } want=now+c->every-1; last=lastflip; }
	q->ticks=last-firstflip; if (q->ticks<1) q->ticks=1; }
static void play_all(void) { t0=vb; sound_start();
#if PART>=0
	for (;;) scene(PART,vb);
#endif
	page(0); for (int p=0;p<4;p++) scene(p,t0+TITLE+p*TICKS); page(1); }
