/* flow.h : the course of a run for systems that call the game for every picture and want it to return: flow() does the next small part and says if there is a new picture.
   It is run() and whole() of run.h, cut into pieces: the same steps, the same waits, the same numbers. */
static int phase,scn,n_,sec_,low_,from_,done_; static u32 t0_,t1_,last_,secfrom_,start_;
static int flow(void) { u32 now=ticks(); int k; switch (phase) {
	case 0: title(); t0_=ticks(); phase=1; return 1;
	case 1: sines(); models(); phase=2; return 0;
	case 2: world(); phase=3; return 0;
	case 3: forest(); phase=4; return 0;
	case 4: ready(); waves(); phase=5; return 0;
	case 5: if (now-t0_<240) return 0; scn=PART<0?0:PART; start_=now;
	case 6: t0_=now; begin(scn); hook_scene(scn); phase=7; return 0;
	case 7: if (now-t0_<PAUSE) return 0; t1_=last_=secfrom_=now; n_=sec_=from_=done_=0; low_=999; phase=8; return 0;
	case 8: k=(int)(now-last_); if (k<1) return 0; last_=now; if (k>CATCHUP) k=CATCHUP; while (k--&&done_<STEPS) { tick(); tune(done_); STEPDONE; done_++; }
		shown(scn); n_++; sec_++; if (done_-from_>=60) { u32 t=ticks(); int f=(int)((u32)sec_*60/(t-secfrom_?t-secfrom_:1)); if (f<low_) low_=f; sec_=0; from_=done_; secfrom_=t; }
		if (done_==STEPS) { u32 t2=ticks(); drawn[scn]=(int)((u32)n_*600/(t2-t1_?t2-t1_:1)); if (drawn[scn]>600) drawn[scn]=600; lowest[scn]=low_>60?60:low_; quiet(); STEPDONE; phase=9; } return 1;
	case 9: if (now-t1_<602) return 0; if (PART>=0) { phase=6; return 0; } if (++scn<4) { phase=6; return 0; } results(now-start_); phase=10; return 1;
	default: return 0; } }
